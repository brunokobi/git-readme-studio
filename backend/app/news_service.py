"""Top AI news for /api/news, read from the portfolio endpoint (already filtered and scored).

One shared copy is cached for ``news_cache_seconds``. Once it is old the request still gets it at
once while a single background fetch renews it (stale-while-revalidate), so no image ever waits on
the endpoint except the very first one; the app also fetches at startup so even that one rarely
does. When the endpoint fails the last good copy keeps being served, retried every 5 minutes.
"""

from __future__ import annotations

import asyncio
import logging
import time
from datetime import datetime, timezone

import httpx
from pydantic import BaseModel, Field, ValidationError, field_validator

from .config import settings

log = logging.getLogger(__name__)


class NewsItem(BaseModel):
    title: str = Field(max_length=300)
    link: str = Field(max_length=2000)
    source: str = Field(max_length=80)
    date: datetime | None = None
    score: float = 0
    level: str | None = Field(default=None, max_length=20)
    category: str | None = None

    @field_validator("link")
    @classmethod
    def _http_only(cls, value: str) -> str:
        if not value.startswith(("https://", "http://")):
            raise ValueError("link must be http(s)")
        return value

    @field_validator("category", mode="before")
    @classmethod
    def _category_title(cls, value: object) -> object:
        return value.get("title") if isinstance(value, dict) else value


class NewsFeed(BaseModel):
    generated_at: datetime | None = Field(default=None, alias="generatedAt")
    items: list[NewsItem] = Field(default_factory=list)


class NewsUnavailable(Exception):
    pass


_cached: tuple[float, NewsFeed] | None = None  # (fetched at, feed)


def _parse(payload: object) -> NewsFeed:
    """Validate the payload item by item: one broken entry should not drop the whole list."""
    if not isinstance(payload, dict) or not isinstance(payload.get("items"), list):
        raise NewsUnavailable("unexpected payload")
    items: list[NewsItem] = []
    for raw in payload["items"][:20]:
        try:
            items.append(NewsItem.model_validate(raw))
        except ValidationError:
            continue
    try:
        generated = NewsFeed.model_validate({"generatedAt": payload.get("generatedAt")}).generated_at
    except ValidationError:
        generated = None
    if not items:
        raise NewsUnavailable("no valid items")
    return NewsFeed(generatedAt=generated, items=items)


_lock = asyncio.Lock()  # one fetch at a time: a burst of requests on a cold cache waits for one call
_refresh: asyncio.Task | None = None


async def _fetch() -> NewsFeed:
    """Fetch and store a fresh copy. On failure keep the old copy (retried in 5 min) and raise."""
    global _cached
    try:
        async with httpx.AsyncClient(timeout=settings.news_timeout, follow_redirects=True) as client:
            resp = await client.get(settings.news_api_url, headers={"Accept": "application/json"})
        resp.raise_for_status()
        feed = _parse(resp.json())
    except (httpx.HTTPError, ValueError, NewsUnavailable) as exc:
        log.warning("news fetch failed: %s", exc)
        if _cached:
            _cached = (time.monotonic() - settings.news_cache_seconds + 300, _cached[1])
        raise NewsUnavailable(str(exc)) from exc
    _cached = (time.monotonic(), feed)
    return feed


async def _renew() -> None:
    async with _lock:
        try:
            await _fetch()
        except NewsUnavailable:
            pass  # the old copy stays


def refresh_in_background() -> asyncio.Task | None:
    """Start one background renewal unless one is already running."""
    global _refresh
    if _refresh is None or _refresh.done():
        _refresh = asyncio.get_running_loop().create_task(_renew())
    return _refresh


async def get_news() -> NewsFeed:
    if _cached:
        if time.monotonic() - _cached[0] >= settings.news_cache_seconds:
            refresh_in_background()
        return _cached[1]
    async with _lock:
        if _cached:  # another request filled it while this one waited
            return _cached[1]
        return await _fetch()


def reset_cache() -> None:
    global _cached, _refresh
    _cached = None
    _refresh = None


def sample_news() -> NewsFeed:
    """Fixed headlines for /api/demo/news and the tests (no network)."""
    now = datetime.now(timezone.utc).replace(microsecond=0)
    rows = [
        ("Laboratório lança modelo aberto que roda em notebook com 16 GB", "Tecnoblog", 3, 82, "URGENTE", "Indústria & Tech"),
        ("Novo benchmark mede raciocínio de agentes em tarefas longas", "MIT Tech Review", 5, 71, "URGENTE", "Pesquisa"),
        ("Universidade brasileira treina LLM com textos em português", "Jornal da USP", 8, 58, "DESTAQUE", "Brasil"),
        ("Regulação de IA: o que muda para empresas a partir de 2027", "Olhar Digital", 11, 52, "DESTAQUE", "Brasil"),
        ("Visão computacional ajuda a prever enchentes em tempo real", "Canaltech", 14, 47, "DESTAQUE", "Indústria & Tech"),
        ("Guia prático: avaliando respostas de modelos com testes automáticos", "Hugging Face", 20, 40, "RELEVANTE", "Ferramentas"),
        ("Chips dedicados reduzem pela metade o custo de inferência", "The Verge", 26, 36, "RELEVANTE", "Indústria & Tech"),
        ("Pesquisadores mostram nova técnica contra alucinações", "arXiv", 30, 33, "RELEVANTE", "Pesquisa"),
        ("Startups de IA na América Latina captam recorde no ano", "Startupi", 40, 30, "RELEVANTE", "Brasil"),
        ("Como funcionam os embeddings, explicado com exemplos", "SWEN.AI", 52, 26, None, "Ferramentas"),
    ]
    items = [
        NewsItem(title=t, link=f"https://example.com/news/{i}", source=s,
                 date=datetime.fromtimestamp(now.timestamp() - h * 3600, timezone.utc), score=sc, level=lv, category=c)
        for i, (t, s, h, sc, lv, c) in enumerate(rows)
    ]
    return NewsFeed(generatedAt=now, items=items)
