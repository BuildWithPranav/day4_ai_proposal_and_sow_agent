from celery import Celery

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "proposal_sow_agent",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.tasks.proposal_tasks"],
)

celery_app.conf.update(
    task_always_eager=settings.celery_task_always_eager,
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)
