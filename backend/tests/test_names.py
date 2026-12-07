"""No theme cuts the owner's name or login: long ones shrink (or squeeze) but stay whole."""

import pytest

from app.sample import sample_stats
from app.themes import THEMES, build_options
from app.themes.games import render_game

LONG_NAME = "Maria Fernanda Albuquerque de Souza Valadares"
LONG_LOGIN = "a-very-long-github-login-name-x"  # 31 characters


def _stats():
    return sample_stats().model_copy(update={"display_name": LONG_NAME, "username": LONG_LOGIN})


@pytest.mark.parametrize("theme_id", list(THEMES))
@pytest.mark.parametrize("layout", ["full", "compact"])
def test_card_keeps_the_whole_name(theme_id, layout):
    svg = THEMES[theme_id].render(_stats(), build_options(None, None, None, layout, "pt"))
    shown = LONG_NAME.upper() if theme_id == "football_manager" else LONG_NAME
    assert shown in svg or LONG_LOGIN in svg  # the theme shows the name (or, like Arcade, the login)
    if shown in svg:
        assert shown[:20] + "…" not in svg


@pytest.mark.parametrize("theme_id", list(THEMES))
def test_game_keeps_the_whole_login(theme_id):
    svg = render_game(_stats(), theme_id, build_options(None, None, None, None, "pt"))
    assert LONG_LOGIN in svg or LONG_LOGIN.upper() in svg
