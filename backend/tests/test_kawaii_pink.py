"""kawaii_pink theme: every language x mode x layout, plus its game, badges and news skin."""

import re
import xml.etree.ElementTree as ET

import pytest
from fastapi.testclient import TestClient

from app.i18n import LANGS
from app.main import app
from app.news_service import sample_news
from app.sample import sample_stats
from app.themes import HIDEABLE, THEMES, build_options, get_theme
from app.themes.contacts import KINDS, STYLES, render_badge
from app.themes.games import GAMES, game_name, render_game
from app.themes.kawaii_pink import TEXT
from app.themes.news import SKINS, render_news, render_news_error
from app.themes.snake import PALETTES

client = TestClient(app)
NO_SPACING = ("hi", "zh", "ja")
FORBIDDEN = ("<script", "foreignobject", "@import", "javascript:", "http://", "https://")

GAME = {"pt": "CAÇA AOS LAÇOS", "en": "BOW HUNT", "de": "SCHLEIFENJAGD", "hi": "रिबन की खोज",
        "zh": "寻找蝴蝶结", "ja": "リボンさがし"}
NEWS = {"pt": "Notícias fofas de IA", "en": "Sweet AI News", "de": "Süße KI-News", "hi": "प्यारी AI ख़बरें",
        "zh": "甜甜的 AI 新闻", "ja": "ゆめかわ AIニュース"}
PHONE = {"pt": "Telefone", "en": "Phone", "hi": "फ़ोन", "zh": "电话", "ja": "電話", "de": "Telefon"}
# English chrome that must not leak into the other languages
ENGLISH_ONLY = ("Favorite repos", "Profile charms", "Sweet Dev Diary", "Busiest day", "Less", "More")


def parse(svg: str) -> ET.Element:
    root = ET.fromstring(svg)
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    lowered = svg.lower().replace("http://www.w3.org/2000/svg", "")
    for bad in FORBIDDEN:
        assert bad not in lowered, bad
    return root


def texts(svg: str) -> str:
    root = parse(svg)
    return " ".join("".join(el.itertext()) for el in root.iter() if el.tag.endswith(("text", "title", "desc")))


def test_all_keys_in_all_languages():
    keys = set(TEXT["en"])
    for lang in LANGS:
        assert set(TEXT[lang]) == keys, (lang, keys ^ set(TEXT[lang]))


def test_registered_with_light_default():
    theme = THEMES["kawaii_pink"]
    assert get_theme("kawaii_pink") is theme
    assert theme.group == "cute" and theme.default_mode == "light"
    assert theme.modes == ("light", "dark") and theme.layouts == ("compact", "full")


@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("mode", ["light", "dark"])
@pytest.mark.parametrize("layout", ["compact", "full"])
def test_render_translated(lang, mode, layout):
    svg = THEMES["kawaii_pink"].render(sample_stats(), build_options(mode, None, None, layout, lang))
    text = texts(svg)
    tx = TEXT[lang]
    assert tx["top_repos"] in text and tx["languages"] in text and tx["title"] in text
    assert "octodev" in text
    if layout == "full":
        assert tx["insights"] in text and tx["by_weekday"] in text
    if lang != "en":
        for word in ENGLISH_ONLY:
            assert word not in text, (lang, word)
    if lang in NO_SPACING:
        assert "letter-spacing" not in svg


@pytest.mark.parametrize("lang", LANGS)
def test_empty_profile_and_hidden(lang):
    theme = THEMES["kawaii_pink"]
    empty = sample_stats().model_copy(update={"languages": [], "top_repos": [], "recent_activity": [0] * 84,
                                              "weekday_totals": [0] * 7})
    for layout in ("compact", "full"):
        text = texts(theme.render(empty, build_options("light", None, None, layout, lang)))
        assert TEXT[lang]["no_repos"] in text and TEXT[lang]["no_lang"] in text
        parse(theme.render(empty, build_options("dark", ",".join(HIDEABLE), None, layout, lang)))
    full = texts(theme.render(empty, build_options("light", None, None, "full", lang)))
    assert TEXT[lang]["no_activity"] in full and TEXT[lang]["no_contrib"] in full


