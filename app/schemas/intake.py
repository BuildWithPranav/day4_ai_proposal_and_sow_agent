from pydantic import BaseModel, EmailStr, Field

from app.schemas.base import TimestampedResponse


class DealPayload(BaseModel):
    external_id: str | None = None
    company_name: str
    contact_name: str | None = None
    contact_email: EmailStr | None = None
    industry: str | None = None
    service_interest: str | None = None
    sales_owner: str | None = None
    notes: str | None = None
    metadata_json: dict = Field(default_factory=dict)


class TranscriptIngestRequest(BaseModel):
    deal: DealPayload
    raw_text: str = Field(min_length=50)
    source: str = Field(default="manual")
    call_title: str | None = None
    speaker_metadata: dict = Field(default_factory=dict)
    source_metadata: dict = Field(default_factory=dict)
    auto_process: bool = True


class TranscriptResponse(TimestampedResponse):
    deal_id: str
    source: str
    call_title: str | None
    raw_text: str
    speaker_metadata: dict
    source_metadata: dict
    processing_status: str
    last_error: str | None = None
