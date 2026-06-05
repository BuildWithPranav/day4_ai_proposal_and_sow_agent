from pydantic import BaseModel, Field

from app.schemas.base import TimestampedResponse


class ProposalTemplateCreate(BaseModel):
    name: str
    service_line: str
    industries: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    description: str | None = None
    template_markdown: str | None = None
    is_active: bool = True


class ProposalTemplateResponse(TimestampedResponse):
    name: str
    service_line: str
    industries: list[str]
    tags: list[str]
    description: str | None
    template_markdown: str | None
    is_active: bool
