"""SVG texts of the scifi_hud and tcg_card themes follow RenderOptions.lang."""

import xml.etree.ElementTree as ET

import pytest

from app.i18n import LANGS, common
from app.sample import sample_stats
from app.themes import scifi_hud, tcg_card
from app.themes.base import RenderOptions

THEMES = {"scifi_hud": scifi_hud.SciFiHudTheme(), "tcg_card": tcg_card.TcgCardTheme()}

# One characteristic string per theme x language, for each layout.
EXPECTED = {
    "scifi_hud": {
        "compact": {"pt": "TELEMETRIA", "en": "PRIORITY TARGETS", "hi": "प्राथमिक लक्ष्य", "zh": "优先目标",
                    "ja": "優先目標", "de": "PRIMÄRZIELE"},
        "full": {"pt": "AQUISIÇÃO DE ALVOS", "en": "TARGET ACQUISITION", "hi": "लक्ष्य अधिग्रहण", "zh": "目标获取",
                 "ja": "目標捕捉", "de": "ZIELERFASSUNG"},
        "error": {"pt": "ALERTA", "en": "ALERT", "hi": "चेतावनी", "zh": "警报", "ja": "警告", "de": "ALARM"},
        "visitor": {"pt": "CONTATO DETECTADO", "en": "CONTACT DETECTED", "hi": "संपर्क मिला", "zh": "检测到接触",
                    "ja": "接触を検知", "de": "KONTAKT ERFASST"},
    },
    "tcg_card": {
        "compact": {"pt": "HABILIDADES", "en": "ABILITIES", "hi": "क्षमताएँ", "zh": "能力", "ja": "アビリティ",
                    "de": "FÄHIGKEITEN"},
        "full": {"pt": "ATRIBUTOS DE BATALHA", "en": "BATTLE STATS", "hi": "युद्ध आँकड़े", "zh": "战斗属性",
                 "ja": "バトルステータス", "de": "KAMPFWERTE"},
        "error": {"pt": "Esta carta não está na coleção", "en": "This card is missing", "hi": "यह कार्ड संग्रह में नहीं",
                  "zh": "收藏中缺少这张卡", "ja": "このカードはコレクションにない", "de": "Diese Karte fehlt"},
        "visitor": {"pt": "Novo colecionador", "en": "New collector", "hi": "नया संग्राहक", "zh": "新收藏家",
                    "ja": "新しいコレクター", "de": "Neuer Sammler"},
    },
}


def _texts(svg: str) -> str:
    root = ET.fromstring(svg)
    return " ".join("".join(el.itertext()) for el in root.iter() if el.tag.endswith(("text", "title")))


@pytest.mark.parametrize("theme_id", THEMES)
@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("layout", ["compact", "full"])
def test_render_translated(theme_id, lang, layout):
    svg = THEMES[theme_id].render(sample_stats(), RenderOptions(layout=layout, lang=lang))
    assert EXPECTED[theme_id][layout][lang] in _texts(svg)


@pytest.mark.parametrize("theme_id", THEMES)
@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("layout", ["compact", "full"])
def test_empty_profile_parses(theme_id, lang, layout):
    empty = sample_stats().model_copy(update={"languages": [], "top_repos": [], "recent_activity": [], "bio": None})
    ET.fromstring(THEMES[theme_id].render(empty, RenderOptions(layout=layout, lang=lang)))


@pytest.mark.parametrize("theme_id", THEMES)
@pytest.mark.parametrize("lang", LANGS)
def test_error_and_visitor_translated(theme_id, lang):
    opts = RenderOptions(lang=lang)
    title, detail = common(lang)["err_404"]
    err = THEMES[theme_id].render_error(title, detail.format(user="ghost"), opts)
    assert EXPECTED[theme_id]["error"][lang] in _texts(err)
    vis = THEMES[theme_id].render_visitor(common(lang)["visitor_local"], opts)
    assert EXPECTED[theme_id]["visitor"][lang] in _texts(vis)


@pytest.mark.parametrize("module", [scifi_hud, tcg_card])
def test_text_tables_complete(module):
    keys = set(module.TEXT["en"])
    for lang in LANGS:
        assert set(module.TEXT[lang]) == keys, lang


@pytest.mark.parametrize("theme_id", THEMES)
@pytest.mark.parametrize("lang", ["hi", "zh", "ja"])
def test_no_letter_spacing_for_complex_scripts(theme_id, lang):
    svg = THEMES[theme_id].render(sample_stats(), RenderOptions(layout="full", lang=lang))
    assert 'letter-spacing="1.5"' not in svg and 'letter-spacing="2"' not in svg
