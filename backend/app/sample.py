"""Fixed sample profile used by /api/demo, the studio gallery and the tests (no network)."""

from .models import LanguageStat, RepoHighlight, UserStats


def sample_stats() -> UserStats:
    activity = [0, 2, 5, 1, 0, 3, 8, 4, 2, 0, 0, 6, 9, 3, 1, 4, 7, 2, 0, 5, 3] * 4
    return UserStats(
        username="octodev",
        display_name="Octo Developer",
        bio="Building things on the internet.",
        location="Vitória, ES",
        company="@acme",
        total_commits=4821,
        total_prs=312,
        total_issues=148,
        total_stars=1287,
        total_forks=214,
        public_repos=63,
        followers=842,
        streak_days=17,
        account_age_years=8,
        contributions_last_year=1342,
        recent_activity=activity,
        languages=[
            LanguageStat(name="Python", color="#3572A5", percentage=41.2, bytes_count=2_400_000),
            LanguageStat(name="TypeScript", color="#3178C6", percentage=27.5, bytes_count=1_600_000),
            LanguageStat(name="Go", color="#00ADD8", percentage=13.8, bytes_count=800_000),
            LanguageStat(name="Shell", color="#89E051", percentage=9.9, bytes_count=575_000),
            LanguageStat(name="Dockerfile", color="#384D54", percentage=7.6, bytes_count=440_000),
        ],
        top_repos=[
            RepoHighlight(name="vector-forge", description="Fast SVG rendering toolkit for dashboards & READMEs",
                          stars=812, forks=96, primary_language="Python", language_color="#3572A5",
                          updated_at="2026-11-20T10:00:00Z"),
            RepoHighlight(name="edge-router", description="Tiny HTTP router for edge runtimes",
                          stars=301, forks=44, primary_language="TypeScript", language_color="#3178C6",
                          updated_at="2026-10-02T10:00:00Z"),
            RepoHighlight(name="dotfiles", description="My <terminal> & editor setup",
                          stars=97, forks=31, primary_language="Shell", language_color="#89E051",
                          updated_at="2026-09-15T10:00:00Z"),
        ],
        source="sample",
    )
