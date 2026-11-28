from __future__ import annotations

from typing import Protocol

from jobpilot.domain.jobs import JobPosting


class JobProvider(Protocol):
    name: str

    def search(
        self,
        *,
        query: str,
        location: str,
        results_wanted: int = 25,
        hours_old: int | None = None,
        remote: bool | None = None,
    ) -> list[JobPosting]: ...
