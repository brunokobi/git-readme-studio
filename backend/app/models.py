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
    avatar_small_b64: str | None = None  # 32px version, scaled up for pixel-art portraits
    total_commits: int = 0
    total_prs: int = 0
    total_issues: int = 0
    total_stars: int = 0
    total_forks: int = 0
    public_repos: int = 0
    followers: int = 0
    streak_days: int = 0
    longest_streak_days: int = 0  # within the last 12 months (GraphQL) or ~90 days (REST)
    account_age_years: int = 0
    contributions_last_year: int = 0
    # Daily contribution counts, oldest -> newest, at most 84 days, ending on recent_activity_end.
    recent_activity: list[int] = Field(default_factory=list)
    recent_activity_end: str | None = None  # ISO date of the last entry
    weekday_totals: list[int] = Field(default_factory=lambda: [0] * 7)  # Monday..Sunday
    # Full contribution calendar, oldest -> newest (up to 371 days with GraphQL, ~91 with REST).
    calendar: list[int] = Field(default_factory=list)
    calendar_end: str | None = None  # ISO date of the last entry
    languages: list[LanguageStat] = Field(default_factory=list)  # top 5 by bytes
    top_repos: list[RepoHighlight] = Field(default_factory=list)  # top 10 by stars (most themes show 3)
    source: Literal["graphql", "rest", "sample"] = "graphql"

    @property
    def total_code_bytes(self) -> int:
        return sum(lang.bytes_count for lang in self.languages)
