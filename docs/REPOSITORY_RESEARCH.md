# Repository research and integration decisions

Reviewed on 2026-11-28 from the repositories' current README, dependency metadata and LICENSE files. Upstream repositories can change; re-check licenses and provider behavior before every dependency upgrade or release.

## Selected projects

| Project | License verified | Architecture / useful parts | JobPilot decision |
|---|---|---|---|
| [speedyapply/JobSpy](https://github.com/speedyapply/JobSpy) | MIT | Python library (`python-jobspy`), concurrent board adapters, DataFrame output, Naukri and LinkedIn/Indeed provider support, optional `mcp-jobspy` server | **Integrate as primary discovery adapter**; pin a compatible version, map its output into our own schema, isolate provider failures. Do not expose its DataFrame as our public domain model. |
| [career-ops-hq/career-ops](https://github.com/career-ops-hq/career-ops) | MIT | Local-first evaluation workflow: verify listing, evaluate fit, tailor CV, draft answers; user submits | **Borrow workflow concepts**, not the entire application. Build explainable fit reports and human review gates in JobPilot. |
| [Insideofcub/job-hunter-agent](https://github.com/Insideofcub/job-hunter-agent) | MIT | Monolithic Streamlit/CLI Python app; JobSpy dependency, Gemini scoring fallback, SQLite/temp persistence, Telegram and scheduled GitHub Actions | **Borrow features only** (strict posting-age filters, Telegram opt-in, fallback scoring). Avoid importing its monolithic UI/runtime. |
| [amikai/openings-mcp](https://github.com/amikai/openings-mcp) | MIT | Go MCP server, public job-board endpoints and broad ATS/company career-site adapters; HTTP MCP | **Architecture reference / optional later provider**. Do not port Go code now; evaluate public ATS feeds as separate Python adapters. |
| [psflwork/naukri-job-hunter](https://github.com/psflwork/naukri-job-hunter) | MIT | Local Python app, Playwright/visible Chrome Naukri session, SQLite/config files, weighted resume scoring and MCP tools | **India UX and filtering reference only**. Do not adopt login/session automation, page interaction or auto-apply. |

All five inspected repositories declare MIT in their LICENSE files. MIT generally permits reuse, modification and redistribution subject to retaining copyright and license notices. If JobPilot copies any code (rather than merely using a package/API or learning from design), preserve the relevant upstream copyright and license notice in the distribution and record provenance. Re-check transitive dependency licenses separately.

## Integration compatibility

### JobSpy

- Strong fit: same Python runtime, Python 3.10+ upstream requirement, direct Naukri support and supported India search for Indeed/LinkedIn.
- `python-jobspy` exposes `scrape_jobs(...)`; upstream also ships `mcp-jobspy` with `search_jobs` and `get_job_details` tools. JobPilot should use the Python library directly behind its own adapter to avoid chaining MCP servers internally.
- Normalize DataFrame rows into a stable `JobPosting` model. Treat missing fields as unknown, not false. Preserve upstream source URL and fetch timestamp.
- Upstream README documents provider throttling/429s, country-specific behavior and Google Jobs unavailability in its current notes. Add conservative per-provider concurrency, backoff, timeouts and clear partial-result diagnostics. Do not add proxy rotation or anti-blocking evasion.
- Pin the dependency and run adapter contract tests before upgrades because scraping selectors and unofficial endpoints can break.

### Other projects

- Career Ops' workflow is compatible with our domain layer, but its full app is not a reusable service API. Reimplement the workflow concepts with JobPilot's own data model and explicit evidence.
- Job Hunter Agent overlaps heavily with JobSpy and is a monolith. Avoid adding a second scraper path or importing its whole application; use it as a checklist for filters, reporting and notification UX.
- openings-mcp is Go-based and has a different provider ecosystem. Keep it as a future optional service boundary if ATS coverage becomes important; do not make the Python backend depend on a running third-party MCP server for core features.
- Naukri Job Hunter has browser login, visible Chrome and application automation. Its own README warns about Naukri terms and account flagging. JobPilot will not copy these flows. Use public, permitted discovery only and send the user to the source site to apply manually.

## India-first provider strategy

1. **Initial:** JobSpy Naukri + LinkedIn + Indeed where the configured country/provider supports India. Run providers independently and return partial results with provider status.
2. **Next:** public company career/ATS feeds for India employers (Greenhouse, Lever, Ashby, Workday etc.) only after validating each endpoint's terms and data shape.
3. **Later:** user-submitted job URLs/JDs and manual import as a reliable fallback when a source is unavailable.

Prioritize NCR (Gurugram, Noida, Delhi), Bengaluru, Hyderabad, Pune, Mumbai and Chennai, plus remote/hybrid. Normalize Indian salary values to INR while retaining the original text and period (annual/monthly); never infer LPA when the source is ambiguous.

## Legal, security and reliability guardrails

- MIT code licensing does not grant permission to scrape a job board or use its content contrary to its terms.
- Use public endpoints at low, human-scale frequency. Respect robots/terms, rate limits and provider errors. No login automation, CAPTCHA bypass, stealth browser, proxy rotation to evade blocks, or bulk harvesting.
- Store minimal personal data; candidate resumes and contact details are private. Keep secrets out of Git and logs; use environment secrets in deployment.
- Applying is outside the automated workflow: JobPilot can prepare drafts and deep links, but a human reviews and submits on the employer/job-board site.
- Keep provenance and timestamps, support deletion/export of candidate data, and avoid retaining full job descriptions longer than necessary unless the user explicitly saves them.

## Primary source files checked

- JobSpy: `README.md`, `pyproject.toml`, `mcp/README.md`, `LICENSE`.
- Career Ops: `README.md`, `LICENSE`.
- Job Hunter Agent: `README.md`, `job_hunter_agent.py`, `requirements.txt`, `LICENSE`.
- openings-mcp: `README.md`, `LICENSE`.
- Naukri Job Hunter: `README.md`, `docs/advanced.md`, `LICENSE`.