from __future__ import annotations

import logging
import re
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles

from . import github_service
from .config import settings
from .i18n import LANG_PATTERN, common
from .geo_service import client_ip, visitor_label
from .github_service import GitHubError, RateLimited, UserNotFound
from .sample import sample_stats
from .models import UserStats
from .themes import ALIASES, HIDEABLE, THEMES, build_options, finish, get_theme
from .themes.compose import compose
from .themes.effects import sign
from .themes.shells import shell_for
from .themes.contacts import KINDS, render_badge, render_made_with
from .themes.games import game_name, render_game
from .themes.news import render_news, render_news_error
from .themes.panels import catalog as stack_catalog, parse_stack, render_achievements, render_stack
from .news_service import NewsUnavailable, get_news, refresh_in_background, sample_news

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

@asynccontextmanager
async def lifespan(_app: FastAPI):
    refresh_in_background()  # warm the news cache so the first README image does not wait on it
    yield


app = FastAPI(title="Git README Studio BK", version="0.1.0", docs_url="/api/docs", openapi_url="/api/openapi.json",
              lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
    allow_methods=["GET"],
    allow_headers=["*"],
)

SVG_CSP = "default-src 'none'; style-src 'unsafe-inline'; img-src data:"


class SlidingWindowLimiter:
    """In-memory per-key limiter (requests per 60 s). Good enough for a single instance."""

    def __init__(self, per_minute: int) -> None:
        self.per_minute = per_minute
        self.hits: dict[str, deque[float]] = defaultdict(deque)

    def allow(self, key: str) -> bool:
        if self.per_minute <= 0:
            return True
        now = time.monotonic()
        window = self.hits[key]
        while window and now - window[0] > 60:
            window.popleft()
        if len(window) >= self.per_minute:
            return False
        window.append(now)
        if len(self.hits) > 10_000:  # drop idle keys so memory stays bounded
            for stale in [k for k, v in self.hits.items() if not v or now - v[-1] > 60]:
                del self.hits[stale]
        return True


lookup_limiter = SlidingWindowLimiter(settings.lookup_limit_per_minute)
visitor_limiter = SlidingWindowLimiter(settings.visitor_limit_per_minute)


def _is_camo(request: Request) -> bool:
    return request.headers.get("user-agent", "").lower().startswith("github-camo")


def _svg(content: str, *, max_age: int | None) -> Response:
    cache = f"public, max-age={max_age}, s-maxage={max_age}" if max_age else "no-store, max-age=0"
    return Response(
        content=content,
        media_type="image/svg+xml; charset=utf-8",
        headers={"Cache-Control": cache, "Content-Security-Policy": SVG_CSP, "X-Content-Type-Options": "nosniff"},
    )


@app.get("/api/health")
async def health() -> dict:
    return {"status": "ok", "themes": len(THEMES), "tokens": len(settings.tokens)}


@app.get("/api/themes")
async def themes() -> dict:
    return {"themes": [{**t.info(), "game": game_name(t.id)} for t in THEMES.values()], "aliases": ALIASES, "hideable": sorted(HIDEABLE)}


async def _lookup(request: Request, user: str, chosen, opts) -> UserStats | Response:
    """Fetch a profile, or the themed error image to return instead."""
    username = user.strip().lstrip("@")
    words = common(opts.lang)

    def error(key: str, max_age: int | None) -> Response:
        title, detail = words[key]
        return _svg(finish(chosen.render_error(title, detail.format(user=username), opts), chosen.id, opts.mode), max_age=max_age)

    if not github_service.is_valid_username(username):
        return error("err_invalid", settings.error_max_age)
    if (
        not github_service.is_cached(username)
        and not _is_camo(request)
        and not lookup_limiter.allow(client_ip(request) or "unknown")
    ):
        return error("err_slow", None)
    try:
        return await github_service.get_user_stats(username)
    except UserNotFound:
        return error("err_404", settings.error_max_age)
    except RateLimited:
        return error("err_rate", settings.error_max_age)
    except (GitHubError, Exception):  # noqa: BLE001 - never break a README image
        logging.getLogger(__name__).exception("lookup failed for %s", username)
        return error("err_down", settings.error_max_age)


@app.api_route("/api/card", methods=["GET", "HEAD"])
async def card(
    request: Request,
    user: str = Query(..., max_length=39, description="GitHub username"),
    theme: str | None = Query(None),
    mode: str | None = Query(None, pattern="^(dark|light)$"),
    lang: str | None = Query(None, pattern=LANG_PATTERN),
    hide: str | None = Query(None, max_length=200),
    custom_title: str | None = Query(None, max_length=40),
    layout: str | None = Query(None, pattern="^(compact|full)$"),
) -> Response:
    chosen = get_theme(theme, settings.default_theme)
    opts = build_options(mode, hide, custom_title, layout, lang)
    stats = await _lookup(request, user, chosen, opts)
    if isinstance(stats, Response):
        return stats
    return _svg(finish(chosen.render(stats, opts), chosen.id, opts.mode, signed="card"), max_age=settings.card_max_age)


