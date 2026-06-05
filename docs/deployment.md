# Deployment Guide

## Production Checklist

- switch to PostgreSQL
- use managed Redis
- store secrets in platform secret manager
- set `CELERY_TASK_ALWAYS_EAGER=false`
- configure `OPENAI_API_KEY`
- configure `SLACK_WEBHOOK_URL`
- configure `SENDGRID_API_KEY`
- set a strong `INTERNAL_API_KEY`
- set correct `PUBLIC_BASE_URL`

## Recommended Production Environment Variables

```env
APP_ENV=production
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/proposal_agent
REDIS_URL=redis://host:6379/0
INTERNAL_API_KEY=super-long-random-secret
OPENAI_API_KEY=...
OPENAI_MODEL=gpt-4.1-mini
SLACK_WEBHOOK_URL=...
SENDGRID_API_KEY=...
PUBLIC_BASE_URL=https://proposal-agent.yourdomain.com
CELERY_TASK_ALWAYS_EAGER=false
```

## Docker Deployment

Build and run:

```bash
docker build -t proposal-sow-agent .
docker run --env-file .env -p 8000:8000 proposal-sow-agent
```

Worker:

```bash
docker run --env-file .env proposal-sow-agent celery -A app.tasks.celery_app.celery_app worker --loglevel=INFO
```

## Reverse Proxy Notes

If deploying behind Nginx/Caddy/Traefik:
- terminate TLS at the proxy,
- pass `X-Forwarded-For`,
- enable request body size limits appropriate for transcript uploads,
- add IP allowlisting for internal webhook sources where possible.

## Production Hardening

- add Alembic migrations before live client rollouts,
- add Sentry or similar error reporting,
- add Prometheus/OpenTelemetry metrics,
- add dead-letter queue for failed transcript jobs,
- add object storage for exported proposal artifacts,
- add webhook signature validation for Fireflies/Zoom integrations.
