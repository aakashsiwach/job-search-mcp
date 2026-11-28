# JobPilot MCP implementation plan

**Decision:** combine existing project strengths; India-first; JobSpy is the first discovery adapter. This is a build plan, not a claim that all features are already implemented.

## Product requirements

- Discover fresh software/AI/backend roles in India, especially NCR, with city, remote/hybrid/onsite, experience and posting-age filters.
- Normalize and deduplicate cross-board listings while retaining source provenance.
- Match listings to a candidate profile with transparent, evidence-based scoring and missing-skill explanations.
- Save jobs, track application stages, record notes and expose funnel analytics.
- Alert only on new high-quality matches; user opts in to Telegram/email.
- Prepare tailored application material for review; never auto-submit.

## Target architecture

| Component | Choice | Responsibility |
|---|---|---|
| MCP | FastMCP (Python) | Agent-facing tools and typed schemas |
| HTTP API | FastAPI | REST endpoints, health checks, auth boundary |
| Domain/services | Plain Python modules | Search orchestration, matching, tracker, alerts |
| Provider layer | `JobProvider` protocol + registry | JobSpy first; future ATS/public feeds; provider isolation |
| Persistence | PostgreSQL + SQLAlchemy 2 + Alembic | Candidate profiles, jobs, saved jobs, applications, alert cursors |
| Cache/queue | Redis | Short-lived search cache, rate limits, scheduled task coordination |
| Matching | Deterministic scoring first; optional LLM rationale | Reproducible score breakdown and evidence grounding |
| Notifications | Telegram/email adapters | Opt-in notifications, dedupe and delivery status |
| Deployment | Docker; Render-compatible | API/MCP service, managed Postgres and Redis, secrets and health checks |

## Suggested repository layout

```text
job-search-mcp/
├── jobpilot/
│   ├── api.py
│   ├── mcp_server.py
│   ├── config.py
│   ├── domain/       # schemas and enums
│   ├── providers/    # protocol, registry, jobspy adapter
│   ├── services/     # search, normalize, dedupe, match, tracker, alerts
│   ├── persistence/ # models, repositories, migrations
│   └── notifications/
├── tests/
├── docs/
├── .env.example
├── pyproject.toml
├── Dockerfile
└── README.md
```

## Phases and acceptance criteria

### P0 — repository foundation

- Add Python package metadata, configuration validation, logging, formatting/linting and pytest.
- Define normalized job and provider result schemas.
- Add a `JobProvider` protocol and a JobSpy adapter with provider-level exception isolation.
- Tests use mocked provider responses; CI must not scrape live sites.
- **Done when:** `pytest` and lint pass; a mocked multi-provider search returns normalized records and a partial-failure report.

### P1 — search and persistence

- Add PostgreSQL models/migrations for candidate profile, job posting, saved job and application.
- Implement canonical URL normalization and dedupe keys (source ID, canonical URL, conservative title/company/location fingerprint).
- Implement India location aliases, work-mode filters, posted-age filtering and INR salary normalization preserving raw source values.
- **Done when:** repeat searches update an existing job rather than creating duplicates; provider errors are visible without failing healthy providers.

### P2 — MCP + API

- Implement `search_jobs`, `get_job_details`, `save_job`, `list_saved_jobs`, `track_application`, `list_applications`, `match_jobs`, `prepare_application`, `get_job_alerts`, `get_application_stats`.
- Reuse the same service layer from MCP and REST; validate all tool inputs and paginate large results.
- **Done when:** MCP tool tests and API tests exercise identical service behavior.

### P3 — matching and profile

- Parse resume content only after explicit upload; extract skills, titles, experience and location preferences with user-editable confirmation.
- Start with deterministic weighted scoring: role/title, must-have skills, experience, location/work mode, seniority and recency.
- Return matched evidence, missing requirements and score confidence; LLM is optional and cannot add unsupported candidate claims.
- **Done when:** fixed fixture tests are stable and scoring explanations cite resume/JD evidence.

### P4 — alerts and scheduling

- Add scheduled scans, per-user alert thresholds, dedupe cursor, retry/backoff and Telegram/email opt-in.
- Use Redis for coordination and rate limits; no unbounded parallel scrapes.
- **Done when:** rerunning a scan does not resend the same alert and failed providers do not block other alerts.

### P5 — deploy and harden

- Docker image, managed Postgres/Redis, migrations on deploy, `/health` and `/ready`, structured logs, secret management, auth and request limits.
- Add data export/deletion and retention controls for resume/profile data.
- **Done when:** smoke tests pass on deployed staging and no credentials or personal data appear in logs.

## First implementation slice

Build P0 first. Keep the first commit deliberately small: schemas, provider protocol, JobSpy adapter, normalizer/deduper, configuration and tests. Do not begin with an LLM, browser automation, frontend or auto-apply. That sequencing keeps the riskiest dependency (job-board discovery) isolated and testable.