import re
import xml.etree.ElementTree as ET

import pytest

from app.i18n import LANGS
from app.news_service import sample_news
from app.sample import sample_stats
from app.themes import THEMES, build_options
from app.themes.contacts import render_badge
from app.themes.games import render_game
from app.themes.news import render_news, render_news_error
from app.themes.rpg import HERO, HERO_COLORS, TEXT

RPG = THEMES["rpg"]
AVATAR = "data:image/png;base64,iVBORw0KGgo="


def texts(svg: str) -> list[str]:
    return ["".join(t.itertext()) for t in ET.fromstring(svg).iter() if t.tag.endswith("text")]


@pytest.mark.parametrize("lang", LANGS)
def test_hp_mp_keys_in_every_language(lang):
    table = TEXT[lang]
    for key in ("hp", "mp", "hp_title", "mp_title"):
        assert table.get(key), (lang, key)
    for layout in ("compact", "full"):
        svg = RPG.render(sample_stats(), build_options(None, None, None, layout, lang))
        shown = texts(svg)
        assert table["hp"] in shown and table["mp"] in shown
        assert "1,342 / 1,500" in shown  # contributions in the last year against a round maximum


@pytest.mark.parametrize("lang", ["hi", "zh", "ja"])
def test_no_letter_spacing_for_devanagari_and_cjk(lang):
    for layout in ("compact", "full"):
        assert "letter-spacing" not in RPG.render(sample_stats(), build_options(None, None, None, layout, lang))
    assert "letter-spacing" not in render_news(sample_news(), "rpg", build_options(lang=lang))
    assert "letter-spacing" in RPG.render(sample_stats(), build_options(None, None, None, "full", "pt"))


def test_avatar_is_pixelated_and_falls_back_to_pixel_hero():
    with_small = sample_stats().model_copy(update={"avatar_small_b64": AVATAR, "avatar_b64": None})
    svg = RPG.render(with_small, build_options(None, None, None, "full"))
    assert AVATAR in svg and 'class="px"' in svg and "pixelated" in svg
    hero_colors = set(HERO_COLORS.values())
    none = sample_stats().model_copy(update={"avatar_small_b64": None, "avatar_b64": None})
    fallback = RPG.render(none, build_options(None, None, None, "compact"))
    assert "<image" not in fallback
    assert all(f'fill="{c}"' in fallback for c in hero_colors)
    hidden = RPG.render(with_small, build_options(None, "avatar", None, "full"))
    assert AVATAR not in hidden and "<image" not in hidden
    assert f'fill="{HERO_COLORS["H"]}"' not in hidden
    assert all(len(row) == 16 for row in HERO) and len(HERO) == 16


def test_window_look_and_motion_safe_animations():
    svg = RPG.render(sample_stats(), build_options(None, None, None, "full"))
    assert 'id="rwin"' in svg and 'href="#rc"' in svg  # blue gradient window + gold corners
    assert 'class="glove"' in svg
    # every keyframe animation keeps its final state with reduced motion (fill-mode both)
    for rule in re.findall(r"animation:[^;}]+", svg):
        if "none" not in rule:
            assert "both" in rule, rule
    for numeral in ("I", "V", "X"):
        assert numeral in texts(svg)


def test_rpg_game_news_and_badge_share_the_window():
    stats = sample_stats()
    game = render_game(stats, "rpg", build_options(lang="pt"))
    assert 'id="rwin"' in game and "Caça ao Tesouro".upper() in game
    ET.fromstring(game)
    news = render_news(sample_news(), "rpg", build_options(lang="pt"), 10)
    shown = texts(news)
    assert "AO VIVO" in shown and "URGENTE" in shown and "X" in shown
    assert 'class="glove"' in news and 'id="rwin"' in news
    assert "#E5484D" in news  # ruby gem for urgent items
    err = render_news_error("rpg", build_options(lang="de"))
    assert "Feed vorübergehend" in err and 'id="rwin"' in err
    badge = render_badge("email", "a@b.c", "rpg", "dark", "pt")
    ET.fromstring(badge)
    assert 'id="rbw"' in badge


def test_empty_profile_error_and_visitor():
    empty = sample_stats().model_copy(update={"languages": [], "top_repos": [], "recent_activity": [],
                                              "weekday_totals": [0] * 7, "avatar_b64": None,
                                              "avatar_small_b64": None})
    for lang in LANGS:
        for layout in ("compact", "full"):
            ET.fromstring(RPG.render(empty, build_options(None, None, None, layout, lang)))
    ET.fromstring(RPG.render_error("404", "<x> & y", build_options()))
    ET.fromstring(RPG.render_visitor("Vitória, ES", build_options(lang="ja")))
