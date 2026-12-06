"""Top AI news for /api/news, read from the portfolio endpoint (already filtered and scored).

One shared copy is cached for ``news_cache_seconds``; when the endpoint fails the last good copy
is served, so a README image keeps working through an outage.
"""

from __future__ import annotations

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


async def get_news() -> NewsFeed:
    global _cached
    now = time.monotonic()
    if _cached and now - _cached[0] < settings.news_cache_seconds:
        return _cached[1]
    try:
        async with httpx.AsyncClient(timeout=settings.http_timeout, follow_redirects=True) as client:
            resp = await client.get(settings.news_api_url, headers={"Accept": "application/json"})
        resp.raise_for_status()
        feed = _parse(resp.json())
    except (httpx.HTTPError, ValueError, NewsUnavailable) as exc:
        log.warning("news fetch failed: %s", exc)
        if _cached:
            _cached = (now - settings.news_cache_seconds + 300, _cached[1])  # retry in 5 min
            return _cached[1]
        raise NewsUnavailable(str(exc)) from exc
    _cached = (now, feed)
    return feed


def reset_cache() -> None:
    global _cached
    _cached = None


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
