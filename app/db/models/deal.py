from sqlalchemy import JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Deal(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "deals"

    external_id: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True)
    company_name: Mapped[str] = mapped_column(String(255), nullable=False)
    contact_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    contact_email: Mapped[str | None] = mapped_column(String(320), nullable=True)
    industry: Mapped[str | None] = mapped_column(String(128), nullable=True)
    service_interest: Mapped[str | None] = mapped_column(String(255), nullable=True)
    sales_owner: Mapped[str | None] = mapped_column(String(255), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    transcripts = relationship("Transcript", back_populates="deal", cascade="all, delete-orphan")
    proposal_drafts = relationship("ProposalDraft", back_populates="deal", cascade="all, delete-orphan")
