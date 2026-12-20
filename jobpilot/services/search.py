from __future__ import annotations

from jobpilot.domain.jobs import ProviderFailure, SearchResult
from jobpilot.providers.jobspy import JobSpyProvider


def search_jobs(
    query: str,
    location: str = "Gurugram",
    results_wanted: int = 25,
    hours_old: int | None = 168,
    remote: bool | None = None,
) -> SearchResult:
    """Run the configured discovery adapter and return normalized results."""
    provider = JobSpyProvider()
    try:
        jobs = provider.search(
            query=query,
            location=location,
            results_wanted=results_wanted,
            hours_old=hours_old,
            remote=remote,
        )
        return SearchResult(jobs=jobs)
    except Exception as exc:  # provider errors are returned, not hidden  # noqa: BLE001
        return SearchResult(jobs=[], failures=[ProviderFailure(provider=provider.name, message=str(exc))])
