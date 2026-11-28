# JobPilot MCP

India-first job discovery and career workflow MCP server. JobPilot aggregates public job listings, normalizes and deduplicates them, scores them against a candidate profile, and keeps a reviewable application pipeline.

> **Status:** early foundation scaffold. Search adapter, FastAPI health/search routes, MCP search tool, schemas and initial tests are in place. Persistence, matching, tracker, alerts and deployment are roadmap items.
> **Safety:** discovery and preparation only by default. JobPilot does not log into job boards, bypass CAPTCHAs, evade access controls, or submit applications. A user must review and complete every application.

## Product direction

- **Market:** India first (NCR, Bengaluru, Hyderabad, Pune, Mumbai, Chennai; remote/hybrid/onsite).
- **Approach:** combine proven open-source components and workflows through adapters; do not copy entire applications.
- **Primary discovery engine:** [JobSpy](https://github.com/speedyapply/JobSpy) (`python-jobspy`) for supported public search providers, including Naukri and India-enabled Indeed/LinkedIn search.
- **Workflow inspiration:** [career-ops](https://github.com/career-ops-hq/career-ops) for evidence-based fit evaluation and human-in-the-loop application preparation.
- **India-specific research:** [Naukri Job Hunter](https://github.com/psflwork/naukri-job-hunter) for India filters and user-facing workflow lessons. Its browser login/automation path is deliberately not adopted.
- **MCP integration reference:** [openings-mcp](https://github.com/amikai/openings-mcp) for a provider-oriented, public-endpoint search model; consider it as a separately deployed optional provider rather than porting its Go implementation.
- **Alerts/UI reference:** [Insideofcub/job-hunter-agent](https://github.com/Insideofcub/job-hunter-agent) for posting-age filters and Telegram alert patterns.

## Local development

Python 3.11+ and [uv](https://docs.astral.sh/uv/) are recommended.

```bash
uv sync --extra dev
uv run uvicorn jobpilot.api:app --reload
```

API health: `GET /health`

Search example:

```bash
curl "http://127.0.0.1:8000/jobs/search?query=Python%20Backend%20Engineer&location=Gurugram"
```

Run MCP over stdio:

```bash
uv run python -m jobpilot.mcp_server
```

The first search contacts configured public job sources. It may be rate-limited or return partial results; tests do not make live provider requests.

## Initial MCP tool

- `search_jobs`: query public India-focused providers with role, location, posting-age and remote filters.

## Planned MCP tools

- `get_job_details`: retrieve a stored listing and its provenance.
- `match_jobs`: score saved jobs against a candidate profile with an explainable breakdown.
- `save_job` / `list_saved_jobs`: manage a shortlist.
- `track_application` / `list_applications`: record status, dates and notes.
- `prepare_application`: produce a tailored CV/cover-letter/answer draft for review; never submit it.
- `get_job_alerts`: retrieve newly discovered matches.
- `get_application_stats`: show application analytics.

## Architecture and decisions

See [docs/REPOSITORY_RESEARCH.md](docs/REPOSITORY_RESEARCH.md) and [docs/IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md) for the upstream license review, integration compatibility, risks and phased plan.

## License

JobPilot MCP is MIT licensed. Third-party dependencies retain their own licenses; see dependency metadata and repository research notes.
