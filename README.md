# JobPilot MCP

India-first job discovery and career workflow MCP server. JobPilot aggregates public job listings, normalizes and deduplicates them, scores them against a candidate profile, and keeps a reviewable application pipeline.

> **Status:** architecture and implementation plan established; initial code scaffold is being bootstrapped.
> **Safety:** discovery and preparation only by default. JobPilot does not log into job boards, bypass CAPTCHAs, evade access controls, or submit applications. A user must review and complete every application.

## Product direction

- **Market:** India first (NCR, Bengaluru, Hyderabad, Pune, Mumbai, Chennai; remote/hybrid/onsite).
- **Approach:** combine proven open-source components and workflows through adapters; do not copy entire applications.
- **Primary discovery engine:** [JobSpy](https://github.com/speedyapply/JobSpy) (`python-jobspy`) for supported public search providers, including Naukri and India-enabled Indeed/LinkedIn search.
- **Workflow inspiration:** [career-ops](https://github.com/career-ops-hq/career-ops) for evidence-based fit evaluation and human-in-the-loop application preparation.
- **India-specific research:** [Naukri Job Hunter](https://github.com/psflwork/naukri-job-hunter) for India filters and user-facing workflow lessons. Its browser login/automation path is deliberately not adopted.
- **MCP integration reference:** [openings-mcp](https://github.com/amikai/openings-mcp) for a provider-oriented, public-endpoint search model; consider it as a separately deployed optional provider rather than porting its Go implementation.
- **Alerts/UI reference:** [Insideofcub/job-hunter-agent](https://github.com/Insideofcub/job-hunter-agent) for posting-age filters and Telegram alert patterns.

## Architecture

```text
MCP clients / Web UI
        |
   FastMCP tools                 FastAPI REST API
        |                              |
        +-------- Application services-+
                       |
          Provider interface / registry
            |          |           |
          JobSpy    ATS feeds   manual URL/JD
            |
      Normalize + validate
            |
      Deduplicate + score
            |
      PostgreSQL ---- Redis (cache / jobs / rate limits)
            |
      Saved jobs + application tracker
            |
      User-approved drafts / notifications
```

Provider failures are isolated: one unavailable job board must not fail the whole search. Store source URL, source name, source posting ID, fetched timestamp, posted timestamp (when known), and provenance for every listing. Scores must explain matched and missing requirements; an LLM may enrich explanations but cannot invent candidate experience.

## Quick start (planned)

Python 3.11+ is recommended.

```bash
cp .env.example .env
uv sync
uv run uvicorn jobpilot.api:app --reload
```

MCP stdio and Streamable HTTP launch commands will be documented once the server entrypoints are implemented.

## Initial MCP tool contract

- `search_jobs`: query India-focused providers with role, city, work mode, experience and posting-age filters.
- `get_job_details`: retrieve a stored listing and its provenance.
- `match_jobs`: score saved jobs against a candidate profile with an explainable breakdown.
- `save_job` / `list_saved_jobs`: manage a shortlist.
- `track_application` / `list_applications`: record status, dates and notes.
- `prepare_application`: produce a tailored CV/cover-letter/answer draft for review; never submit it.
- `get_job_alerts`: return newly discovered matches since a cursor or timestamp.
- `get_application_stats`: funnel and outcome analytics.

## Roadmap

1. **Foundation:** provider contract, JobSpy adapter, normalized job schema, deduplication, tests.
2. **Persistence:** PostgreSQL models/migrations, saved jobs, candidate profile and application tracker.
3. **MCP + API:** FastMCP tools and FastAPI endpoints share the same service layer.
4. **India relevance:** Naukri/Indeed/LinkedIn configuration, city aliases, INR normalization, experience and work-mode filters; add ATS/company-career adapters after validation.
5. **Matching:** deterministic baseline first; optional LLM explanation with evidence constraints.
6. **Alerts:** scheduled scans, Redis queue/cache, Telegram/email notifications with user opt-in.
7. **Deployment:** Docker, managed PostgreSQL/Redis, secrets, health checks, rate limits and observability.

## Reference repositories and compatibility

See [docs/REPOSITORY_RESEARCH.md](docs/REPOSITORY_RESEARCH.md) and [docs/IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md) for the license review, integration decisions, risks and phased plan.

## License

JobPilot MCP is released under the MIT License. Third-party dependencies retain their own licenses; see the dependency metadata and repository research notes.