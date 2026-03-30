# Leadgen Apollo Workspace

Internal lead-qualification monorepo for two users, with V1 scope limited to **roofing** and **restaurants**.

## 1) Monorepo File Tree

```text
leadgen-apollo/
├── apps/
│   ├── api/
│   │   ├── app/
│   │   │   ├── api/routes/
│   │   │   │   ├── health.py
│   │   │   │   ├── jobs.py
│   │   │   │   └── leads.py
│   │   │   ├── core/config.py
│   │   │   ├── db/
│   │   │   │   ├── base.py
│   │   │   │   └── session.py
│   │   │   ├── models/
│   │   │   │   ├── enums.py
│   │   │   │   ├── user.py
│   │   │   │   ├── lead.py
│   │   │   │   ├── lead_score.py
│   │   │   │   ├── lead_pipeline.py
│   │   │   │   ├── lead_activity.py
│   │   │   │   └── job_run.py
│   │   │   ├── schemas/
│   │   │   │   ├── common.py
│   │   │   │   ├── lead.py
│   │   │   │   └── job.py
│   │   │   ├── services/
│   │   │   │   ├── auth.py
│   │   │   │   ├── normalization.py
│   │   │   │   ├── leads.py
│   │   │   │   └── jobs.py
│   │   │   ├── seeds/seed.py
│   │   │   └── main.py
│   │   ├── migrations/
│   │   │   ├── env.py
│   │   │   └── versions/20260330_0001_initial.py
│   │   ├── alembic.ini
│   │   ├── .env.example
│   │   ├── pyproject.toml
│   │   └── requirements.txt
│   └── dashboard/
│       ├── app/
│       │   ├── page.tsx
│       │   ├── leads/page.tsx
│       │   ├── leads/[id]/page.tsx
│       │   ├── pipeline/page.tsx
│       │   ├── jobs/page.tsx
│       │   ├── layout.tsx
│       │   └── globals.css
│       ├── components/
│       │   ├── nav.tsx
│       │   ├── leads-table.tsx
│       │   └── pipeline-board.tsx
│       ├── lib/
│       │   ├── api.ts
│       │   ├── mock-data.ts
│       │   └── types.ts
│       ├── package.json
│       ├── next.config.mjs
│       ├── tsconfig.json
│       └── next-env.d.ts
├── packages/
│   ├── scoring/
│   │   ├── src/scoring/engine.py
│   │   └── pyproject.toml
│   ├── clients/
│   │   ├── src/clients/apollo.py
│   │   └── pyproject.toml
│   └── prompts/
│       ├── src/prompts/explanations.py
│       └── pyproject.toml
├── docker-compose.yml
├── Makefile
└── README.md
```

## 2) Backend Scaffold (FastAPI)

- Framework: FastAPI
- DB layer: SQLAlchemy 2.x
- Validation: Pydantic v2
- Config: environment-based (`app/core/config.py`)
- Auth: basic placeholder via `X-User-Id` with optional bypass (`AUTH_BYPASS=true`)
- Scheduler security: optional `X-Job-Token` (`JOB_RUNNER_TOKEN`)

### Required API Routes

- `GET /health`
- `GET /leads`
- `GET /leads/{id}`
- `POST /leads/{id}/status`
- `POST /leads/{id}/assign`
- `POST /leads/{id}/note`
- `GET /jobs`
- `POST /jobs/run/apollo-import`
- `POST /jobs/run/score-leads`
- `POST /jobs/run/daily-digest`

## 3) SQL Models

Implemented models (all required):

- `users`
- `leads`
- `lead_scores`
- `lead_pipeline`
- `lead_activity`
- `job_runs`

Pipeline statuses implemented exactly:

- `NEW`
- `QUALIFIED`
- `REVIEWING`
- `READY_TO_CONTACT`
- `CONTACTED`
- `RESPONDED`
- `CLOSED_WON`
- `CLOSED_LOST`
- `DISQUALIFIED`

## 4) First Migration

- Alembic revision: `20260330_0001`
- File: `apps/api/migrations/versions/20260330_0001_initial.py`
- Creates all required enums and tables.

## 5) Local Postgres (Docker)

`docker-compose.yml` provisions:

- Postgres 16 (`leadgen-postgres`)
- DB: `leadgen`
- User/Password: `leadgen` / `leadgen`
- Port: `5432`

## 6) Apollo Client Stub

- Package: `packages/clients`
- File: `packages/clients/src/clients/apollo.py`
- `ApolloClient.search_leads(vertical, limit)` returns deterministic stub data for both V1 verticals.

## 7) Deterministic Scoring Engine

