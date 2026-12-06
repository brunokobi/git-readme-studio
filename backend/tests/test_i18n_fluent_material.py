"""SVG texts of the fluent and material themes follow the requested language."""

import xml.etree.ElementTree as ET

import pytest

from app.i18n import LANGS, common
from app.sample import sample_stats
from app.themes import build_options, get_theme
from app.themes.fluent import TEXT as FLUENT_TEXT
from app.themes.material import TEXT as MATERIAL_TEXT

TABLES = {"fluent": FLUENT_TEXT, "material": MATERIAL_TEXT}

# one characteristic string per theme x language (search box placeholder / top-repos heading)
EXPECTED = {
    "fluent": {"en": "Search repositories", "pt": "Pesquisar repositórios", "de": "Repositories durchsuchen",
               "hi": "रिपॉज़िटरी खोजें", "zh": "搜索仓库", "ja": "リポジトリを検索"},
    "material": {"en": "Top repositories", "pt": "Principais repositórios", "de": "Top-Repositories",
                 "hi": "टॉप रिपॉज़िटरी", "zh": "热门仓库", "ja": "人気のリポジトリ"},
}
# English chrome that must not leak into the other languages
ENGLISH_ONLY = ("Search repositories", "Overview", "Top repositories", "Less", "More", "GitHub stats of")


def _texts(svg: str) -> str:
    root = ET.fromstring(svg)
    return " ".join("".join(el.itertext()) for el in root.iter() if el.tag.endswith(("text", "title", "desc")))


@pytest.mark.parametrize("theme_id", TABLES)
def test_all_keys_in_all_languages(theme_id):
    table = TABLES[theme_id]
    keys = set(table["en"])
    for lang in LANGS:
        assert set(table[lang]) == keys, (theme_id, lang, keys ^ set(table[lang]))


@pytest.mark.parametrize("theme_id", TABLES)
@pytest.mark.parametrize("lang", LANGS)
@pytest.mark.parametrize("layout", ["compact", "full"])
@pytest.mark.parametrize("mode", ["light", "dark"])
def test_render_translated(theme_id, lang, layout, mode):
    svg = get_theme(theme_id).render(sample_stats(), build_options(mode, None, None, layout, lang))
    text = _texts(svg)
    if layout == "full" or theme_id == "fluent":
        assert EXPECTED[theme_id][lang] in text
    else:
        assert TABLES[theme_id][lang]["top_repos"] in text
    if lang != "en":
        for word in ENGLISH_ONLY:
            assert word not in text, (theme_id, lang, word)


@pytest.mark.parametrize("theme_id", TABLES)
@pytest.mark.parametrize("lang", LANGS)
def test_render_empty_and_hidden(theme_id, lang):
    stats = sample_stats().model_copy(update={"languages": [], "top_repos": [], "recent_activity": [0] * 84,
                                              "weekday_totals": [0] * 7})
    theme = get_theme(theme_id)
    for layout in ("compact", "full"):
        ET.fromstring(theme.render(stats, build_options("light", None, None, layout, lang)))
        hide = "languages,top_repos,activity,avatar,commits,stars"
        ET.fromstring(theme.render(sample_stats(), build_options("dark", hide, None, layout, lang)))
    assert TABLES[theme_id][lang]["no_repos"] in _texts(theme.render(stats, build_options("light", None, None,
                                                                                          "full", lang)))


@pytest.mark.parametrize("theme_id", TABLES)
@pytest.mark.parametrize("lang", LANGS)
def test_error_and_visitor(theme_id, lang):
    theme = get_theme(theme_id)
    opts = build_options("light", lang=lang)
    words = common(lang)
    title, detail = words["err_404"]
    error = _texts(theme.render_error(title, detail.format(user="ghost"), opts))
    assert title in error
    if theme_id == "fluent":
        assert FLUENT_TEXT[lang]["title"] in error
    visitor = _texts(theme.render_visitor(words["visitor_unknown"], opts))
    prefix = TABLES[theme_id][lang]["visitor"].split("{label}")[0]
    assert prefix in visitor and words["visitor_unknown"] in visitor
    if theme_id == "fluent":
        assert FLUENT_TEXT[lang]["live"] in visitor
