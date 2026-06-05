# API Documentation

## Authentication

Protected endpoints require:

```http
X-API-Key: <your-internal-api-key>
```

## Endpoints

### Health

#### `GET /health/live`
Basic liveness probe.

#### `GET /health/ready`
Readiness probe.

### Intake

#### `POST /v1/intake/transcripts`
Create a deal/transcript pair and optionally trigger proposal generation.

Request body:

```json
{
  "deal": {
    "external_id": "deal-001",
    "company_name": "Acme Growth",
    "contact_name": "Rohan Mehta",
    "contact_email": "rohan@acmegrowth.com",
    "industry": "agency",
    "service_interest": "AI proposal automation",
    "sales_owner": "founder"
  },
  "raw_text": "discovery call transcript...",
  "source": "fireflies",
  "call_title": "Acme discovery call",
  "speaker_metadata": {},
  "source_metadata": {},
  "auto_process": true
}
```

Response: transcript object with processing status.

### Templates

#### `GET /v1/templates`
List available proposal templates.

#### `POST /v1/templates`
Create a new template.

### Proposals

#### `GET /v1/proposals/{draft_id}`
Fetch a generated proposal draft.

#### `POST /v1/proposals/review/{approval_token}`
Approve or reject a draft using JSON instead of the HTML review page.

Request body:

```json
{
  "decision": "approve",
  "reviewer_name": "Aman",
  "reviewer_notes": "Looks good. Send it."
}
```

#### `POST /v1/proposals/{draft_id}/send`
Send an approved draft to the client.

Request body:

```json
{
  "recipient_email": "client@example.com",
  "subject": "Your proposal",
  "message": "Please review the attached proposal draft."
}
```

### Public Review

#### `GET /v1/public/proposals/review/{approval_token}`
Open HTML review page.

#### `POST /v1/public/proposals/review/{approval_token}`
Submit approval or rejection from the HTML form.
