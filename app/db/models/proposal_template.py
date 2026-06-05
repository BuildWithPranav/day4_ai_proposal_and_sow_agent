from sqlalchemy import JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class ProposalTemplate(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "proposal_templates"

    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    service_line: Mapped[str] = mapped_column(String(128), nullable=False)
    industries: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    tags: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    template_markdown: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)

    proposal_drafts = relationship("ProposalDraft", back_populates="template")
