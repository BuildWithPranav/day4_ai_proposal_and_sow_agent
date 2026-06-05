import html

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.rate_limit import limiter
from app.db.session import get_db_session
from app.services.proposal_pipeline import ProposalPipelineService

router = APIRouter()


@router.get("/review/{approval_token}", response_class=HTMLResponse)
@limiter.limit("30/minute")
async def review_page(
    request: Request,
    approval_token: str,
    session: AsyncSession = Depends(get_db_session),
) -> HTMLResponse:
    service = ProposalPipelineService(session)
    draft = await service.get_draft_by_token(approval_token)
    escaped_srcdoc = html.escape(draft.draft_html, quote=True)
    page = f"""
    <html>
      <head>
        <meta charset=\"utf-8\" />
        <title>{draft.title}</title>
        <style>
          body {{ font-family: Arial, sans-serif; background: #f8fafc; margin: 0; color: #0f172a; }}
          .container {{ max-width: 1120px; margin: 24px auto; background: white; border-radius: 16px; padding: 24px 32px; box-shadow: 0 10px 30px rgba(15, 23, 42, 0.08); }}
          .banner {{ display: flex; justify-content: space-between; align-items: center; gap: 16px; }}
          .muted {{ color: #475569; }}
          .actions {{ display: flex; gap: 12px; margin: 24px 0; }}
          button {{ border: none; border-radius: 10px; padding: 12px 16px; cursor: pointer; font-weight: 700; }}
          .approve {{ background: #16a34a; color: white; }}
          .reject {{ background: #dc2626; color: white; }}
          input, textarea {{ width: 100%; padding: 12px; margin-top: 8px; border: 1px solid #cbd5e1; border-radius: 10px; box-sizing: border-box; }}
          iframe {{ width: 100%; min-height: 900px; border: 1px solid #e2e8f0; border-radius: 12px; }}
        </style>
      </head>
      <body>
        <div class=\"container\">
          <div class=\"banner\">
            <div>
              <h1>{draft.title}</h1>
              <p class=\"muted\">Status: {draft.status} · Draft ID: {draft.id}</p>
            </div>
            <div><strong>Expires:</strong> {draft.approval_token_expires_at}</div>
          </div>
          <form method=\"post\">
            <label>Reviewer name<input type=\"text\" name=\"reviewer_name\" placeholder=\"Your name\" required /></label>
            <label>Notes<textarea name=\"reviewer_notes\" placeholder=\"Optional comments or revision notes\"></textarea></label>
            <div class=\"actions\">
              <button class=\"approve\" type=\"submit\" name=\"decision\" value=\"approve\">Approve Draft</button>
              <button class=\"reject\" type=\"submit\" name=\"decision\" value=\"reject\">Reject Draft</button>
            </div>
          </form>
          <iframe srcdoc='{escaped_srcdoc}'></iframe>
        </div>
      </body>
    </html>
    """
    return HTMLResponse(content=page)


@router.post("/review/{approval_token}", response_class=HTMLResponse)
@limiter.limit("20/minute")
async def submit_review(
    request: Request,
    approval_token: str,
    reviewer_name: str = Form(...),
    decision: str = Form(...),
    reviewer_notes: str | None = Form(default=None),
    session: AsyncSession = Depends(get_db_session),
) -> HTMLResponse:
    service = ProposalPipelineService(session)
    draft = await service.review_draft(approval_token, decision, reviewer_name, reviewer_notes)
    content = f"""
    <html>
      <body style=\"font-family: Arial, sans-serif; padding: 40px; background: #f8fafc;\">
        <div style=\"max-width: 720px; margin: 0 auto; background: white; border-radius: 16px; padding: 24px;\">
          <h1>Review recorded</h1>
          <p><strong>Draft:</strong> {draft.title}</p>
          <p><strong>Status:</strong> {draft.status}</p>
          <p><strong>Reviewer:</strong> {draft.reviewer_name}</p>
          <p><strong>Notes:</strong> {draft.reviewer_notes or 'None'}</p>
        </div>
      </body>
    </html>
    """
    return HTMLResponse(content=content)
