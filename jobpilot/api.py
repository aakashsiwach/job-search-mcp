from __future__ import annotations

import hmac

from fastapi import FastAPI, Query, Request
from fastapi.responses import JSONResponse

from jobpilot.config import settings
from jobpilot.domain.jobs import SearchResult
from jobpilot.mcp_server import mcp
from jobpilot.services.search import search_jobs as run_search

mcp_app = mcp.http_app(path="/", stateless_http=True)
app = FastAPI(title="JobPilot MCP API", version="0.1.0", lifespan=mcp_app.lifespan)


def _valid_bearer_token(authorization: str | None, expected: str | None) -> bool:
    if not expected or not authorization:
        return False
    scheme, separator, supplied = authorization.partition(" ")
    return bool(separator and scheme.lower() == "bearer" and supplied
                and hmac.compare_digest(supplied, expected))


@app.middleware("http")
async def protect_private_endpoints(request: Request, call_next):
    if request.url.path.startswith(("/mcp", "/jobs")):
        if not settings.mcp_auth_token:
            return JSONResponse(status_code=503, content={"detail": "Authentication is not configured"})
        if not _valid_bearer_token(request.headers.get("authorization"), settings.mcp_auth_token):
            return JSONResponse(status_code=401, content={"detail": "Missing or invalid bearer token"},
                                headers={"WWW-Authenticate": "Bearer"})
    return await call_next(request)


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


app.mount("/mcp", mcp_app)
