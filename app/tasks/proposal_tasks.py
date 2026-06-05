import asyncio
import logging

from app.db.session import AsyncSessionLocal
from app.services.proposal_pipeline import ProposalPipelineService
from app.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="app.tasks.process_transcript", bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_jitter=True, max_retries=3)
def process_transcript(self, transcript_id: str) -> dict:
    return asyncio.run(_run(transcript_id))


async def _run(transcript_id: str) -> dict:
    async with AsyncSessionLocal() as session:
        service = ProposalPipelineService(session)
        draft = await service.process_transcript(transcript_id)
        logger.info("Celery task completed", extra={"draft_id": draft.id, "transcript_id": transcript_id})
        return {"draft_id": draft.id, "status": draft.status}
