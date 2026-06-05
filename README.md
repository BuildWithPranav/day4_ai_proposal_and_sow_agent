# 📝 Proposal & SOW Generator Agent

> **A production-grade AI agent that converts discovery call transcripts into client-ready proposals and Statements of Work — with approval workflows, Slack notifications, and automated delivery.**

---

## 📸 Overview

Paste in a sales call transcript → AI extracts requirements → selects the right template → generates a polished Proposal/SOW in Markdown + HTML → sends an approval link → delivers to the client automatically.

Zero manual writing. Human approval before anything goes out.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    API Consumer / Client                    │
│         REST · X-API-Key auth · Rate limited (60/min)       │
└────────────────────────┬────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│                   FastAPI Application                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │  Intake API  │  │ Proposals API│  │  Templates API   │  │
│  │  /v1/intake  │  │  /v1/proposals│ │  /v1/templates   │  │
│  └──────┬───────┘  └──────┬───────┘  └──────────────────┘  │
│         └─────────────────┘                                 │
│                    │                                        │
│  ┌─────────────────▼──────────────────────────────────┐    │
│  │           Celery Background Worker                 │    │
│  │                                                    │    │
│  │  1. Extract requirements (OpenAI GPT-4.1-mini)     │    │
│  │  2. Select best template (scored matching)         │    │
│  │  3. Render Markdown + HTML via Jinja2              │    │
│  │  4. Generate approval token (72hr TTL)             │    │
│  │  5. Notify via Slack webhook                       │    │
│  │  6. Send approval link via SendGrid                │    │
│  └─────────────────┬──────────────────────────────────┘    │
│                    │                                        │
│  ┌─────────────────▼──────────────────────────────────┐    │
│  │     SQLite (dev) / PostgreSQL (prod) + Redis        │    │
│  │     Deals · Transcripts · Drafts · Templates        │    │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## 🤖 How the Pipeline Works

1. **Ingest Transcript** → POST discovery call transcript + deal info to `/v1/intake`
2. **Background Processing** → Celery worker picks it up immediately
3. **AI Extraction** → GPT-4.1-mini extracts: scope, deliverables, timeline, budget, tech stack, proposal title
4. **Template Selection** → Scored matching picks the best proposal template from DB
5. **Document Generation** → Jinja2 renders Markdown + HTML from template + extracted data
6. **Approval Workflow** → Unique token generated, 72-hour expiry, approval link sent to team
7. **Slack Notification** → Team gets notified instantly when a draft is ready
8. **Client Delivery** → On approval, SendGrid sends the final proposal to the client (optional)

---

## 📁 Folder Structure

```
proposal-sow-generator-agent/
├── app/
│   ├── api/v1/endpoints/     # intake, proposals, templates, health, public_review
│   ├── core/                 # config, security, rate_limit, logging
│   ├── db/                   # async SQLAlchemy, models (Deal, Transcript, Draft, Template)
│   ├── integrations/         # Slack webhook, SendGrid email
│   ├── schemas/              # Pydantic models for intake, proposals, LLM output
│   ├── services/
│   │   ├── llm/              # OpenAI provider + extraction prompts
│   │   ├── proposal_pipeline.py  # Core orchestration logic
│   │   └── template_selector.py  # Scored template matching
│   ├── tasks/                # Celery app + async proposal tasks
│   ├── templates/            # Jinja2 proposal/SOW template (.md.j2)
│   └── main.py
├── docs/
│   ├── architecture.md
│   ├── api.md
│   ├── deployment.md
│   └── client-onboarding.md
├── examples/
│   └── sample_transcript_ingest.json
├── tests/
│   └── test_template_selector.py
├── .env.example
├── docker-compose.yml
├── Dockerfile
├── Makefile
└── requirements.txt
```

---

## ⚡ Quick Start

### 1. Clone & Configure
```bash
git clone <repo-url>
cd proposal-sow-generator-agent
cp .env.example .env
# Add OPENAI_API_KEY and optionally SLACK_WEBHOOK_URL, SENDGRID_API_KEY
```

### 2. Install & Run
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### 3. Run with Docker (includes Redis + Celery)
```bash
docker-compose up --build
```

Open API docs: http://localhost:8000/docs

### 4. Test with Sample Transcript
```bash
curl -X POST http://localhost:8000/v1/intake \
  -H "X-API-Key: dev-internal-key" \
  -H "Content-Type: application/json" \
  -d @examples/sample_transcript_ingest.json
```

---

## 📡 API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/v1/intake` | Ingest transcript + deal → trigger pipeline |
| `GET` | `/v1/proposals` | List all proposal drafts |
| `GET` | `/v1/proposals/{id}` | Get a specific draft |
| `POST` | `/v1/proposals/{id}/approve` | Approve + trigger client delivery |
| `GET` | `/v1/templates` | List proposal templates |
| `GET` | `/v1/public/review/{token}` | Public approval link (no auth) |
| `GET` | `/v1/health` | Health check |
| `GET` | `/docs` | Swagger UI |

---

## ⚙️ Configuration

| Variable | Description |
|----------|-------------|
| `OPENAI_API_KEY` | OpenAI API key (required) |
| `OPENAI_MODEL` | Model to use (default: `gpt-4.1-mini`) |
| `DATABASE_URL` | SQLite (dev) or PostgreSQL URL |
| `REDIS_URL` | Redis connection for Celery |
| `SLACK_WEBHOOK_URL` | Optional Slack notifications |
| `SENDGRID_API_KEY` | Optional email delivery |
| `APPROVAL_LINK_TTL_HOURS` | Approval token expiry (default: 72hrs) |
| `AUTO_SEND_ON_APPROVAL` | Auto-send to client on approval (default: false) |
| `INTERNAL_API_KEY` | API key for internal endpoints |

---

## 🔒 Security Notes

- All secrets loaded from `.env` — never hardcoded
- `X-API-Key` authentication on all internal endpoints
- Approval tokens are time-limited (72hr TTL)
- Rate limiting: 60 requests/minute by default
- Auto client delivery disabled by default — requires explicit opt-in
- CI/CD pipeline included (`.github/workflows/ci.yml`)

---

## 🚀 Scaling Path

| Stage | Upgrade |
|-------|---------|
| **Now** | SQLite + single Celery worker |
| **10 clients** | PostgreSQL + Redis Cluster |
| **SaaS** | Multi-tenant deals, per-client templates, HubSpot/Zoho CRM push |
| **Enterprise** | Webhook triggers from Zoom/Meet transcripts, DocuSign e-sign integration |

---

## 📦 Built With

- **FastAPI** — Async Python web framework
- **Celery + Redis** — Background task processing
- **OpenAI GPT-4.1-mini** — Requirement extraction + proposal drafting
- **SQLAlchemy Async** — SQLite locally, PostgreSQL-ready
- **Jinja2** — Proposal/SOW template rendering
- **SendGrid** — Optional email delivery
- **Slack Webhooks** — Team notifications
- **Docker** — Reproducible deployment

---

*Day 4/27 — Built by Pranav | IIT Kharagpur · AI Automation Agency*