@app.api_route("/api/game", methods=["GET", "HEAD"])
@app.api_route("/api/snake", methods=["GET", "HEAD"])
async def snake(
    request: Request,
    user: str = Query(..., max_length=39, description="GitHub username"),
    theme: str | None = Query(None),
    mode: str | None = Query(None, pattern="^(dark|light)$"),
    lang: str | None = Query(None, pattern=LANG_PATTERN),
    custom_title: str | None = Query(None, max_length=40),
) -> Response:
    """Contribution mini-game in the style of the chosen theme (snake, night drive, breakout...)."""
    chosen = get_theme(theme, settings.default_theme)
    opts = build_options(mode, None, custom_title, None, lang)
    stats = await _lookup(request, user, chosen, opts)
    if isinstance(stats, Response):
        return stats
    return _svg(finish(render_game(stats, chosen.id, opts), chosen.id, opts.mode, signed="game"), max_age=settings.card_max_age)


@app.api_route("/api/demo/game", methods=["GET", "HEAD"])
@app.api_route("/api/demo/snake", methods=["GET", "HEAD"])
async def demo_snake(
    theme: str | None = Query(None),
    mode: str | None = Query(None, pattern="^(dark|light)$"),
    lang: str | None = Query(None, pattern=LANG_PATTERN),
    custom_title: str | None = Query(None, max_length=40),
) -> Response:
    chosen = get_theme(theme, settings.default_theme)
    opts = build_options(mode, None, custom_title, None, lang)
    return _svg(finish(render_game(sample_stats(), chosen.id, opts), chosen.id, opts.mode, signed="game"), max_age=3600)


@app.api_route("/api/demo", methods=["GET", "HEAD"])
async def demo(
    theme: str | None = Query(None),
    mode: str | None = Query(None, pattern="^(dark|light)$"),
    lang: str | None = Query(None, pattern=LANG_PATTERN),
    hide: str | None = Query(None, max_length=200),
    custom_title: str | None = Query(None, max_length=40),
    layout: str | None = Query(None, pattern="^(compact|full)$"),
) -> Response:
    """Card with a fixed sample profile: used by the studio gallery, never calls GitHub."""
    chosen = get_theme(theme, settings.default_theme)
    opts = build_options(mode, hide, custom_title, layout, lang)
    return _svg(finish(chosen.render(sample_stats(), opts), chosen.id, opts.mode, signed="card"), max_age=3600)


@app.api_route("/api/badge", methods=["GET", "HEAD"])
async def badge(
    kind: str = Query(..., pattern="^(" + "|".join(KINDS) + ")$"),
    value: str | None = Query(None, max_length=60, description="Text shown on the badge (handle, e-mail, number...)"),
    theme: str | None = Query(None),
    mode: str | None = Query(None, pattern="^(dark|light)$"),
    lang: str | None = Query(None, pattern=LANG_PATTERN),
) -> Response:
    """Contact badge (LinkedIn, WhatsApp, e-mail...) in the style of the theme; the link goes around it in the README."""
    chosen = get_theme(theme, settings.default_theme)
    opts = build_options(mode, lang=lang)
    shown = " ".join((value or "").split())
    return _svg(finish(render_badge(kind, shown, chosen.id, opts.mode, opts.lang), chosen.id, opts.mode), max_age=86400)


@app.api_route("/api/made-with", methods=["GET", "HEAD"])
async def made_with(
    theme: str | None = Query(None),
    mode: str | None = Query(None, pattern="^(dark|light)$"),
    lang: str | None = Query(None, pattern=LANG_PATTERN),
) -> Response:
    """"made with Git README Studio BK" badge in the style of the theme; the README links it to the studio."""
    chosen = get_theme(theme, settings.default_theme)
    opts = build_options(mode, lang=lang)
    # the plaque is an object of the theme (gold plate, metal tag, neon sign...): it keeps its own colours in
    # light mode instead of being lightened like the cards, so it always reads
    return _svg(render_made_with(chosen.id, opts.mode, opts.lang), max_age=86400)


def _game_height(stats: UserStats, theme_id: str, opts) -> int | None:
    """Height of the theme's mini-game, so the achievements card beside it (both at half width) lines up."""
    match = re.search(r'height="(\d+)"', render_game(stats, theme_id, opts))
    return int(match.group(1)) if match else None


@app.get("/api/stack/catalog")
async def stack_catalog_route() -> dict:
    """Technologies the stack card knows, grouped by category (the studio builds its picker from this)."""
    return stack_catalog()


