from xml.etree import ElementTree

import pytest
from fastapi.testclient import TestClient

from app.i18n import LANGS
from app.main import app
from app.sample import sample_stats
from app.themes import THEMES, build_options
from app.themes.panels import (
    ACH_TEXT,
    ACHIEVEMENTS,
    CATEGORIES,
    STACK_TEXT,
    TECHS,
    achievement_values,
    parse_stack,
    render_achievements,
    render_stack,
    tier_of,
)

client = TestClient(app)


def test_parse_stack_keeps_known_ids_in_order_without_repeats():
    assert parse_stack("React, python,unknown,REACT,,docker") == ["react", "python", "docker"]
    assert parse_stack(None) == []
    assert len(parse_stack(",".join(TECHS))) == 30


def test_every_tech_has_a_known_category_and_short_monogram():
    for key, tech in TECHS.items():
        assert tech.category in CATEGORIES, key
        assert 1 <= len(tech.mono) <= 3, key
        assert tech.color.startswith("#") and len(tech.color) == 7, key


@pytest.mark.parametrize("theme_id", sorted(THEMES))
@pytest.mark.parametrize("mode", ["dark", "light"])
def test_stack_and_achievements_render_valid_svg_in_every_theme(theme_id, mode):
    opts = build_options(mode, lang="pt")
    stack = render_stack(["python", "react", "docker", "postgresql", "n8n"], theme_id, opts)
    ElementTree.fromstring(stack)
    assert "Python" in stack and "PostgreSQL" in stack
    ach = render_achievements(sample_stats(), theme_id, opts)
    ElementTree.fromstring(ach)
    assert "@octodev" in ach


@pytest.mark.parametrize("lang", LANGS)
def test_panels_have_every_text_in_every_language(lang):
    stack, ach = STACK_TEXT[lang], ACH_TEXT[lang]
    assert set(stack["categories"]) == set(CATEGORIES)
    for a in ACHIEVEMENTS:
        assert a.key in ach["names"] and a.key in ach["units"]
    opts = build_options("dark", lang=lang)
    ElementTree.fromstring(render_stack(["go", "rust"], "arcade", opts))
    ElementTree.fromstring(render_achievements(sample_stats(), "rpg", opts))


def test_empty_stack_shows_a_hint():
    assert "Escolha as tecnologias" in render_stack([], "minimal", build_options("light", lang="pt"))


def test_tiers_follow_the_limits():
    assert tier_of(0, (10, 100, 1000)) == 0
    assert tier_of(10, (10, 100, 1000)) == 1
    assert tier_of(999, (10, 100, 1000)) == 2
    assert tier_of(5000, (10, 100, 1000)) == 3


def test_sample_profile_has_gold_and_silver_medals():
    stats = sample_stats()
    values = achievement_values(stats)
    tiers = {a.key: tier_of(values[a.key], a.limits) for a in ACHIEVEMENTS}
    assert tiers["stars"] == 3 and tiers["commits"] == 2
    svg = render_achievements(stats, "minimal", build_options("light", lang="pt"))
    assert "Ouro" in svg and "Prata" in svg


def test_locked_medal_for_a_new_account():
    stats = sample_stats().model_copy(update={"followers": 0, "total_prs": 0})
    svg = render_achievements(stats, "arcade", build_options("dark", lang="en"))
    assert "Locked" in svg


def test_stack_and_demo_achievement_routes():
    r = client.get("/api/stack", params={"items": "python,react", "theme": "anime"})
    assert r.status_code == 200 and r.headers["content-type"].startswith("image/svg+xml")
    assert "React" in r.text and "readme.brunokobi.tech" in r.text
    r = client.get("/api/demo/achievements", params={"theme": "fluent", "mode": "light", "lang": "de"})
    assert r.status_code == 200 and "Erfolge" in r.text
    data = client.get("/api/stack/catalog").json()
    assert data["categories"] == list(CATEGORIES) and any(t["id"] == "python" for t in data["techs"])
