"""Languages of the extras: mini-games, snake, contact badges and the AI news card."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app.i18n import LANGS, text_units
from app.main import app
from app.news_service import NewsFeed, NewsItem, sample_news
from app.sample import sample_stats
from app.themes import THEMES, build_options
from app.themes.contacts import KINDS, render_badge
from app.themes.games import GAMES, game_name, render_game
from app.themes.news import _ago, render_news, render_news_error

client = TestClient(app)

GAME_TITLE = {"pt": "CAÇA AO TESOURO", "en": "TREASURE HUNT", "hi": "ख़ज़ाने की खोज", "zh": "寻宝之旅",
              "ja": "トレジャーハント", "de": "SCHATZSUCHE"}
SNAKE_EMPTY = {"pt": "Nada para comer", "en": "Nothing to eat yet", "hi": "अभी खाने को", "zh": "还没有可吃的",
               "ja": "まだ食べるもの", "de": "Noch nichts zu fressen"}
LEGEND = {"pt": "Menos", "en": "Less", "hi": "कम", "zh": "少", "ja": "少", "de": "Weniger"}
PHONE = {"pt": "Telefone", "en": "Phone", "hi": "फ़ोन", "zh": "电话", "ja": "電話", "de": "Telefon"}
NEWS_FOOT = {"pt": "Clique para ler", "en": "Click to read", "hi": "पढ़ने के लिए", "zh": "点击阅读",
             "ja": "クリックして読む", "de": "Zum Lesen klicken"}
NEWS_ERR = {"pt": "Feed temporariamente", "en": "Feed temporarily", "hi": "फ़ीड अस्थायी", "zh": "信息流暂时",
            "ja": "フィードは一時的", "de": "Feed vorübergehend"}


def parse(svg: str) -> ET.Element:
    root = ET.fromstring(svg)
    assert root.tag.endswith("svg")
    return root


@pytest.mark.parametrize("lang", LANGS)
def test_games_follow_language(lang):
    stats = sample_stats()
    short = stats.model_copy(update={"calendar": stats.calendar[-91:]})
    for theme_id in sorted(THEMES):
        for data in (stats, short):
            parse(render_game(data, theme_id, build_options("dark", lang=lang)))
    svg = render_game(stats, "rpg", build_options(lang=lang))
    assert GAME_TITLE[lang] in svg and LEGEND[lang] not in svg  # treasure hunt has no legend
    assert LEGEND[lang] in render_game(stats, "material", build_options("light", lang=lang))


@pytest.mark.parametrize("lang", LANGS)
def test_empty_snake_follows_language(lang):
    stats = sample_stats().model_copy(update={"calendar": [0] * 30})
    assert SNAKE_EMPTY[lang] in render_game(stats, "arcade", build_options(lang=lang))


def test_goal_and_game_names():
    stats = sample_stats()
    assert "TOR!" in render_game(stats, "football_manager", build_options(lang="de"))
    assert "ゴール！" in render_game(stats, "football_manager", build_options(lang="ja"))
    assert game_name("material") == "Breakout" and game_name("arcade") == "Snake"
    assert game_name("material", "ja") == "ブロック崩し" and game_name("fluent", "pt") == "Campo Minado"
    assert all(game_name(t, lang) for t in GAMES for lang in LANGS)


@pytest.mark.parametrize("lang", LANGS)
def test_badges_follow_language(lang):
    for kind in sorted(KINDS):
        for theme_id in ("arcade", "fluent", "material"):
            parse(render_badge(kind, "brunokobi", theme_id, "dark", lang))
            parse(render_badge(kind, "", theme_id, "light", lang))
    svg = render_badge("phone", "+55 27 99999-0000", "fluent", "light", lang)
    assert PHONE[lang] in svg
    assert "LinkedIn" in render_badge("linkedin", "", "fluent", "light", lang)  # brands are not translated


def test_badge_width_counts_wide_glyphs_and_no_letter_spacing_for_cjk():
    def width(svg: str) -> float:
        return float(parse(svg).get("width"))
    # same number of characters, but CJK glyphs are about twice as wide
    assert width(render_badge("portfolio", "", "fluent", "light", "zh")) > width(render_badge("x", "", "fluent", "light", "zh"))
    assert 'letter-spacing' in render_badge("phone", "", "arcade", "dark", "de")
    assert 'letter-spacing' not in render_badge("phone", "", "arcade", "dark", "ja")
    assert 'letter-spacing' not in render_badge("phone", "", "arcade", "dark", "hi")


@pytest.mark.parametrize("lang", LANGS)
def test_news_follows_language(lang):
    for theme_id in sorted(THEMES):
        for mode in ("dark", "light"):
            parse(render_news(sample_news(), theme_id, build_options(mode, lang=lang), 5))
            parse(render_news_error(theme_id, build_options(mode, lang=lang)))
    assert NEWS_FOOT[lang] in render_news(sample_news(), "fluent", build_options(lang=lang))
    assert NEWS_ERR[lang] in render_news_error("arcade", build_options(lang=lang))
    # headlines come from the feed and stay as they are
    assert "Laboratório lança" in render_news(sample_news(), "rpg", build_options(lang=lang))


def test_news_levels_rarity_and_ago():
    svg = render_news(sample_news(), "tcg_card", build_options(lang="en"))
    assert "LEGENDARY" in svg and "LENDÁRIA" not in svg
    assert "緊急" in render_news(sample_news(), "material", build_options(lang="ja"))
    now = datetime(2026, 12, 5, 12, tzinfo=timezone.utc)
    assert _ago(now - timedelta(hours=5), now) == "há 5 h"
    assert _ago(now - timedelta(hours=5), now, "de") == "vor 5 Std."
    assert "Top 5 in AI right now" in render_news(sample_news(), "fluent", build_options(lang="en"))


def test_news_cjk_headline_is_truncated_by_width():
    item = NewsItem(title="人工智能" * 40, link="https://e.com/a", source="来源", level="URGENTE")
    root = parse(render_news(NewsFeed(items=[item]), "fluent", build_options(lang="zh")))
    texts = ["".join(t.itertext()) for t in root.iter() if t.tag.endswith("text")]
    headline = next(t for t in texts if t.startswith("人工智能"))
    assert headline.endswith("…") and text_units(headline) < 100


def test_api_returns_translated_text():
    r = client.get("/api/demo/news?lang=ja")
    assert r.status_code == 200 and "クリックして読む" in r.text
    r = client.get("/api/badge?kind=phone&value=123&lang=de")
    assert r.status_code == 200 and "Telefon" in r.text
    r = client.get("/api/demo/game?theme=fluent&lang=zh")
    assert r.status_code == 200 and "扫雷" in r.text