@app.api_route("/api/stack", methods=["GET", "HEAD"])
async def stack(
    items: str | None = Query(None, max_length=600, description="Comma-separated technology ids, e.g. python,react,docker"),
    theme: str | None = Query(None),
    mode: str | None = Query(None, pattern="^(dark|light)$"),
    lang: str | None = Query(None, pattern=LANG_PATTERN),
    custom_title: str | None = Query(None, max_length=40),
) -> Response:
    """Stack card: the technologies the person picked, as tiles in the style of the theme. Needs no GitHub call."""
    chosen = get_theme(theme, settings.default_theme)
    opts = build_options(mode, None, custom_title, None, lang)
    return _svg(finish(render_stack(parse_stack(items), chosen.id, opts), chosen.id, opts.mode, signed="panel"), max_age=86400)


@app.api_route("/api/achievements", methods=["GET", "HEAD"])
async def achievements(
    request: Request,
    user: str = Query(..., max_length=39, description="GitHub username"),
    theme: str | None = Query(None),
    mode: str | None = Query(None, pattern="^(dark|light)$"),
    lang: str | None = Query(None, pattern=LANG_PATTERN),
    custom_title: str | None = Query(None, max_length=40),
) -> Response:
    """Achievements card: eight medals (bronze, silver, gold) worked out from the public GitHub numbers."""
    chosen = get_theme(theme, settings.default_theme)
    opts = build_options(mode, None, custom_title, None, lang)
    stats = await _lookup(request, user, chosen, opts)
    if isinstance(stats, Response):
        return stats
    svg = render_achievements(stats, chosen.id, opts, height=_game_height(stats, chosen.id, opts))
    return _svg(finish(svg, chosen.id, opts.mode, signed="panel"), max_age=settings.card_max_age)


@app.api_route("/api/demo/achievements", methods=["GET", "HEAD"])
async def demo_achievements(
    theme: str | None = Query(None),
    mode: str | None = Query(None, pattern="^(dark|light)$"),
    lang: str | None = Query(None, pattern=LANG_PATTERN),
    custom_title: str | None = Query(None, max_length=40),
) -> Response:
    """Achievements card with the fixed sample profile (studio preview), never calls GitHub."""
    chosen = get_theme(theme, settings.default_theme)
    opts = build_options(mode, None, custom_title, None, lang)
    stats = sample_stats()
    svg = render_achievements(stats, chosen.id, opts, height=_game_height(stats, chosen.id, opts))
    return _svg(finish(svg, chosen.id, opts.mode, signed="panel"), max_age=3600)


@app.api_route("/api/news", methods=["GET", "HEAD"])
async def news(
    theme: str | None = Query(None),
    mode: str | None = Query(None, pattern="^(dark|light)$"),
    lang: str | None = Query(None, pattern=LANG_PATTERN),
    limit: int = Query(5, ge=1, le=10),
    custom_title: str | None = Query(None, max_length=40),
) -> Response:
    """Top AI headlines from brunokobi.tech/news in the style of the theme (no GitHub user needed)."""
    chosen = get_theme(theme, settings.default_theme)
    opts = build_options(mode, None, custom_title, None, lang)
    try:
        feed = await get_news()
    except NewsUnavailable:
        return _svg(finish(render_news_error(chosen.id, opts), chosen.id, opts.mode), max_age=settings.error_max_age)
    return _svg(finish(render_news(feed, chosen.id, opts, limit), chosen.id, opts.mode, signed="news"), max_age=settings.news_cache_seconds)


@app.api_route("/api/demo/news", methods=["GET", "HEAD"])
async def demo_news(
    theme: str | None = Query(None),
    mode: str | None = Query(None, pattern="^(dark|light)$"),
    lang: str | None = Query(None, pattern=LANG_PATTERN),
    limit: int = Query(5, ge=1, le=10),
    custom_title: str | None = Query(None, max_length=40),
) -> Response:
    chosen = get_theme(theme, settings.default_theme)
    opts = build_options(mode, None, custom_title, None, lang)
    return _svg(finish(render_news(sample_news(), chosen.id, opts, limit), chosen.id, opts.mode, signed="news"), max_age=3600)