def test_custom_title_avatar_and_escaping():
    stats = sample_stats().model_copy(update={"display_name": '<b>"Ana" & Co</b>',
                                              "avatar_b64": "data:image/png;base64,iVBORw0KGgo="})
    svg = THEMES["kawaii_pink"].render(stats, build_options("light", None, "<x>&", "full", "pt"))
    parse(svg)
    assert "&lt;x&gt;&amp;" in svg and "<b>" not in svg
    assert 'clip-path="url(#kpAv)"' in svg  # avatar inside the heart mirror
    hidden = THEMES["kawaii_pink"].render(stats, build_options("light", "avatar", None, "full", "pt"))
    assert "kpAv" not in hidden


def test_animations_keep_final_state_with_reduced_motion():
    svg = THEMES["kawaii_pink"].render(sample_stats(), build_options("light", None, None, "full", "pt"))
    for name in ("in", "grow", "up", "pop"):
        assert re.search(rf"animation:{name} [^;}}]* both", svg), name
    assert "prefers-reduced-motion" in svg


@pytest.mark.parametrize("lang", LANGS)
def test_error_and_visitor(lang):
    theme = THEMES["kawaii_pink"]
    for mode in ("light", "dark"):
        assert TEXT[lang]["oops"] in texts(theme.render_error("404", "@<ghost> & co", build_options(mode, lang=lang)))
        visitor = texts(theme.render_visitor("VITÓRIA, ES - BR", build_options(mode, lang=lang)))
        assert "VITÓRIA, ES - BR" in visitor and TEXT[lang]["hello"] in visitor


@pytest.mark.parametrize("lang", LANGS)
def test_game_in_every_language(lang):
    stats = sample_stats()
    for mode in ("light", "dark"):
        svg = render_game(stats, "kawaii_pink", build_options(mode, lang=lang))
        assert GAME[lang] in texts(svg)
        assert 'href="#kb"' in svg and 'href="#kice"' in svg  # bows on the board, ice-cream weekdays
    short = stats.model_copy(update={"calendar": stats.calendar[-91:]})
    parse(render_game(short, "kawaii_pink", build_options(lang=lang)))
    empty = stats.model_copy(update={"calendar": [0] * 60})
    parse(render_game(empty, "kawaii_pink", build_options("light", lang=lang)))
    assert game_name("kawaii_pink", lang)


def test_game_names_and_palettes():
    assert "kawaii_pink" in GAMES
    assert game_name("kawaii_pink") == "Bow Hunt" and game_name("kawaii_pink", "pt") == "Caça aos Laços"
    assert ("kawaii_pink", "light") in PALETTES and ("kawaii_pink", "dark") in PALETTES


@pytest.mark.parametrize("lang", LANGS)
def test_badges_and_news_in_every_language(lang):
    assert ("kawaii_pink", "light") in STYLES and ("kawaii_pink", "dark") in STYLES
    assert "kawaii_pink" in SKINS
    for mode in ("light", "dark"):
        for kind in sorted(KINDS):
            parse(render_badge(kind, "brunokobi", "kawaii_pink", mode, lang))
            parse(render_badge(kind, "", "kawaii_pink", mode, lang))
        news = render_news(sample_news(), "kawaii_pink", build_options(mode, lang=lang), 7)
        assert NEWS[lang] in texts(news)
        assert 'href="#kh"' in news and 'href="#kb"' in news  # heart = urgent, bow = featured
        parse(render_news_error("kawaii_pink", build_options(mode, lang=lang)))
    badge = render_badge("phone", "+55 27 99999-0000", "kawaii_pink", "light", lang)
    assert PHONE[lang] in badge
    if lang in NO_SPACING:
        assert "letter-spacing" not in badge
        assert "letter-spacing" not in render_news(sample_news(), "kawaii_pink", build_options("light", lang=lang))


def test_api_lists_and_renders_theme():
    themes = {t["id"]: t for t in client.get("/api/themes").json()["themes"]}
    assert themes["kawaii_pink"]["default_mode"] == "light"
    assert themes["kawaii_pink"]["group"] == "cute"
    assert themes["kawaii_pink"]["game"] == "Bow Hunt"
    for params in ({"theme": "kawaii_pink"}, {"theme": "kawaii_pink", "mode": "dark", "layout": "compact", "lang": "ja"}):
        resp = client.get("/api/demo", params=params)
        assert resp.status_code == 200 and resp.headers["content-type"].startswith("image/svg+xml")
        parse(resp.text)
    assert "リボンさがし" in client.get("/api/demo/game", params={"theme": "kawaii_pink", "lang": "ja"}).text
    assert "Süße KI-News" in client.get("/api/demo/news", params={"theme": "kawaii_pink", "lang": "de"}).text
