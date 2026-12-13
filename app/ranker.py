"""Five-factor lead assignee ranking algorithm."""

import os
import uuid
from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import SaiAssignWeight
from app.stubs import StaffMember, crm_iam_stub


@dataclass
class FactorScore:
    """Single factor raw value, normalized value, weight, and contribution."""

    raw_value: float
    normalized_value: float
    weight: float
    contribution: float


@dataclass
class RankedCandidate:
    """Ranked sales representative with total score and per-factor breakdown."""

    staff_id: str
    name: str
    total_score: float
    factors: dict[str, FactorScore]


def _get_max_open() -> int:
    return int(os.getenv("SAI_ASSIGN_MAX_OPEN", "60"))


def _load_weights(db: Session, site_id: str) -> tuple[float, float, float, float, float]:
    row = db.scalar(
        select(SaiAssignWeight).where(
            SaiAssignWeight.site_id == uuid.UUID(site_id),
            SaiAssignWeight.is_active.is_(True),
            SaiAssignWeight.deleted_at.is_(None),
        )
    )
    if row is None:
        return (0.35, 0.25, 0.20, 0.10, 0.10)
    return (
        row.specialty_weight,
        row.load_weight,
        row.conversion_weight,
        row.rotation_weight,
        row.history_weight,
    )


def _is_eligible(member: StaffMember, max_open: int) -> bool:
    return (
        member.role == "sales_rep"
        and member.status == "active"
        and member.open_leads_count <= max_open
    )


def rank_assignees(
    lead_id: str,
    db: Session,
    *,
    top_n: int = 3,
) -> list[RankedCandidate]:
    """Rank eligible sales reps for a lead using the five-factor weighted model."""
    lead = crm_iam_stub.get_lead(lead_id)
    max_open = _get_max_open()
    w_spec, w_load, w_conv, w_rot, w_hist = _load_weights(db, lead.site_id)

    site_staff = crm_iam_stub.list_site_staff(lead.site_id)
    eligible = [m for m in site_staff if _is_eligible(m, max_open)]
    if not eligible:
        return []

    conv_samples = [m.conversion_rate_90d for m in eligible if m.conversion_rate_90d is not None]
    team_mean_conv = sum(conv_samples) / len(conv_samples) if conv_samples else 0.0
    max_hours = max((m.hours_since_last_assign for m in eligible), default=1.0) or 1.0
    lead_companies = {lead.company_name, *lead.related_company_names}

    ranked: list[RankedCandidate] = []
    for member in eligible:
        spec_raw = 1.0 if lead.industry_code in member.industry_tags else 0.0
        load_raw = float(member.open_leads_count)
        load_norm = max(0.0, 1.0 - (load_raw / float(max_open)))
        conv_raw = member.conversion_rate_90d if member.conversion_rate_90d is not None else team_mean_conv
        conv_norm = max(0.0, min(1.0, conv_raw))
        rot_raw = float(member.hours_since_last_assign)
        rot_norm = max(0.0, min(1.0, rot_raw / max_hours))
        hist_raw = 1.0 if any(c in lead_companies for c in member.followed_companies) else 0.0

        factors = {
            "specialty_match": FactorScore(spec_raw, spec_raw, w_spec, round(w_spec * spec_raw, 6)),
            "open_load": FactorScore(load_raw, load_norm, w_load, round(w_load * load_norm, 6)),
            "conversion_rate": FactorScore(conv_raw, conv_norm, w_conv, round(w_conv * conv_norm, 6)),
            "rotation_fairness": FactorScore(rot_raw, rot_norm, w_rot, round(w_rot * rot_norm, 6)),
            "history_relation": FactorScore(hist_raw, hist_raw, w_hist, round(w_hist * hist_raw, 6)),
        }
        total = round(sum(f.contribution for f in factors.values()), 6)
        ranked.append(
            RankedCandidate(
                staff_id=member.staff_id,
                name=member.name,
                total_score=total,
                factors=factors,
            )
        )

    ranked.sort(key=lambda c: (-c.total_score, -c.factors["rotation_fairness"].raw_value, c.staff_id))
    return ranked[:top_n]