async def _profile_svg(stats: UserStats, chosen, opts, *, game: bool, ach: bool, stack: str | None, news: int, live_news: bool) -> str:
    """Every card the person picked, composed into one image (card, mini-game + achievements side by side, stack,
    news), as one card."""
    tid = chosen.id
    rows: list[list[tuple[str, str]]] = [[(chosen.render(stats, opts), "card")]]
    half: list[tuple[str, str]] = []
    if game:
        half.append((render_game(stats, tid, opts), "game"))
    if ach:
        height = _game_height(stats, tid, opts) if game else None
        half.append((render_achievements(stats, tid, opts, height=height), "panel"))
    if half:
        rows.append(half)
    items = parse_stack(stack)
    if items:
        rows.append([(render_stack(items, tid, opts), "panel")])
    if news:
        try:
            feed = await get_news() if live_news else sample_news()
        except NewsUnavailable:
            feed = None  # leave the news out rather than break the whole image
        if feed:
            rows.append([(render_news(feed, tid, opts, news), "news")])
    # One card, whatever was picked: a single frame in the theme's style goes around everything, each card loses
    # its own border (cropped) and sits inside as a section, and the whole image is signed once, on the frame.
    title, desc = f"GitHub profile of {stats.username}", f"{stats.display_name} (@{stats.username}) on GitHub"
    shell, insets = shell_for(tid, opts.mode, stats, native_light="light" in chosen.modes)
    cropped = [[(finish(svg, tid, opts.mode), insets[kind]) for svg, kind in row] for row in rows]
    return sign(compose(cropped, title, desc, shell=shell), shell.sign_color, ("center", shell.pad / 2 - 2.5))


@app.api_route("/api/profile", methods=["GET", "HEAD"])
async def profile(
    request: Request,
    user: str = Query(..., max_length=39, description="GitHub username"),
    theme: str | None = Query(None),
    mode: str | None = Query(None, pattern="^(dark|light)$"),
    lang: str | None = Query(None, pattern=LANG_PATTERN),
    hide: str | None = Query(None, max_length=200),
    custom_title: str | None = Query(None, max_length=40),
    layout: str | None = Query(None, pattern="^(compact|full)$"),
    game: bool = Query(True, description="Mini-game beside the achievements"),
    ach: bool = Query(True, description="Achievements card"),
    stack: str | None = Query(None, max_length=600, description="Comma-separated technology ids"),
    news: int = Query(0, ge=0, le=10, description="AI headlines to show (0 = none)"),
) -> Response:
    """The whole profile README as one image: the cards picked in the studio, composed into a single SVG."""
    chosen = get_theme(theme, settings.default_theme)
    opts = build_options(mode, hide, custom_title, layout, lang)
    stats = await _lookup(request, user, chosen, opts)
    if isinstance(stats, Response):
        return stats
    svg = await _profile_svg(stats, chosen, opts, game=game, ach=ach, stack=stack, news=news, live_news=True)
    max_age = min(settings.card_max_age, settings.news_cache_seconds) if news else settings.card_max_age
    return _svg(svg, max_age=max_age)


@app.api_route("/api/demo/profile", methods=["GET", "HEAD"])
async def demo_profile(
    theme: str | None = Query(None),
    mode: str | None = Query(None, pattern="^(dark|light)$"),
    lang: str | None = Query(None, pattern=LANG_PATTERN),
    hide: str | None = Query(None, max_length=200),
    custom_title: str | None = Query(None, max_length=40),
    layout: str | None = Query(None, pattern="^(compact|full)$"),
    game: bool = Query(True),
    ach: bool = Query(True),
    stack: str | None = Query(None, max_length=600),
    news: int = Query(0, ge=0, le=10),
) -> Response:
    """The single-image profile with the fixed sample profile and sample news (studio preview), never calls GitHub."""
    chosen = get_theme(theme, settings.default_theme)
    opts = build_options(mode, hide, custom_title, layout, lang)
    svg = await _profile_svg(sample_stats(), chosen, opts, game=game, ach=ach, stack=stack, news=news, live_news=False)
    return _svg(svg, max_age=3600)


@app.api_route("/api/visitor.svg", methods=["GET", "HEAD"])
async def visitor(
    request: Request,
    theme: str | None = Query(None),
    mode: str | None = Query(None, pattern="^(dark|light)$"),
    lang: str | None = Query(None, pattern=LANG_PATTERN),
) -> Response:
    """Approximate location of whoever loads this image. Works on web pages, not inside a GitHub
    README: GitHub's camo proxy fetches images from its own servers, so the IP would be GitHub's."""
    chosen = get_theme(theme, settings.default_theme)
    opts = build_options(mode, lang=lang)
    if _is_camo(request):
        label = common(opts.lang)["visitor_camo"]
    elif not visitor_limiter.allow(client_ip(request) or "unknown"):
        label = "@unknown"
    else:
        label = await visitor_label(request)
    if label.startswith("@"):
        label = common(opts.lang)["visitor_" + label[1:]]
    return _svg(finish(chosen.render_visitor(label, opts), chosen.id, opts.mode), max_age=None)


# The studio (React build) is served by the same container, so deploying needs one service only.
# Mounted last so every /api route above wins.
_dist = Path(settings.frontend_dist)
if (_dist / "index.html").is_file():
    app.mount("/", StaticFiles(directory=_dist, html=True), name="studio")
