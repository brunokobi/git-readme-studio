import xml.etree.ElementTree as ET
from datetime import date

import pytest
from fastapi.testclient import TestClient

from app.github_service import compute_streak, is_valid_username
from app.main import app
from app.sample import sample_stats
from app.themes import HIDEABLE, THEMES, build_options, get_theme

FORBIDDEN = ("<script", "foreignobject", "@import", "javascript:", "http://", "https://fonts")


def assert_safe_svg(svg: str) -> ET.Element:
    root = ET.fromstring(svg)  # raises on any XML breakage
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    lowered = svg.lower().replace("http://www.w3.org/2000/svg", "")
    for bad in FORBIDDEN:
        assert bad not in lowered, bad
    return root


def theme_modes():
    return [(tid, mode) for tid, theme in THEMES.items() for mode in theme.modes]


@pytest.mark.parametrize(("theme_id", "mode"), theme_modes())
def test_render_sample(theme_id, mode):
    svg = THEMES[theme_id].render(sample_stats(), build_options(mode, None, "BK"))
    assert_safe_svg(svg)
    assert "octodev" in svg


@pytest.mark.parametrize("theme_id", [t for t, theme in THEMES.items() if "full" in theme.layouts])
def test_render_full_layout(theme_id):
    svg = THEMES[theme_id].render(sample_stats(), build_options(None, None, None, "full"))
    assert_safe_svg(svg)
    assert "10TH" in svg or theme_id != "arcade"
    empty = sample_stats().model_copy(update={"languages": [], "top_repos": [], "recent_activity": []})
    assert_safe_svg(THEMES[theme_id].render(empty, build_options(None, ",".join(HIDEABLE), None, "full")))
    assert_safe_svg(THEMES[theme_id].render(empty, build_options(None, None, None, "full")))


def test_longest_streak_and_weekdays():
    from app.github_service import compute_longest_streak, weekday_totals

    days = {date(2026, 11, d): 1 for d in (2, 3, 4, 10, 11)}
    assert compute_longest_streak(days) == 3
    assert weekday_totals({date(2026, 12, 7): 5})[0] == 5  # 2026-12-07 is a Monday


@pytest.mark.parametrize("theme_id", list(THEMES))
def test_render_hostile_text_is_escaped(theme_id):
    stats = sample_stats().model_copy(update={
        "display_name": '<script>alert("x")</script> & "Co"',
        "location": "Rua <b>&amp;</b>",
        "avatar_b64": "data:image/png;base64,iVBORw0KGgo=",
    })
    stats.top_repos[0].description = "]]> <!-- & ' \" -->"
    svg = THEMES[theme_id].render(stats, build_options(None, None, '<x>&"'))
    assert_safe_svg(svg)


@pytest.mark.parametrize("theme_id", list(THEMES))
def test_render_everything_hidden_and_empty_profile(theme_id):
    empty = sample_stats().model_copy(update={"languages": [], "top_repos": [], "recent_activity": []})
    assert_safe_svg(THEMES[theme_id].render(empty, build_options(None, ",".join(HIDEABLE))))
    assert_safe_svg(THEMES[theme_id].render(empty, build_options()))


@pytest.mark.parametrize("theme_id", list(THEMES))
def test_error_and_visitor(theme_id):
    theme = THEMES[theme_id]
    assert_safe_svg(theme.render_error("404 // USER NOT FOUND", "@<ghost> & co", build_options()))
    assert_safe_svg(theme.render_visitor("VITÓRIA, ES - BR", build_options("light")))


def test_aliases_and_unknown_theme():
    assert get_theme("gta_vi").id == "neon_sunset"
    assert get_theme("ms_fluent").id == "fluent"
    assert get_theme("google_material").id == "material"
    assert len(THEMES) == 9
    assert get_theme("nope").id == "matrix_8bit"


def test_build_options_filters_hide_and_title():
    opts = build_options("LIGHT", "stars, bogus ,ISSUES", "  a   very long custom title that keeps going  ")
    assert opts.mode == "light"
    assert opts.hide == {"stars", "issues"}
    assert len(opts.custom_title) <= 24


def test_streak():
    today = date(2026, 12, 5)
    days = {date(2026, 12, d): 1 for d in (1, 2, 3, 4)}
    assert compute_streak(days, today) == 4  # today empty -> counts from yesterday
    days[today] = 2
    assert compute_streak(days, today) == 5
    assert compute_streak({}, today) == 0


@pytest.mark.parametrize(("name", "ok"), [("octocat", True), ("a-b-c", True), ("-bad", False),
                                          ("bad-", False), ("a--b", False), ("x" * 40, False), ("", False)])
def test_username_validation(name, ok):
    assert is_valid_username(name) is ok


client = TestClient(app)


def test_api_themes_and_demo():
    data = client.get("/api/themes").json()
    assert {t["id"] for t in data["themes"]} == set(THEMES)
    resp = client.get("/api/demo", params={"theme": "fluent", "mode": "light"})
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("image/svg+xml")
    assert_safe_svg(resp.text)


def test_api_card_invalid_username_returns_svg():
    resp = client.get("/api/card", params={"user": "-bad-", "theme": "neon_sunset"})
    assert resp.status_code == 200
    assert "INVALID USERNAME" in resp.text
    assert_safe_svg(resp.text)


def test_api_visitor_local_and_camo():
    resp = client.get("/api/visitor.svg")
    assert resp.headers["cache-control"].startswith("no-store")
    assert "REDE LOCAL" in resp.text
    camo = client.get("/api/visitor.svg", headers={"User-Agent": "github-camo (abc)"})
    assert "INDISPONÍVEL NO GITHUB" in camo.text


