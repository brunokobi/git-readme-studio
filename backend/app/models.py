from typing import Literal

from pydantic import BaseModel, Field


class LanguageStat(BaseModel):
    name: str
    color: str
    percentage: float
    bytes_count: int


class RepoHighlight(BaseModel):
    name: str
    description: str = ""
    stars: int = 0
    forks: int = 0
    primary_language: str = ""
    language_color: str = "#8B949E"
    updated_at: str = ""


class UserStats(BaseModel):
    username: str
    display_name: str
    bio: str | None = None
    location: str | None = None
    company: str | None = None
    avatar_url: str | None = None
    avatar_b64: str | None = None  # data URI, embedded so camo never has to fetch it
    total_commits: int = 0
    total_prs: int = 0
    total_issues: int = 0
    total_stars: int = 0
    total_forks: int = 0
    public_repos: int = 0
    followers: int = 0
    streak_days: int = 0
    account_age_years: int = 0
    contributions_last_year: int = 0
    # Daily contribution counts, oldest -> newest, at most 84 days.
    recent_activity: list[int] = Field(default_factory=list)
    languages: list[LanguageStat] = Field(default_factory=list)  # top 5 by bytes
    top_repos: list[RepoHighlight] = Field(default_factory=list)  # top 3 by stars
    source: Literal["graphql", "rest", "sample"] = "graphql"

    @property
    def total_code_bytes(self) -> int:
        return sum(lang.bytes_count for lang in self.languages)
