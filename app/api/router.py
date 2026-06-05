from fastapi import APIRouter

from app.api.v1.endpoints import health, intake, proposals, public_review, templates

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(intake.router, prefix="/v1/intake", tags=["intake"])
api_router.include_router(templates.router, prefix="/v1/templates", tags=["templates"])
api_router.include_router(proposals.router, prefix="/v1/proposals", tags=["proposals"])
api_router.include_router(public_review.router, prefix="/v1/public/proposals", tags=["public-review"])
