from __future__ import annotations

from datetime import UTC, datetime
import math
from typing import Any

from jobpilot.domain.jobs import JobPosting


class JobSpyProvider:
    """Adapter around python-jobspy; all upstream-specific fields stay here."""

    name = "jobspy"

    def __init__(self, sites: list[str] | None = None) -> None:
        self.sites = sites or ["naukri", "linkedin", "indeed"]

    def search(
        self,
        *,
        query: str,
        location: str,
        results_wanted: int = 25,
        hours_old: int | None = None,
        remote: bool | None = None,
    ) -> list[JobPosting]:
        from jobspy import scrape_jobs

        frame = scrape_jobs(
            site_name=self.sites,
            search_term=query,
            location=location,
            results_wanted=results_wanted,
            hours_old=hours_old,
            is_remote=remote,
            country_indeed="India",
            description_format="markdown",
        )
        fetched_at = datetime.now(UTC)
        jobs: list[JobPosting] = []
        for row in frame.to_dict(orient="records"):
            title = _text(row.get("title"))
            url = _text(row.get("job_url"))
            if not title or not url:
                continue
            posted_at = _datetime(row.get("date_posted"))
            try:
                job = JobPosting(
                    source=_text(row.get("site")) or self.name,
                    source_id=_text(row.get("id")),
                    title=title,
                    company=_text(row.get("company")),
                    location=_text(row.get("location")),
                    description=_text(row.get("description")),
                    job_url=url,
                    posted_at=posted_at,
                    fetched_at=fetched_at,
                    salary_min=_number(row.get("min_amount")),
                    salary_max=_number(row.get("max_amount")),
                    salary_currency=_text(row.get("currency")),
                    salary_period=_text(row.get("interval")),
                    salary_raw=_text(row.get("salary_source")),
                )
            except ValueError:
                # Skip one malformed listing instead of failing the whole search.
                continue
            jobs.append(job)
        return jobs


def _text(value: Any) -> str | None:
    if value is None:
        return None
    try:
        if isinstance(value, float) and math.isnan(value):
            return None
    except (TypeError, ValueError):
        pass
    value = str(value).strip()
    return value or None


def _number(value: Any) -> float | None:
    try:
        number = float(value) if value is not None else None
    except (TypeError, ValueError):
        return None
    # JobSpy emits NaN for missing salaries; treat NaN/inf/negative as unknown.
    if number is None or number != number or number in (float("inf"), float("-inf")) or number < 0:
        return None
    return number


def _datetime(value: Any) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.replace(tzinfo=UTC) if value.tzinfo is None else value
    try:
        parsed = datetime.fromisoformat(str(value))
        return parsed.replace(tzinfo=UTC) if parsed.tzinfo is None else parsed
    except ValueError:
        return None
