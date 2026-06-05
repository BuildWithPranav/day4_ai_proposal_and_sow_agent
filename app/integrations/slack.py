import logging

import httpx

from app.core.config import Settings
from app.db.models.deal import Deal
from app.db.models.proposal_draft import ProposalDraft
from app.schemas.llm import DiscoveryExtraction

logger = logging.getLogger(__name__)


class SlackNotifier:
    def __init__(self, settings: Settings):
        self.settings = settings

    async def send_review_request(self, draft: ProposalDraft, deal: Deal, extraction: DiscoveryExtraction) -> None:
        if not self.settings.slack_webhook_url:
            logger.info("Slack webhook not configured; skipping review notification", extra={"draft_id": draft.id})
            return

        approval_url = f"{self.settings.public_base_url}/v1/public/proposals/review/{draft.approval_token}"
        pain_points = "\n".join(f"• {item}" for item in extraction.pain_points[:5]) or "• Not detected"
        deliverables = "\n".join(f"• {item}" for item in extraction.deliverables[:5]) or "• Not detected"
        payload = {
            "text": f"Proposal draft ready for review: {draft.title}",
            "blocks": [
                {"type": "header", "text": {"type": "plain_text", "text": "Proposal Draft Ready"}},
                {
                    "type": "section",
                    "fields": [
                        {"type": "mrkdwn", "text": f"*Company*\n{deal.company_name}"},
                        {"type": "mrkdwn", "text": f"*Status*\n{draft.status}"},
                        {"type": "mrkdwn", "text": f"*Budget*\n{extraction.budget_range or 'Unknown'}"},
                        {"type": "mrkdwn", "text": f"*Timeline*\n{extraction.timeline or 'Unknown'}"},
                    ],
                },
                {"type": "section", "text": {"type": "mrkdwn", "text": f"*Pain Points*\n{pain_points}"}},
                {"type": "section", "text": {"type": "mrkdwn", "text": f"*Deliverables*\n{deliverables}"}},
                {
                    "type": "actions",
                    "elements": [
                        {"type": "button", "text": {"type": "plain_text", "text": "Review & Approve"}, "url": approval_url}
                    ],
                },
            ],
        }
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(self.settings.slack_webhook_url, json=payload)
            response.raise_for_status()
