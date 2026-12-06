import xml.etree.ElementTree as ET

import pytest

from app.i18n import LANGS, common
from app.sample import sample_stats
from app.themes import THEMES, build_options
from app.themes.football_manager import TEXT, market_value, market_value_text

THEME = THEMES["football_manager"]

# A string only that language draws on the card (season badge / heading).
MARKERS = {
    "pt": "TEMPORADA", "en": "SEASON STATS", "de": "SAISONSTATISTIK",
    "hi": "सीज़न", "zh": "赛季", "ja": "シーズン",
}
VISITOR = {"pt": "Torcedor de", "en": "Supporter from", "de": "Fan aus",
           "hi": "से समर्थक", "zh": "的球迷", "ja": "のサポーター"}


def test_text_tables_complete():
    keys = set(TEXT["en"])
    for lang in LANGS:
        assert set(TEXT[lang]) == keys, lang
        for nested in ("attrs", "pos", "tiers", "results", "stats"):
            assert set(TEXT[lang][nested]) == set(TEXT["en"][nested]), (lang, nested)


@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("layout", ["compact", "full"])
def test_render_translated(lang, layout):
    svg = THEME.render(sample_stats(), build_options("dark", layout=layout, lang=lang))
    ET.fromstring(svg)
    assert MARKERS[lang] in svg
    if lang in ("hi", "zh", "ja"):
        assert "letter-spacing" not in svg


@pytest.mark.parametrize("lang", LANGS)
def test_render_empty_profile(lang):
    stats = sample_stats().model_copy(update={"top_repos": [], "languages": [], "recent_activity": [0] * 84,
                                              "weekday_totals": [0] * 7})
    svg = THEME.render(stats, build_options(layout="full", lang=lang))
    ET.fromstring(svg)
    assert TEXT[lang]["no_squad"] in svg


@pytest.mark.parametrize("lang", LANGS)
def test_error_and_visitor(lang):
    title, detail = common(lang)["err_404"]
    svg = THEME.render_error(title, detail.format(user="octocat"), build_options(lang=lang))
    ET.fromstring(svg)
    assert title in svg
    svg = THEME.render_visitor(common(lang)["visitor_unknown"], build_options(lang=lang))
    ET.fromstring(svg)
    assert VISITOR[lang] in svg and TEXT[lang]["live"] in svg


def test_market_value_formats():
    stats = sample_stats()
    assert market_value(stats).startswith("€") and market_value(stats).endswith("M")
    assert "Mio. €" in market_value_text(stats, "de")
    assert market_value_text(stats, "pt").startswith("€ ") and "," in market_value_text(stats, "pt")
    assert "万欧元" in market_value_text(stats, "zh")
    assert "万ユーロ" in market_value_text(stats, "ja")
