"""Unit tests for five-factor rank_assignees with 12 fictional sales reps."""

import os
import subprocess
import sys
import uuid

import pytest
from sqlalchemy import text

from app.database import get_session_factory
from app.models import SaiAssignWeight
from app.ranker import rank_assignees
from app.stubs import LeadInfo, StaffMember, crm_iam_stub

ORG_ID = uuid.UUID("aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa")
SITE_ID = uuid.UUID("bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb")
ADMIN_ID = uuid.UUID("11111111-1111-1111-1111-111111111111")


@pytest.fixture(autouse=True)
def setup_db_and_stubs():
    assert os.getenv("DATABASE_URL"), "DATABASE_URL must be set"
    subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], check=True)
    session_factory = get_session_factory()
    with session_factory() as db:
        db.execute(text("TRUNCATE TABLE sai_assign_weight"))
        db.add(
            SaiAssignWeight(
                org_id=ORG_ID,
                site_id=SITE_ID,
                specialty_weight=0.35,
                load_weight=0.25,
                conversion_weight=0.20,
                rotation_weight=0.10,
                history_weight=0.10,
                is_active=True,
                created_by=ADMIN_ID,
            )
        )
        db.commit()
    crm_iam_stub.reset()


def _seed_12_fictional_reps():
    crm_iam_stub.leads["lead-1"] = LeadInfo(
        lead_id="lead-1",
        site_id=str(SITE_ID),
        industry_code="ai_hardware",
        company_name="示例智能科技有限公司（虚构）",
    )
    crm_iam_stub.staff = [
        # 1-2: over max open limit (60) -> must be excluded
        StaffMember("rep-over-1", "超载甲（虚构）", str(SITE_ID), "sales_rep", "active", ["ai_hardware"], 61, 0.50, 72.0, ["示例智能科技有限公司（虚构）"]),
        StaffMember("rep-over-2", "超载乙（虚构）", str(SITE_ID), "sales_rep", "active", ["ai_hardware"], 75, 0.60, 96.0, []),
        # 3-4: on_leave / resigned -> must be excluded
        StaffMember("rep-leave", "请假丙（虚构）", str(SITE_ID), "sales_rep", "on_leave", ["ai_hardware"], 10, 0.80, 120.0, []),
        StaffMember("rep-resigned", "离职丁（虚构）", str(SITE_ID), "sales_rep", "resigned", ["ai_hardware"], 5, 0.90, 140.0, []),
        # 5-6: identical specialty, load, conversion, history; rep-older has longer hours_since_last_assign
        StaffMember("rep-older", "轮转久戊（虚构）", str(SITE_ID), "sales_rep", "active", ["ai_hardware"], 20, 0.30, 96.0, []),
        StaffMember("rep-newer", "轮转近己（虚构）", str(SITE_ID), "sales_rep", "active", ["ai_hardware"], 20, 0.30, 12.0, []),
        # 7-12: remaining 6 active reps across varied factors
        StaffMember("rep-7", "顾问庚（虚构）", str(SITE_ID), "sales_rep", "active", ["ai_hardware"], 15, 0.40, 48.0, ["示例智能科技有限公司（虚构）"]),
        StaffMember("rep-8", "顾问辛（虚构）", str(SITE_ID), "sales_rep", "active", ["biomed"], 10, 0.25, 36.0, []),
        StaffMember("rep-9", "顾问壬（虚构）", str(SITE_ID), "sales_rep", "active", ["ai_hardware"], 35, None, 24.0, []),
        StaffMember("rep-10", "顾问癸（虚构）", str(SITE_ID), "sales_rep", "active", ["saas"], 40, 0.20, 60.0, []),
        StaffMember("rep-11", "顾问子（虚构）", str(SITE_ID), "sales_rep", "active", ["ai_hardware"], 50, 0.15, 18.0, []),
        StaffMember("rep-12", "顾问丑（虚构）", str(SITE_ID), "sales_rep", "active", ["fintech"], 12, 0.10, 8.0, []),
    ]


def test_rank_assignees_excludes_overloaded_and_inactive_and_ranks_fairly():
    _seed_12_fictional_reps()
    session_factory = get_session_factory()
    with session_factory() as db:
        all_ranked = rank_assignees("lead-1", db, top_n=12)
        all_ids = [c.staff_id for c in all_ranked]

        # 1. Overloaded reps (> 60) excluded
        assert "rep-over-1" not in all_ids
        assert "rep-over-2" not in all_ids

        # 4. On-leave and resigned reps excluded
        assert "rep-leave" not in all_ids
        assert "rep-resigned" not in all_ids

        # 2. Same specialty & load & conversion -> longer hours since last assign ranks higher
        assert all_ids.index("rep-older") < all_ids.index("rep-newer")

        # 3. Sum of factor contributions == total_score within 0.001
        for cand in all_ranked:
            contrib_sum = sum(f.contribution for f in cand.factors.values())
            assert abs(contrib_sum - cand.total_score) < 0.001

        # Top 3 default return
        top3 = rank_assignees("lead-1", db)
        assert len(top3) == 3
        assert top3[0].staff_id == "rep-7"
