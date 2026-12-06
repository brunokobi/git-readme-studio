"""Collects GitHub data and normalizes it into UserStats.

GraphQL v4 (needs GITHUB_TOKEN) is the primary source; REST v3 is the fallback
when there is no token or GraphQL fails. REST numbers are approximations:
streak and recent activity come from the public events feed (last ~90 days)
and languages are weighted by repository size.
"""

from __future__ import annotations

import asyncio
import base64
import itertools
import logging
import re
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone

import httpx
from cachetools import TTLCache

from .config import settings
from .models import LanguageStat, RepoHighlight, UserStats

log = logging.getLogger(__name__)

USERNAME_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){0,38}$")
RECENT_DAYS = 84
MAX_AVATAR_BYTES = 256 * 1024

# Subset of github/linguist colors, used only by the REST fallback.
LANGUAGE_COLORS = {
    "Python": "#3572A5", "JavaScript": "#F1E05A", "TypeScript": "#3178C6", "Java": "#B07219",
    "C": "#555555", "C++": "#F34B7D", "C#": "#178600", "Go": "#00ADD8", "Rust": "#DEA584",
    "PHP": "#4F5D95", "Ruby": "#701516", "Kotlin": "#A97BFF", "Swift": "#F05138", "Dart": "#00B4AB",
    "Shell": "#89E051", "PowerShell": "#012456", "HTML": "#E34C26", "CSS": "#563D7C", "SCSS": "#C6538C",
    "Vue": "#41B883", "Svelte": "#FF3E00", "Jupyter Notebook": "#DA5B0B", "R": "#198CE7",
    "Lua": "#000080", "Elixir": "#6E4A7E", "Scala": "#C22D40", "Haskell": "#5E5086",
    "Dockerfile": "#384D54", "PLpgSQL": "#336790", "TSQL": "#E38C00", "SQL": "#E38C00",
    "Objective-C": "#438EFF", "Perl": "#0298C3", "MDX": "#FCB32C", "Astro": "#FF5A03",
    "HCL": "#844FBA", "Nix": "#7E7EFF", "Zig": "#EC915C", "Julia": "#A270BA", "Clojure": "#DB5855",
}
DEFAULT_LANG_COLOR = "#8B949E"


class GitHubError(Exception):
    pass


class UserNotFound(GitHubError):
    pass


class RateLimited(GitHubError):
    pass


_cache: TTLCache[str, UserStats] = TTLCache(maxsize=settings.cache_maxsize, ttl=settings.cache_ttl_seconds)
_locks: dict[str, asyncio.Lock] = {}
_token_cycle = itertools.cycle(settings.tokens) if settings.tokens else None


def is_cached(username: str) -> bool:
    return username.lower() in _cache


def is_valid_username(username: str) -> bool:
    return bool(USERNAME_RE.match(username or ""))


async def get_user_stats(username: str) -> UserStats:
    if not is_valid_username(username):
        raise UserNotFound(username)
    key = username.lower()
    if (cached := _cache.get(key)) is not None:
        return cached
    lock = _locks.setdefault(key, asyncio.Lock())
    try:
        async with lock:
            if (cached := _cache.get(key)) is not None:
                return cached
            stats = await _collect(username)
            _cache[key] = stats
            return stats
    finally:
        if not lock.locked():
            _locks.pop(key, None)


async def _collect(username: str) -> UserStats:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "git-readme-studio"}
    async with httpx.AsyncClient(
        base_url=settings.github_api_url, headers=headers, timeout=settings.http_timeout, follow_redirects=True
    ) as client:
        stats: UserStats | None = None
        # Try each pooled token once (round-robin start); a rate-limited token moves on to the next.
        for _ in range(len(settings.tokens)):
            token = next(_token_cycle)  # type: ignore[arg-type]
            try:
                stats = await _fetch_graphql(client, username, token)
                break
            except UserNotFound:
                raise
            except RateLimited:
                log.warning("token rate limited, trying next one")
            except Exception as exc:  # noqa: BLE001 - any GraphQL failure falls back to REST
                log.warning("GraphQL failed for %s, falling back to REST: %s", username, exc)
                break
        if stats is None:
            stats = await _fetch_rest(client, username, settings.tokens[0] if settings.tokens else None)
        if stats.avatar_url:
            stats.avatar_b64, stats.avatar_small_b64 = await asyncio.gather(
                _fetch_avatar(client, stats.avatar_url, 128), _fetch_avatar(client, stats.avatar_url, 32)
            )
        return stats