- Package: `packages/scoring`
- File: `packages/scoring/src/scoring/engine.py`
- Rule-based scoring dimensions:
  - segment fit
  - revenue fit
  - contactability
  - digital presence
  - geo fit
- Output includes total score, grade, breakdown, reasons.

## 8) Seed Data

- Script: `apps/api/app/seeds/seed.py`
- Seeds:
  - 2 users
  - mixed roofing + restaurant leads
  - normalized fields
  - pipeline rows
  - score rows
  - activity timeline
  - job_run sample

## 9) Dashboard Skeleton (Next.js)

Pages implemented:

- home dashboard (`/`)
- leads table with filters (`/leads`)
- lead detail (`/leads/[id]`)
- kanban pipeline (`/pipeline`)
- jobs page (`/jobs`)

`lib/api.ts` fetches backend data and falls back to realistic mock data if API is unavailable.

## 10) Local Run Instructions

### Prerequisites

- Python 3.11+
- Node 20+
- Docker

### Setup

```bash
cp apps/api/.env.example apps/api/.env
docker compose up -d

python3 -m venv .venv
source .venv/bin/activate
pip install -r apps/api/requirements.txt
pip install -e packages/scoring -e packages/clients -e packages/prompts

cd apps/api && alembic upgrade head && cd ../..
cd apps/api && python -m app.seeds.seed && cd ../..
```

### Run API

```bash
cd apps/api
uvicorn app.main:app --reload --port 8000
```

### Run Dashboard

```bash
cd apps/dashboard
npm install
npm run dev
```

## Production Target Mapping

- `apps/dashboard` -> AWS Amplify
- `apps/api` -> AWS App Runner
- PostgreSQL -> AWS RDS
- EventBridge Scheduler -> call secure job endpoints (`POST /jobs/run/*`) with `X-Job-Token`

## Notes

- Dedupe + normalization run during `apollo-import` job.
- Scoring is deterministic only.
- LLM is isolated to explanation/angle generation pathway (currently scaffolded with prompt + fallback text).

## Action Layer Update

This pass adds an operator decision/action layer without changing core architecture:

- New `lead_actions` table and APIs:
  - `POST /leads/{id}/action`
  - `GET /leads/{id}/actions`
- Pipeline transitions from actions:
  - `APPROVE_FOR_OUTREACH` -> `READY_TO_CONTACT`
  - `MARK_CONTACTED` -> `CONTACTED`
  - `MARK_RESPONDED` -> `RESPONDED`
  - `REJECT` -> `DISQUALIFIED`
- `lead_scores.recommended_outreach` added.
- `leads.pain_signal_tags` added and normalized as an array.
- `lead_pipeline.stale_at` added:
  - `NEW`: +48h
  - `CONTACTED`: +3d
- `job_runs.step` added for step-level observability (`apollo_import`, `enrichment`, `scoring`, `explanation`).
- Dashboard upgrades:
  - pain-signal tag filter + tag chips on leads table
  - lead detail operator strip with action buttons and action history

## Communication Logging Update

This pass adds structured outreach communication tracking (logging only, no sending):

- New table: `lead_communications`
  - `id`, `lead_id`, `type`, `direction`, `content`, `created_by`, `created_at`
- New APIs:
  - `POST /leads/{id}/communication`
  - `GET /leads/{id}/communications`
- Action integration:
  - `MARK_CONTACTED` now requires `payload.channel` and `payload.content` and logs outbound communication
  - `MARK_RESPONDED` now requires `payload.content` (optional `payload.channel`, defaults to `note`) and logs inbound communication
- Dashboard lead detail now includes:
  - communication timeline (direction, channel, timestamp, content)
  - modal-based capture flow for `MARK_CONTACTED` and `MARK_RESPONDED`

## Follow-up Planning Update

This pass adds deterministic, operator-assisted next-step planning (no automation, no sending):

- New table: `lead_followups`
  - `id`, `lead_id`, `status`, `due_at`, `followup_type`, `prompt_text`, `created_by`, `completed_at`, `canceled_at`, `created_at`
- Deterministic follow-up rules:
  - `CONTACTED`: create default follow-up due in 3 days if no pending follow-up exists
  - `RESPONDED`: no automatic follow-up creation
  - `DISQUALIFIED`, `CLOSED_LOST`, `CLOSED_WON`: cancel pending follow-ups
- New APIs:
  - `GET /leads/{id}/followups`
  - `POST /leads/{id}/followups`
  - `POST /followups/{id}/complete`
  - `POST /followups/{id}/cancel`
  - `GET /followups` with filters (`status`, `overdue`, `owner_user_id`, `due_before`)
- Dashboard updates:
  - lead detail `Next Steps` section with create/complete/cancel controls
  - new `/followups` page with overdue highlighting