def test_client_ip_headers(monkeypatch):
    from starlette.requests import Request

    from app import geo_service

    def make(headers):
        raw = [(k.lower().encode(), v.encode()) for k, v in headers.items()]
        return Request({"type": "http", "headers": raw, "client": ("10.0.0.1", 1234)})

    monkeypatch.setattr(geo_service.settings, "behind_cloudflare", False)
    assert geo_service.client_ip(make({"X-Forwarded-For": "1.1.1.1, 2.2.2.2"})) == "2.2.2.2"
    assert geo_service.client_ip(make({"CF-Connecting-IP": "3.3.3.3", "X-Real-Ip": "4.4.4.4"})) == "4.4.4.4"
    monkeypatch.setattr(geo_service.settings, "behind_cloudflare", True)
    assert geo_service.client_ip(make({"CF-Connecting-IP": "3.3.3.3", "X-Real-Ip": "4.4.4.4"})) == "3.3.3.3"
    assert geo_service.client_ip(make({})) == "10.0.0.1"


def test_geo_label_formats():
    from app.geo_service import _label

    assert _label({"city": "Vitória", "region_code": "ES", "country_code": "BR"}) == "VITÓRIA, ES - BR"
    assert _label({"country_code": "BR"}) == "BR"
    assert _label({"error": True, "reason": "RateLimited"}) is None


# ---------------------------------------------------------------- snake, arcade extras, player card

from app.themes.arcade import achievements, grade  # noqa: E402
from app.themes.football_manager import attributes, overall, tier_of  # noqa: E402
from app.themes.snake import plan_path, render_snake  # noqa: E402


@pytest.mark.parametrize("theme_id", sorted(THEMES))
@pytest.mark.parametrize("mode", ["dark", "light"])
def test_snake_renders_valid_svg(theme_id, mode):
    svg = render_snake(sample_stats(), theme_id, build_options(mode))
    assert_safe_svg(svg)
    assert "@keyframes snake" in svg


def test_snake_empty_calendar():
    stats = sample_stats().model_copy(update={"calendar": [0] * 30})
    svg = render_snake(stats, "arcade", build_options())
    assert_safe_svg(svg)
    assert "Nothing to eat yet" in svg


def test_snake_path_eats_every_target():
    targets = {(0, 0), (3, 2), (5, 6), (1, 4)}
    points, eaten = plan_path(targets, (-2, 0))
    assert set(eaten) == targets
    assert points[0] == (0, -2, 0)
    steps = [p[0] for p in points]
    assert steps == sorted(steps)


def test_api_snake_and_demo():
    r = client.get("/api/demo/snake?theme=material&mode=light")
    assert r.status_code == 200 and "image/svg+xml" in r.headers["content-type"]
    r = client.get("/api/snake?user=-bad-")
    assert r.status_code == 200 and "INVALID USERNAME" in r.text


def test_arcade_grade_and_achievements():
    stats = sample_stats()
    assert grade(stats) in "SABCD"
    empty = stats.model_copy(update=dict(total_commits=0, total_stars=0, total_prs=0, followers=0,
                                         contributions_last_year=0, longest_streak_days=0, languages=[],
                                         account_age_years=0, weekday_totals=[0] * 7))
    assert grade(empty) == "D"
    assert not any(ok for _, _, ok in achievements(empty))
    assert len(achievements(stats)) == 8


def test_player_card_tiers():
    stats = sample_stats()
    assert tier_of(overall(attributes(stats))) == "special"
    low = stats.model_copy(update=dict(total_commits=10, total_prs=0, total_issues=0, contributions_last_year=5,
                                       total_stars=0, followers=0, longest_streak_days=1, account_age_years=0))
    assert tier_of(overall(attributes(low))) == "bronze"
    assert [tier_of(v) for v in (60, 70, 80, 90)] == ["bronze", "silver", "gold", "special"]


from app.themes.games import GAMES, game_name, render_game  # noqa: E402


@pytest.mark.parametrize("theme_id", sorted(THEMES))
@pytest.mark.parametrize("mode", ["dark", "light"])
@pytest.mark.parametrize("days", [371, 91, 0])
def test_games_render_for_every_theme(theme_id, mode, days):
    stats = sample_stats()
    stats = stats.model_copy(update={"calendar": stats.calendar[-days:] if days else [0] * 20})
    svg = render_game(stats, theme_id, build_options(mode, None, "<b>&"))
    assert_safe_svg(svg)
    assert "<b>" not in svg


def test_game_names_and_api_aliases():
    assert game_name("arcade") == "Snake" and game_name("material") == "Breakout"
    assert set(GAMES) <= set(THEMES)
    assert client.get("/api/demo/game?theme=fluent&mode=light").status_code == 200
    themes = client.get("/api/themes").json()["themes"]
    assert all("game" in t for t in themes)


from app.themes.contacts import KINDS, render_badge  # noqa: E402


@pytest.mark.parametrize("theme_id", sorted(THEMES))
@pytest.mark.parametrize("kind", sorted(KINDS))
def test_contact_badges(theme_id, kind):
    for mode in ("dark", "light"):
        svg = render_badge(kind, '<img src=x onerror=1>&"', theme_id, mode)
        assert_safe_svg(svg)
        assert "<img" not in svg
        assert_safe_svg(render_badge(kind, "", theme_id, mode))


def test_api_badge():
    r = client.get("/api/badge?kind=whatsapp&value=%2B55%2027%2099999-0000&theme=arcade")
    assert r.status_code == 200 and "image/svg+xml" in r.headers["content-type"]
    assert client.get("/api/badge?kind=myspace").status_code == 422
