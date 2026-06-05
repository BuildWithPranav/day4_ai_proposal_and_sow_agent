import logging
from datetime import UTC, datetime
from pathlib import Path

from fastapi import HTTPException, status
from jinja2 import Environment, BaseLoader
from markdown import markdown
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.security import generate_approval_token, token_expiry
from app.db.models.deal import Deal
from app.db.models.proposal_draft import ProposalDraft
from app.db.models.proposal_template import ProposalTemplate
from app.db.models.transcript import Transcript
from app.integrations.email import EmailSender
from app.integrations.slack import SlackNotifier
from app.schemas.llm import DiscoveryExtraction
from app.services.llm.openai_provider import OpenAIProposalLLM
from app.services.template_selector import TemplateSelector

logger = logging.getLogger(__name__)


class ProposalPipelineService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.settings = get_settings()
        self.llm = OpenAIProposalLLM(self.settings)
        self.selector = TemplateSelector()
        self.slack = SlackNotifier(self.settings)
        self.email = EmailSender(self.settings)

    async def process_transcript(self, transcript_id: str) -> ProposalDraft:
        transcript = await self.session.get(Transcript, transcript_id)
        if not transcript:
            raise ValueError(f"Transcript {transcript_id} not found")

        deal = await self.session.get(Deal, transcript.deal_id)
        if not deal:
            raise ValueError(f"Deal {transcript.deal_id} not found")

        transcript.processing_status = "processing"
        transcript.last_error = None
        await self.session.commit()

        try:
            extraction = await self.llm.extract_requirements(transcript.raw_text, company_name=deal.company_name)
            templates = (await self.session.execute(select(ProposalTemplate).where(ProposalTemplate.is_active.is_(True)))).scalars().all()
            selected = self.selector.select(list(templates), extraction)
            draft_md = self._render_markdown(selected.template, extraction, deal)
            draft_html = self._render_html(draft_md)

            existing = (
                await self.session.execute(
                    select(ProposalDraft).where(ProposalDraft.transcript_id == transcript_id).order_by(ProposalDraft.created_at.desc())
                )
            ).scalars().first()

            if existing:
                draft = existing
                draft.version += 1
                draft.updated_at = datetime.now(UTC)
            else:
                draft = ProposalDraft(
                    deal_id=deal.id,
                    transcript_id=transcript.id,
                    title=extraction.proposal_title,
                    approval_token=generate_approval_token(),
                    approval_token_expires_at=token_expiry(self.settings.approval_link_ttl_hours),
                    draft_markdown="",
                    draft_html="",
                )
                self.session.add(draft)

            draft.template_id = selected.template.id
            draft.status = "pending_review"
            draft.title = extraction.proposal_title
            draft.analysis_json = {"template_score": selected.score, "selection_reasons": selected.reasons}
            draft.extracted_requirements_json = extraction.model_dump(mode="json")
            draft.draft_markdown = draft_md
            draft.draft_html = draft_html
            draft.approval_token_expires_at = token_expiry(self.settings.approval_link_ttl_hours)
            transcript.processing_status = "completed"

            await self.session.commit()
            await self.session.refresh(draft)
            await self.slack.send_review_request(draft, deal, extraction)
            logger.info("Transcript processed into proposal draft", extra={"draft_id": draft.id, "transcript_id": transcript.id})
            return draft
        except Exception as exc:
            transcript.processing_status = "failed"
            transcript.last_error = str(exc)
            await self.session.commit()
            logger.exception("Failed to process transcript", extra={"transcript_id": transcript_id})
            raise

    async def get_draft_by_id(self, draft_id: str) -> ProposalDraft:
        draft = await self.session.get(ProposalDraft, draft_id)
        if not draft:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Draft not found")
        return draft

    async def get_draft_by_token(self, approval_token: str) -> ProposalDraft:
        draft = (
            await self.session.execute(select(ProposalDraft).where(ProposalDraft.approval_token == approval_token))
        ).scalars().first()
        if not draft:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Approval link not found")
        if draft.approval_token_expires_at < datetime.now(UTC):
            raise HTTPException(status_code=status.HTTP_410_GONE, detail="Approval link expired")
        return draft

    async def review_draft(self, approval_token: str, decision: str, reviewer_name: str, reviewer_notes: str | None = None) -> ProposalDraft:
        draft = await self.get_draft_by_token(approval_token)
        normalized = decision.strip().lower()
        if normalized not in {"approve", "approved", "reject", "rejected"}:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Decision must be approve or reject")

        draft.status = "approved" if normalized.startswith("approve") else "rejected"
        draft.reviewed_at = datetime.now(UTC)
        draft.reviewer_name = reviewer_name
        draft.reviewer_notes = reviewer_notes
        await self.session.commit()
        await self.session.refresh(draft)

        if draft.status == "approved" and self.settings.auto_send_on_approval and self.settings.sendgrid_api_key:
            deal = await self.session.get(Deal, draft.deal_id)
            if deal and deal.contact_email:
                await self.send_to_client(draft.id, recipient_email=deal.contact_email)
                await self.session.refresh(draft)

        return draft

    async def send_to_client(
        self,
        draft_id: str,
        recipient_email: str | None = None,
        subject: str | None = None,
        message: str | None = None,
    ) -> ProposalDraft:
        draft = await self.get_draft_by_id(draft_id)
        if draft.status != "approved":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only approved drafts can be sent")

        deal = await self.session.get(Deal, draft.deal_id)
        if not deal:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Deal not found")
        to_email = recipient_email or deal.contact_email
        if not to_email:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Recipient email missing")

        sent_at = await self.email.send_proposal(
            draft=draft,
            deal=deal,
            recipient_email=str(to_email),
            subject=subject or draft.title,
            message=message or "Please find the attached proposal draft for your review.",
        )
        draft.sent_to_client_at = sent_at
        draft.status = "sent"
        await self.session.commit()
        await self.session.refresh(draft)
        return draft

    def _render_markdown(self, template: ProposalTemplate, extraction: DiscoveryExtraction, deal: Deal) -> str:
        template_text = template.template_markdown or self._default_template()
        env = Environment(loader=BaseLoader(), autoescape=False, trim_blocks=True, lstrip_blocks=True)
        compiled = env.from_string(template_text)
        return compiled.render(
            deal=deal,
            extraction=extraction,
            generated_at=datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC"),
            budget=extraction.budget_range or "To be finalized",
            timeline=extraction.timeline or "To be finalized",
        )

    @staticmethod
    def _render_html(markdown_text: str) -> str:
        body = markdown(markdown_text, extensions=["fenced_code", "tables", "sane_lists"])
        return f"""
        <html>
          <head>
            <meta charset=\"utf-8\" />
            <style>
              body {{ font-family: Arial, sans-serif; margin: 40px auto; max-width: 980px; color: #1f2937; line-height: 1.6; }}
              h1, h2, h3 {{ color: #111827; }}
              pre {{ background: #f3f4f6; padding: 12px; overflow-x: auto; }}
              table {{ border-collapse: collapse; width: 100%; }}
              th, td {{ border: 1px solid #e5e7eb; padding: 10px; text-align: left; }}
              blockquote {{ border-left: 4px solid #d1d5db; margin: 0; padding-left: 16px; color: #4b5563; }}
            </style>
          </head>
          <body>{body}</body>
        </html>
        """.strip()

    @staticmethod
    def _default_template() -> str:
        template_path = Path(__file__).resolve().parent.parent / "templates" / "proposal_sow.md.j2"
        return template_path.read_text(encoding="utf-8")