# --------------------------------------------------------------------------- helpers


def _auth_headers(token: str | None) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"} if token else {}


def _raise_for_rate_limit(resp: httpx.Response) -> None:
    if resp.status_code in (403, 429) and (
        resp.headers.get("x-ratelimit-remaining") == "0" or "rate limit" in resp.text.lower()
    ):
        raise RateLimited("GitHub API rate limit exceeded")


def _parse_dt(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _account_age_years(created_at: str) -> int:
    created = _parse_dt(created_at)
    return max(0, int((datetime.now(timezone.utc) - created).days // 365.25))


def compute_streak(days: dict[date, int], today: date | None = None) -> int:
    """Consecutive days with contributions ending today (or yesterday, if today is still empty)."""
    today = today or datetime.now(timezone.utc).date()
    current = today if days.get(today, 0) > 0 else today - timedelta(days=1)
    streak = 0
    while days.get(current, 0) > 0:
        streak += 1
        current -= timedelta(days=1)
    return streak


def compute_longest_streak(days: dict[date, int]) -> int:
    best = run = 0
    previous: date | None = None
    for day in sorted(d for d, count in days.items() if count > 0):
        run = run + 1 if previous is not None and day - previous == timedelta(days=1) else 1
        best = max(best, run)
        previous = day
    return best


def weekday_totals(days: dict[date, int]) -> list[int]:
    totals = [0] * 7
    for day, count in days.items():
        totals[day.weekday()] += count
    return totals


def _recent_series(days: dict[date, int], today: date | None = None, length: int = RECENT_DAYS) -> list[int]:
    today = today or datetime.now(timezone.utc).date()
    return [days.get(today - timedelta(days=offset), 0) for offset in range(length - 1, -1, -1)]


def _language_stats(totals: dict[str, int], colors: dict[str, str]) -> list[LanguageStat]:
    grand_total = sum(totals.values())
    if grand_total <= 0:
        return []
    top = sorted(totals.items(), key=lambda item: item[1], reverse=True)[:5]
    return [
        LanguageStat(
            name=name,
            color=colors.get(name) or LANGUAGE_COLORS.get(name, DEFAULT_LANG_COLOR),
            percentage=round(size * 100 / grand_total, 1),
            bytes_count=size,
        )
        for name, size in top
    ]


async def _fetch_avatar(client: httpx.AsyncClient, url: str, size: int) -> str | None:
    sized = f"{url}{'&' if '?' in url else '?'}s={size}"
    try:
        resp = await client.get(sized, headers={"Accept": "image/*"})
        if resp.status_code != 200 or len(resp.content) > MAX_AVATAR_BYTES:
            return None
        mime = resp.headers.get("content-type", "image/png").split(";")[0].strip()
        if not mime.startswith("image/") or mime == "image/svg+xml":
            return None
        return f"data:{mime};base64,{base64.b64encode(resp.content).decode('ascii')}"
    except httpx.HTTPError:
        return None


# --------------------------------------------------------------------------- GraphQL

_PROFILE_QUERY = """
query($login: String!) {
  user(login: $login) {
    login name bio location company avatarUrl createdAt
    followers { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    repositories(first: 100, privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false,
                 orderBy: {field: STARGAZERS, direction: DESC}) {
      totalCount
      nodes {
        name description stargazerCount forkCount updatedAt
        primaryLanguage { name color }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


async def _graphql(client: httpx.AsyncClient, token: str, query: str, variables: dict) -> dict:
    resp = await client.post("/graphql", json={"query": query, "variables": variables}, headers=_auth_headers(token))
    _raise_for_rate_limit(resp)
    if resp.status_code != 200:
        raise GitHubError(f"GraphQL HTTP {resp.status_code}")
    payload = resp.json()
    errors = payload.get("errors") or []
    if any(err.get("type") == "NOT_FOUND" for err in errors):
        raise UserNotFound(variables.get("login", ""))
    if any(err.get("type") == "RATE_LIMITED" for err in errors):
        raise RateLimited("GitHub GraphQL rate limit exceeded")
    if errors and not payload.get("data"):
        raise GitHubError(errors[0].get("message", "GraphQL error"))
    return payload["data"]


async def _all_time_commits(client: httpx.AsyncClient, token: str, login: str, created_at: str) -> int:
    now = datetime.now(timezone.utc)
    first_year = max(_parse_dt(created_at).year, now.year - 19)
    parts = []
    for year in range(first_year, now.year + 1):
        start = f"{year}-01-01T00:00:00Z"
        end = f"{year}-12-31T23:59:59Z" if year < now.year else now.strftime("%Y-%m-%dT%H:%M:%SZ")
        parts.append(f'y{year}: contributionsCollection(from: "{start}", to: "{end}") {{ totalCommitContributions }}')
    query = "query($login: String!) { user(login: $login) { " + " ".join(parts) + " } }"
    data = await _graphql(client, token, query, {"login": login})
    return sum(block["totalCommitContributions"] for block in (data.get("user") or {}).values())


async def _fetch_graphql(client: httpx.AsyncClient, username: str, token: str) -> UserStats:
    data = await _graphql(client, token, _PROFILE_QUERY, {"login": username})
    user = data.get("user")
    if not user:
        raise UserNotFound(username)

    repos = user["repositories"]["nodes"]
    totals: dict[str, int] = defaultdict(int)
    colors: dict[str, str] = {}
    for repo in repos:
        for edge in repo["languages"]["edges"]:
            totals[edge["node"]["name"]] += edge["size"]
            if edge["node"].get("color"):
                colors[edge["node"]["name"]] = edge["node"]["color"]

    days: dict[date, int] = {}
    calendar = user["contributionsCollection"]["contributionCalendar"]
    for week in calendar["weeks"]:
        for day in week["contributionDays"]:
            days[date.fromisoformat(day["date"])] = day["contributionCount"]
    last_day = max(days) if days else None

    try:
        total_commits = await _all_time_commits(client, token, user["login"], user["createdAt"])
    except GitHubError as exc:
        log.warning("all-time commits failed for %s: %s", username, exc)
        total_commits = 0

    top_repos = [
        RepoHighlight(
            name=repo["name"],
            description=repo.get("description") or "",
            stars=repo["stargazerCount"],
            forks=repo["forkCount"],
            primary_language=(repo.get("primaryLanguage") or {}).get("name", ""),
            language_color=(repo.get("primaryLanguage") or {}).get("color") or DEFAULT_LANG_COLOR,
            updated_at=repo["updatedAt"],
        )
        for repo in sorted(repos, key=lambda r: (r["stargazerCount"], r["forkCount"], r["updatedAt"]), reverse=True)[:10]
    ]

    return UserStats(
        username=user["login"],
        display_name=user.get("name") or user["login"],
        bio=user.get("bio"),
        location=user.get("location"),
        company=user.get("company"),
        avatar_url=user.get("avatarUrl"),
        total_commits=total_commits,
        total_prs=user["pullRequests"]["totalCount"],
        total_issues=user["issues"]["totalCount"],
        total_stars=sum(r["stargazerCount"] for r in repos),
        total_forks=sum(r["forkCount"] for r in repos),
        public_repos=user["repositories"]["totalCount"],
        followers=user["followers"]["totalCount"],
        streak_days=compute_streak(days, last_day),
        longest_streak_days=compute_longest_streak(days),
        account_age_years=_account_age_years(user["createdAt"]),
        contributions_last_year=calendar["totalContributions"],
        recent_activity=_recent_series(days, last_day),
        recent_activity_end=last_day.isoformat() if last_day else None,
        weekday_totals=weekday_totals(days),
        calendar=_recent_series(days, last_day, min(371, len(days))) if days else [],
        calendar_end=last_day.isoformat() if last_day else None,
        languages=_language_stats(totals, colors),
        top_repos=top_repos,
        source="graphql",
    )


# --------------------------------------------------------------------------- REST fallback


async def _rest_get(client: httpx.AsyncClient, token: str | None, path: str, **params) -> httpx.Response:
    resp = await client.get(path, params=params or None, headers=_auth_headers(token))
    _raise_for_rate_limit(resp)
    return resp


async def _search_count(client: httpx.AsyncClient, token: str | None, path: str, query: str) -> int:
    resp = await _rest_get(client, token, path, q=query, per_page=1)
    return resp.json().get("total_count", 0) if resp.status_code == 200 else 0


async def _public_events(client: httpx.AsyncClient, token: str | None, username: str) -> list[dict]:
    events: list[dict] = []
    for page in (1, 2, 3):
        resp = await _rest_get(client, token, f"/users/{username}/events/public", per_page=100, page=page)
        if resp.status_code != 200:
            break
        batch = resp.json()
        events.extend(batch)
        if len(batch) < 100:
            break
    return events


async def _fetch_rest(client: httpx.AsyncClient, username: str, token: str | None) -> UserStats:
    resp = await _rest_get(client, token, f"/users/{username}")
    if resp.status_code == 404:
        raise UserNotFound(username)
    if resp.status_code != 200:
        raise GitHubError(f"REST HTTP {resp.status_code}")
    user = resp.json()
    if user.get("type") == "Organization":
        raise UserNotFound(username)
    login = user["login"]

    results = await asyncio.gather(
        _rest_get(client, token, f"/users/{login}/repos", per_page=100, type="owner", sort="pushed"),
        _search_count(client, token, "/search/issues", f"author:{login} type:pr"),
        _search_count(client, token, "/search/issues", f"author:{login} type:issue"),
        _search_count(client, token, "/search/commits", f"author:{login}"),
        _public_events(client, token, login),
        return_exceptions=True,
    )
    if isinstance(results[0], RateLimited):
        raise results[0]
    repos_resp, prs, issues, commits, events = (None if isinstance(r, BaseException) else r for r in results)
    repos = [r for r in (repos_resp.json() if repos_resp is not None and repos_resp.status_code == 200 else []) if not r.get("fork")]

    totals: dict[str, int] = defaultdict(int)
    for repo in repos:
        if repo.get("language"):
            totals[repo["language"]] += max(1, repo.get("size", 0)) * 1024

    days: dict[date, int] = defaultdict(int)
    for event in events or []:
        day = _parse_dt(event["created_at"]).date()
        if event.get("type") == "PushEvent":
            days[day] += max(1, int((event.get("payload") or {}).get("size") or 1))
        elif event.get("type") in ("PullRequestEvent", "IssuesEvent", "PullRequestReviewEvent", "CreateEvent"):
            days[day] += 1

    top_repos = [
        RepoHighlight(
            name=repo["name"],
            description=repo.get("description") or "",
            stars=repo.get("stargazers_count", 0),
            forks=repo.get("forks_count", 0),
            primary_language=repo.get("language") or "",
            language_color=LANGUAGE_COLORS.get(repo.get("language") or "", DEFAULT_LANG_COLOR),
            updated_at=repo.get("pushed_at") or repo.get("updated_at") or "",
        )
        for repo in sorted(repos, key=lambda r: (r.get("stargazers_count", 0), r.get("forks_count", 0)), reverse=True)[:10]
    ]
    recent = _recent_series(days)

    return UserStats(
        username=login,
        display_name=user.get("name") or login,
        bio=user.get("bio"),
        location=user.get("location"),
        company=user.get("company"),
        avatar_url=user.get("avatar_url"),
        total_commits=commits or 0,
        total_prs=prs or 0,
        total_issues=issues or 0,
        total_stars=sum(r.get("stargazers_count", 0) for r in repos),
        total_forks=sum(r.get("forks_count", 0) for r in repos),
        public_repos=user.get("public_repos", 0),
        followers=user.get("followers", 0),
        streak_days=compute_streak(days),
        longest_streak_days=compute_longest_streak(days),
        account_age_years=_account_age_years(user["created_at"]),
        contributions_last_year=sum(recent),
        recent_activity=recent,
        recent_activity_end=datetime.now(timezone.utc).date().isoformat(),
        weekday_totals=weekday_totals(days),
        calendar=_recent_series(days, None, 91),
        calendar_end=datetime.now(timezone.utc).date().isoformat(),
        languages=_language_stats(totals, {}),
        top_repos=top_repos,
        source="rest",
    )
