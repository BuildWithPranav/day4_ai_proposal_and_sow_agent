from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.rate_limit import limiter
from app.core.security import require_api_key
from app.db.session import get_db_session
from app.schemas.proposal import ProposalDraftResponse, ReviewDecisionRequest, SendProposalRequest
from app.services.proposal_pipeline import ProposalPipelineService

router = APIRouter(dependencies=[Depends(require_api_key)])


@router.get("/{draft_id}", response_model=ProposalDraftResponse)
@limiter.limit("60/minute")
async def get_draft(
    request: Request,
    draft_id: str,
    session: AsyncSession = Depends(get_db_session),
) -> ProposalDraftResponse:
    service = ProposalPipelineService(session)
    return await service.get_draft_by_id(draft_id)


@router.post("/{draft_id}/send", response_model=ProposalDraftResponse)
@limiter.limit("15/minute")
async def send_draft(
    request: Request,
    draft_id: str,
    payload: SendProposalRequest,
    session: AsyncSession = Depends(get_db_session),
) -> ProposalDraftResponse:
    service = ProposalPipelineService(session)
    return await service.send_to_client(
        draft_id=draft_id,
        recipient_email=payload.recipient_email,
        subject=payload.subject,
        message=payload.message,
    )


@router.post("/review/{approval_token}", response_model=ProposalDraftResponse)
@limiter.limit("20/minute")
async def review_draft(
    request: Request,
    approval_token: str,
    payload: ReviewDecisionRequest,
    session: AsyncSession = Depends(get_db_session),
) -> ProposalDraftResponse:
    service = ProposalPipelineService(session)
    return await service.review_draft(
        approval_token=approval_token,
        decision=payload.decision,
        reviewer_name=payload.reviewer_name,
        reviewer_notes=payload.reviewer_notes,
    )
