import asyncio
import threading

from fastmcp import FastMCP

from jobpilot.services.search import search_jobs as run_search

mcp = FastMCP("JobPilot MCP")


# Scraping is slow and blocking; run it in a worker thread so /health and other
# requests stay responsive, and allow one scrape at a time on the small free instance.
_scrape_lock = threading.Lock()


def _run_locked(*args) -> dict:
    with _scrape_lock:
        return run_search(*args).model_dump(mode="json")


@mcp.tool
async def search_jobs(
    query: str,
    location: str = "Gurugram",
    results_wanted: int = 25,
    hours_old: int | None = 168,
    remote: bool | None = None,
) -> dict:
    """Search public job listings in India. Results include provider failures."""
    results_wanted = max(1, min(results_wanted, 25))
    return await asyncio.to_thread(
        _run_locked, query, location, results_wanted, hours_old, remote
    )


if __name__ == "__main__":
    mcp.run()
