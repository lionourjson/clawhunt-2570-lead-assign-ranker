"""CRM, IAM, and taxonomy stubs for lead assignment ranking."""

from dataclasses import dataclass, field


@dataclass
class LeadInfo:
    """CRM lead metadata stub."""

    lead_id: str
    site_id: str
    industry_code: str
    company_name: str
    related_company_names: list[str] = field(default_factory=list)


@dataclass
class StaffMember:
    """IAM + CRM + Taxonomy staff profile stub."""

    staff_id: str
    name: str
    site_id: str
    role: str  # "sales_rep" | "supervisor" | etc.
    status: str  # "active" | "on_leave" | "resigned"
    industry_tags: list[str]
    open_leads_count: int
    conversion_rate_90d: float | None
    hours_since_last_assign: float
    followed_companies: list[str] = field(default_factory=list)


class CrmIamStub:
    """In-memory stub simulating S2-CRM, S2-IAM, and S2-TAX queries."""

    def __init__(self) -> None:
        self.leads: dict[str, LeadInfo] = {}
        self.staff: list[StaffMember] = []

    def reset(self) -> None:
        self.leads.clear()
        self.staff.clear()

    def get_lead(self, lead_id: str) -> LeadInfo:
        if lead_id not in self.leads:
            raise KeyError(f"Lead not found: {lead_id}")
        return self.leads[lead_id]

    def list_site_staff(self, site_id: str) -> list[StaffMember]:
        return [s for s in self.staff if s.site_id == site_id]


crm_iam_stub = CrmIamStub()
