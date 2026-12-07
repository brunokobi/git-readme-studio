import re
from xml.etree import ElementTree

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.news_service import NewsUnavailable, sample_news
from app.sample import sample_stats
from app.themes import THEMES
from app.themes.compose import WIDTH, compose, scope, size

client = TestClient(app)
SIGNATURE = "readme.brunokobi.tech"


def _card(w: int, h: int, body: str = "") -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f"<title>t</title><style>.row{{animation:in 1s}} #glow{{fill:red}} @keyframes in{{from{{opacity:0}}}}</style>"
            f'<defs><linearGradient id="glow"/></defs><rect class="row big" fill="url(#glow)"/>{body}</svg>')


def test_scope_prefixes_classes_ids_and_keyframes():
    out = scope(_card(100, 50), "c1")
    assert 'class="c1row c1big"' in out
    assert 'id="c1glow"' in out and 'url(#c1glow)' in out
    assert "@keyframes c1in" in out and "animation:c1in 1s" in out
    assert ".c1row" in out and "#c1glow" in out


def test_compose_stacks_rows_and_puts_two_cards_side_by_side():
    svg = compose([[_card(800, 400)], [_card(400, 200), _card(400, 300)], [_card(400, 100)]], "Perfil")
    root = ElementTree.fromstring(svg)
    assert size(svg) == (WIDTH, float(root.get("height")))
    nested = root.findall("{http://www.w3.org/2000/svg}svg")
    assert len(nested) == 4
    half = (WIDTH - 12) / 2
    assert [n.get("x") for n in nested] == ["0", "0", f"{half + 12:g}", "0"]
    # the full-width card on the last row is scaled to the whole width
    assert nested[3].get("width") == str(WIDTH) and nested[3].get("height") == "200"
    # every card keeps its own styles: no two cards share a class name
    assert 'class="c0row' in svg and 'class="c1row' in svg and 'class="c3row' in svg


@pytest.mark.parametrize("theme_id", list(THEMES))
@pytest.mark.parametrize("mode", ["dark", "light"])
def test_demo_profile_is_one_valid_svg_in_every_theme(theme_id, mode):
    res = client.get(f"/api/demo/profile?theme={theme_id}&mode={mode}&stack=python,react,docker&news=3")
    assert res.status_code == 200
    assert res.headers["content-type"].startswith("image/svg+xml")
    root = ElementTree.fromstring(res.text)
    assert root.get("width") == str(WIDTH)
    assert len(root.findall("{http://www.w3.org/2000/svg}svg")) == 5  # card, game, achievements, stack, news
    assert res.text.count(SIGNATURE) == 1  # signed once, at the bottom
    # no element id is defined twice once the cards share a document
    ids = re.findall(r'\bid="([^"]+)"', res.text)
    assert len(ids) == len(set(ids))


def test_demo_profile_options_choose_the_cards():
    only_card = client.get("/api/demo/profile?theme=minimal&game=0&ach=0")
    assert len(ElementTree.fromstring(only_card.text).findall("{http://www.w3.org/2000/svg}svg")) == 1
    game_only = client.get("/api/demo/profile?theme=arcade&ach=0")
    assert len(ElementTree.fromstring(game_only.text).findall("{http://www.w3.org/2000/svg}svg")) == 2
    assert client.get("/api/demo/profile?news=11").status_code == 422


def test_profile_looks_up_the_user_once_and_skips_news_when_down(monkeypatch):
    calls = []

    async def stats(username):
        calls.append(username)
        return sample_stats()

    async def down():
        raise NewsUnavailable("offline")

    monkeypatch.setattr("app.main.github_service.get_user_stats", stats)
    monkeypatch.setattr("app.main.get_news", down)
    res = client.get("/api/profile?user=octodev-profile&theme=rpg&news=3", headers={"user-agent": "github-camo"})
    assert res.status_code == 200
    assert calls == ["octodev-profile"]
    assert len(ElementTree.fromstring(res.text).findall("{http://www.w3.org/2000/svg}svg")) == 3  # no news row

    async def ok():
        return sample_news()

    monkeypatch.setattr("app.main.get_news", ok)
    res = client.get("/api/profile?user=octodev-profile&theme=rpg&news=3", headers={"user-agent": "github-camo"})
    assert len(ElementTree.fromstring(res.text).findall("{http://www.w3.org/2000/svg}svg")) == 4


def test_profile_rejects_invalid_user_with_themed_error():
    res = client.get("/api/profile?user=-bad-&theme=matrix_8bit")
    assert res.status_code == 200
    assert "svg" in res.text
