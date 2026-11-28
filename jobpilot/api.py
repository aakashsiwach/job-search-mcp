from fastapi import FastAPI, Query

from jobpilot.domain.jobs import SearchResult
from jobpilot.services.search import search_jobs as run_search

app = FastAPI(title="JobPilot MCP API", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "jobpilot"}


@app.get("/jobs/search", response_model=SearchResult)
def search(
    query: str = Query(min_length=2, max_length=160),
    location: str = Query(default="Gurugram", max_length=100),
    results_wanted: int = Query(default=25, ge=1, le=100),
    hours_old: int | None = Query(default=168, ge=1, le=2160),
    remote: bool | None = None,
) -> SearchResult:
    return run_search(query, location, results_wanted, hours_old, remote)
