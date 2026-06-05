import logging
from datetime import UTC, datetime

import httpx

from app.core.config import Settings
from app.db.models.deal import Deal
from app.db.models.proposal_draft import ProposalDraft

logger = logging.getLogger(__name__)


class EmailSender:
    def __init__(self, settings: Settings):
        self.settings = settings

    async def send_proposal(self, draft: ProposalDraft, deal: Deal, recipient_email: str, subject: str, message: str) -> datetime:
        if not self.settings.sendgrid_api_key:
            raise RuntimeError("SendGrid API key not configured")

        payload = {
            "personalizations": [{"to": [{"email": recipient_email}], "subject": subject}],
            "from": {"email": self.settings.default_from_email},
            "content": [
                {"type": "text/plain", "value": message},
                {"type": "text/html", "value": draft.draft_html},
            ],
        }
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(
                "https://api.sendgrid.com/v3/mail/send",
                headers={"Authorization": f"Bearer {self.settings.sendgrid_api_key}"},
                json=payload,
            )
            response.raise_for_status()
        logger.info("Proposal sent to client", extra={"draft_id": draft.id, "recipient_email": recipient_email})
        return datetime.now(UTC)
