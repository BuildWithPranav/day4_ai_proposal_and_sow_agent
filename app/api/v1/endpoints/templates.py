from fastapi import APIRouter, Depends, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.rate_limit import limiter
from app.core.security import require_api_key
from app.db.models.proposal_template import ProposalTemplate
from app.db.session import get_db_session
from app.schemas.template import ProposalTemplateCreate, ProposalTemplateResponse

router = APIRouter(dependencies=[Depends(require_api_key)])


@router.get("", response_model=list[ProposalTemplateResponse])
@limiter.limit("30/minute")
async def list_templates(request: Request, session: AsyncSession = Depends(get_db_session)) -> list[ProposalTemplate]:
    return list((await session.execute(select(ProposalTemplate).order_by(ProposalTemplate.created_at.desc()))).scalars().all())


@router.post("", response_model=ProposalTemplateResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("10/minute")
async def create_template(
    request: Request,
    payload: ProposalTemplateCreate,
    session: AsyncSession = Depends(get_db_session),
) -> ProposalTemplate:
    template = ProposalTemplate(**payload.model_dump())
    session.add(template)
    await session.commit()
    await session.refresh(template)
    return template
