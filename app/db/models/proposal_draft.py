from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.base import ApprovalAuditMixin, Base, TimestampMixin, UUIDPrimaryKeyMixin


class ProposalDraft(Base, UUIDPrimaryKeyMixin, TimestampMixin, ApprovalAuditMixin):
    __tablename__ = "proposal_drafts"

    deal_id: Mapped[str] = mapped_column(ForeignKey("deals.id", ondelete="CASCADE"), nullable=False)
    transcript_id: Mapped[str] = mapped_column(ForeignKey("transcripts.id", ondelete="CASCADE"), nullable=False)
    template_id: Mapped[str | None] = mapped_column(ForeignKey("proposal_templates.id", ondelete="SET NULL"), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="pending_review", nullable=False)
    version: Mapped[int] = mapped_column(default=1, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    analysis_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    extracted_requirements_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    draft_markdown: Mapped[str] = mapped_column(Text, nullable=False)
    draft_html: Mapped[str] = mapped_column(Text, nullable=False)
    approval_token: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    approval_token_expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC)
    )
    sent_to_client_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    deal = relationship("Deal", back_populates="proposal_drafts")
    transcript = relationship("Transcript", back_populates="proposal_drafts")
    template = relationship("ProposalTemplate", back_populates="proposal_drafts")
