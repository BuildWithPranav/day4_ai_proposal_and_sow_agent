from pydantic import BaseModel, Field


class DiscoveryExtraction(BaseModel):
    executive_summary: str = Field(default="")
    client_company: str | None = None
    client_contact: str | None = None
    pain_points: list[str] = Field(default_factory=list)
    business_goals: list[str] = Field(default_factory=list)
    deliverables: list[str] = Field(default_factory=list)
    constraints: list[str] = Field(default_factory=list)
    budget_range: str | None = None
    timeline: str | None = None
    service_line: str = Field(default="AI automation")
    urgency_level: str = Field(default="medium")
    risk_flags: list[str] = Field(default_factory=list)
    proposal_title: str = Field(default="AI Automation Proposal")
    confidence_score: float = Field(default=0.0)
