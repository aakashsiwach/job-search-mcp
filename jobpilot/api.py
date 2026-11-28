from __future__ import annotations

import hmac
import threading
import time
from collections import defaultdict, deque

from fastapi import FastAPI, Query, Request
from fastapi.responses import JSONResponse

from jobpilot.config import settings
from jobpilot.domain.jobs import SearchResult
from jobpilot.mcp_server import mcp
from jobpilot.services.search import search_jobs as run_search

mcp_app = mcp.http_app(path="/mcp", stateless_http=True)
app = FastAPI(title="JobPilot MCP API", version="0.1.0", lifespan=mcp_app.lifespan)

# Public MCP access is intended for read-only job discovery. Keep a conservative
# per-source-IP request limit to reduce accidental loops and provider scraping.
_RATE_LIMIT = 60
_RATE_WINDOW_SECONDS = 60.0
_request_times: dict[str, deque[float]] = defaultdict(deque)
_rate_limit_lock = threading.Lock()


def _valid_bearer_token(authorization: str | None, expected: str | None) -> bool:
    if not expected or not authorization:
        return False
    scheme, separator, supplied = authorization.partition(" ")
    return bool(
        separator
        and scheme.lower() == "bearer"
        and supplied
        and hmac.compare_digest(supplied, expected)
    )


def _within_mcp_rate_limit(client_key: str, now: float | None = None) -> bool:
    current = time.monotonic() if now is None else now
    with _rate_limit_lock:
        timestamps = _request_times[client_key]
        while timestamps and timestamps[0] <= current - _RATE_WINDOW_SECONDS:
            timestamps.popleft()
        if len(timestamps) >= _RATE_LIMIT:
            return False
        timestamps.append(current)
        return True


@app.middleware("http")
async def protect_endpoints(request: Request, call_next):
    path = request.url.path

    # The remote MCP endpoint is intentionally unauthenticated so Claude
    # connectors configured with "No authentication" can initialize.
    # Limit request volume because job discovery contacts third-party providers.
    if path == "/mcp" or path.startswith("/mcp/"):
        if request.method == "POST":
            client_key = request.client.host if request.client else "unknown"
            if not _within_mcp_rate_limit(client_key):
                return JSONResponse(
                    status_code=429,
                    content={"detail": "MCP rate limit exceeded; retry shortly"},
                    headers={"Retry-After": "60"},
                )
        return await call_next(request)

    # Keep the REST search API private; its Render-generated token remains valid.
    if path == "/jobs" or path.startswith("/jobs/"):
        if not settings.mcp_auth_token:
            return JSONResponse(
                status_code=503,
                content={"detail": "API authentication is not configured"},
            )
        if not _valid_bearer_token(
            request.headers.get("authorization"), settings.mcp_auth_token
        ):
            return JSONResponse(
                status_code=401,
                content={"detail": "Missing or invalid bearer token"},
                headers={"WWW-Authenticate": "Bearer"},
            )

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


# Mounted last at the root so POST /mcp is served directly (no 307 redirect to /mcp/,
# which Claude's connector client does not follow). FastAPI routes above take precedence.
app.mount("/", mcp_app)
