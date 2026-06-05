from datetime import datetime

from pydantic import BaseModel

from app.schemas.base import TimestampedResponse


class ProposalDraftResponse(TimestampedResponse):
    deal_id: str
    transcript_id: str
    template_id: str | None
    status: str
    version: int
    title: str
    analysis_json: dict
    extracted_requirements_json: dict
    draft_markdown: str
    draft_html: str
    approval_token: str
    approval_token_expires_at: datetime
    reviewed_at: datetime | None = None
    reviewer_name: str | None = None
    reviewer_notes: str | None = None
    sent_to_client_at: datetime | None = None


class ReviewDecisionRequest(BaseModel):
    decision: str
    reviewer_name: str
    reviewer_notes: str | None = None


class SendProposalRequest(BaseModel):
    recipient_email: str | None = None
    subject: str | None = None
    message: str | None = None
