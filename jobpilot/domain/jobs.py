from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class JobPosting(BaseModel):
    """Provider-neutral job listing. Unknown source values remain None."""

    model_config = ConfigDict(extra="forbid")

    source: str
    source_id: str | None = None
    title: str
    company: str | None = None
    location: str | None = None
    country: str = "India"
    work_mode: Literal["remote", "hybrid", "onsite", "unknown"] = "unknown"
    employment_type: str | None = None
    description: str | None = None
    job_url: HttpUrl
    posted_at: datetime | None = None
    fetched_at: datetime
    salary_min: float | None = Field(default=None, ge=0)
    salary_max: float | None = Field(default=None, ge=0)
    salary_currency: str | None = None
    salary_period: str | None = None
    salary_raw: str | None = None


class ProviderFailure(BaseModel):
    provider: str
    message: str


class SearchResult(BaseModel):
    jobs: list[JobPosting]
    failures: list[ProviderFailure] = Field(default_factory=list)
