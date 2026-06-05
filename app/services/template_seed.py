from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.proposal_template import ProposalTemplate


DEFAULT_TEMPLATES = [
    {
        "name": "AI Proposal & SOW Automation",
        "service_line": "AI proposal automation",
        "industries": ["b2b services", "agency", "software"],
        "tags": ["proposal", "sow", "slack", "transcript", "sales automation"],
        "description": "Optimized for discovery-call-to-proposal automation workflows.",
    },
    {
        "name": "Lead Gen Automation Stack",
        "service_line": "lead generation automation",
        "industries": ["agency", "real estate", "saas"],
        "tags": ["lead generation", "crm", "outreach", "qualification"],
        "description": "Outbound and inbound lead pipeline automation template.",
    },
    {
        "name": "Voice AI Intake Agent",
        "service_line": "voice ai",
        "industries": ["healthcare", "real estate", "services"],
        "tags": ["voice", "twilio", "call handling", "scheduling"],
        "description": "Voice agent and scheduling workflow template.",
    },
]


async def seed_default_templates(session: AsyncSession) -> None:
    existing = (await session.execute(select(ProposalTemplate.name))).scalars().all()
    existing_names = set(existing)
    for item in DEFAULT_TEMPLATES:
        if item["name"] in existing_names:
            continue
        session.add(ProposalTemplate(**item))
    await session.commit()
