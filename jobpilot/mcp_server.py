from fastmcp import FastMCP

from jobpilot.services.search import search_jobs as run_search

mcp = FastMCP("JobPilot MCP")


@mcp.tool
def search_jobs(
    query: str,
    location: str = "Gurugram",
    results_wanted: int = 25,
    hours_old: int | None = 168,
    remote: bool | None = None,
) -> dict:
    """Search public job listings in India. Results include provider failures."""
    result = run_search(query, location, results_wanted, hours_old, remote)
    return result.model_dump(mode="json")


if __name__ == "__main__":
    mcp.run()
