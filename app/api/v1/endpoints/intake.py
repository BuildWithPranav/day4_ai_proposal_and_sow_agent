import logging

from fastapi import APIRouter, Depends, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.rate_limit import limiter
from app.core.security import require_api_key
from app.db.models.deal import Deal
from app.db.models.transcript import Transcript
from app.db.session import get_db_session
from app.schemas.intake import TranscriptIngestRequest, TranscriptResponse
from app.services.proposal_pipeline import ProposalPipelineService
from app.tasks.proposal_tasks import process_transcript

router = APIRouter(dependencies=[Depends(require_api_key)])
logger = logging.getLogger(__name__)


@router.post("/transcripts", response_model=TranscriptResponse, status_code=status.HTTP_202_ACCEPTED)
@limiter.limit("15/minute")
async def ingest_transcript(
    request: Request,
    payload: TranscriptIngestRequest,
    session: AsyncSession = Depends(get_db_session),
) -> Transcript:

    deal = None
    if payload.deal.external_id:
        deal = (
            await session.execute(select(Deal).where(Deal.external_id == payload.deal.external_id))
        ).scalars().first()

    if deal is None:
        deal = Deal(**payload.deal.model_dump())
        session.add(deal)
        await session.flush()
    else:
        deal.company_name = payload.deal.company_name
        deal.contact_name = payload.deal.contact_name
        deal.contact_email = payload.deal.contact_email
        deal.industry = payload.deal.industry
        deal.service_interest = payload.deal.service_interest
        deal.sales_owner = payload.deal.sales_owner
        deal.notes = payload.deal.notes
        deal.metadata_json = payload.deal.metadata_json

    transcript = Transcript(
        deal_id=deal.id,
        source=payload.source,
        call_title=payload.call_title,
        raw_text=payload.raw_text,
        speaker_metadata=payload.speaker_metadata,
        source_metadata=payload.source_metadata,
        processing_status="queued",
    )
    session.add(transcript)
    await session.commit()
    await session.refresh(transcript)

    if payload.auto_process:
        try:
            process_transcript.delay(transcript.id)
        except Exception:
            logger.warning("Celery dispatch failed; processing transcript inline", extra={"transcript_id": transcript.id})
            service = ProposalPipelineService(session)
            await service.process_transcript(transcript.id)
            await session.refresh(transcript)

    return transcript
