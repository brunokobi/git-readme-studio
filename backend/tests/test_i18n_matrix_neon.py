"""i18n of the matrix_8bit and neon_sunset themes: every language renders valid SVG with its own words."""

import xml.etree.ElementTree as ET

import pytest

from app.i18n import LANGS, common
from app.models import UserStats
from app.sample import sample_stats
from app.themes import THEMES, build_options

# A string that only shows up when the theme speaks that language.
EXPECTED = {
    "matrix_8bit": {
        "pt": "TELEMETRIA_DE_BOOT", "en": "BOOT_TELEMETRY", "de": "BOOT_TELEMETRIE",
        "hi": "बूट_टेलीमेट्री", "zh": "启动遥测", "ja": "起動テレメトリ",
    },
    "neon_sunset": {
        "pt": "SALDO BANCÁRIO", "en": "BANK BALANCE", "de": "KONTOSTAND",
        "hi": "बैंक बैलेंस", "zh": "银行余额", "ja": "口座残高",
    },
}
FULL_EXPECTED = {
    "matrix_8bit": {
        "pt": "DIAS_ATIVOS", "en": "ACTIVE_DAYS", "de": "AKTIVE_TAGE",
        "hi": "सक्रिय_दिन", "zh": "活跃天数", "ja": "活動日数",
    },
    "neon_sunset": {
        "pt": "MAIS PROCURADOS", "en": "MOST WANTED", "de": "MEISTGESUCHT",
        "hi": "मोस्ट वांटेड", "zh": "头号通缉", "ja": "指名手配",
    },
}
VISITOR = {
    "matrix_8bit": {"pt": "VISITANTE DE", "en": "VISITOR FROM", "de": "BESUCHER AUS",
                    "hi": "आगंतुक", "zh": "访客来自", "ja": "訪問者"},
    "neon_sunset": {"pt": "VISITANTE DE", "en": "VISITOR FROM", "de": "BESUCHER AUS",
                    "hi": "आगंतुक", "zh": "访客来自", "ja": "訪問者"},
}
ERROR = {"pt": "ERRO:", "en": "ERR:", "de": "FEHLER:", "hi": "त्रुटि:", "zh": "错误:", "ja": "エラー:"}

THEME_IDS = tuple(EXPECTED)


def _parse(svg: str) -> ET.Element:
    return ET.fromstring(svg)


@pytest.mark.parametrize("theme_id", THEME_IDS)
@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("mode", ("dark", "light"))
def test_compact_speaks_language(theme_id, lang, mode):
    svg = THEMES[theme_id].render(sample_stats(), build_options(mode, None, None, "compact", lang))
    _parse(svg)
    assert EXPECTED[theme_id][lang] in svg


@pytest.mark.parametrize("theme_id", THEME_IDS)
@pytest.mark.parametrize("lang", LANGS)
def test_full_speaks_language(theme_id, lang):
    svg = THEMES[theme_id].render(sample_stats(), build_options(None, None, None, "full", lang))
    _parse(svg)
    assert FULL_EXPECTED[theme_id][lang] in svg
    assert EXPECTED[theme_id][lang] in svg


@pytest.mark.parametrize("theme_id", THEME_IDS)
@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("layout", ("compact", "full"))
def test_empty_profile_everything_hidden(theme_id, lang, layout):
    empty = UserStats(username="ghost", display_name="Ghost", avatar_b64=None, source="sample")
    hide = "commits,prs,issues,stars,forks,repos,followers,streak,age,languages,top_repos,avatar,activity"
    for opts in (build_options(None, hide, None, layout, lang), build_options(None, None, None, layout, lang)):
        _parse(THEMES[theme_id].render(empty, opts))


@pytest.mark.parametrize("theme_id", THEME_IDS)
@pytest.mark.parametrize("lang", LANGS)
def test_error_and_visitor_speak_language(theme_id, lang):
    theme = THEMES[theme_id]
    opts = build_options(None, None, None, "compact", lang)
    title, detail = common(lang)["err_404"]
    err = theme.render_error(title, detail.format(user="octocat"), opts)
    _parse(err)
    assert title in err
    if theme_id == "matrix_8bit":
        assert ERROR[lang] in err
    visitor = theme.render_visitor(common(lang)["visitor_unknown"], opts)
    _parse(visitor)
    assert VISITOR[theme_id][lang] in visitor


@pytest.mark.parametrize("theme_id", THEME_IDS)
@pytest.mark.parametrize("lang", ("hi", "zh", "ja"))
def test_no_letter_spacing_on_text_for_complex_scripts(theme_id, lang):
    svg = THEMES[theme_id].render(sample_stats(), build_options(None, None, None, "full", lang))
    root = _parse(svg)
    ns = "{http://www.w3.org/2000/svg}"
    spaced = [el for el in root.iter(f"{ns}text") if el.get("letter-spacing") and "".join(el.itertext()).strip()
              and not set("".join(el.itertext())) <= set("01 ")]
    assert not spaced
