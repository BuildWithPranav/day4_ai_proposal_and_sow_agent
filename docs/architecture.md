# Architecture Explanation

## System Objective

Convert post-discovery call transcripts into high-quality proposal and SOW drafts with a human approval checkpoint.

## High-Level Components

### 1. Intake API
Receives transcript payloads and deal metadata. This can be connected to:
- manual upload workflows,
- Fireflies exports,
- Zoom transcript ingestion,
- CRM-triggered automations.

### 2. Persistence Layer
Stores:
- deals,
- transcripts,
- proposal templates,
- generated drafts,
- review metadata,
- delivery status.

### 3. Processing Worker
Background Celery task executes the core pipeline:
1. load transcript,
2. extract structured requirements,
3. select best template,
4. render draft,
5. notify reviewer.

### 4. LLM Extraction Layer
`OpenAIProposalLLM` handles structured requirement extraction.

Fallback mode exists when no LLM key is configured so the system remains demoable and partially usable without external inference.

### 5. Template Selection Layer
Scores templates using:
- service-line overlap,
- industry overlap,
- keyword/tag overlap.

This keeps the MVP deterministic and easy to audit.

### 6. Proposal Renderer
Uses Jinja2 Markdown templates, then renders HTML for preview/review.

### 7. Review Gateway
Provides an expiring tokenized review page for quick sales/ops approval.

### 8. Delivery Layer
Approved drafts can be sent to the client via SendGrid.

## Data Flow

```text
Discovery Call -> Transcript -> Intake API -> DB -> Celery Worker
-> LLM Extraction -> Template Match -> Proposal Render -> Draft Stored
-> Slack / Review Link -> Human Approval -> SendGrid Delivery
```

## Why this is commercially strong

- highly visible ROI,
- fits agency services and productized implementation,
- easy to bundle with CRM automation,
- natural expansion path into SaaS.

## Multi-Tenant SaaS Evolution Path

To convert this into SaaS later:
- add organizations table,
- attach deals/templates/drafts to org_id,
- add RBAC and JWT auth,
- move generated docs to S3-compatible object storage,
- add usage metering and Stripe billing,
- isolate queues by workload priority.
