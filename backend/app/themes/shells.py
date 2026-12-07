"""The frame that turns the single-image profile into one card, in the style of each theme.

Every card the person picked keeps its content but loses its own border (cropped by its inset, per theme and
kind) and sits inside this frame as a rounded section, so the image always reads as one card: with or without
the mini-game, the achievements, the stack or the news.
"""

from __future__ import annotations

from ..models import UserStats
from .compose import Shell
from .contacts import style_for
from .effects import auto_light

# How much of each card's own border to crop, per theme: card (main stats card), game, panel (stack and
# achievements) and news. Only the frame goes; content always starts further in.
DEFAULT_INSETS = {"card": 4, "game": 3, "panel": 4, "news": 4}
INSETS: dict[str, dict[str, float]] = {
    "matrix_8bit": {"card": 20},
    "rpg": {"card": 11, "game": 8, "panel": 10, "news": 10},
    "arcade": {"card": 15},
    "scifi_hud": {"card": 9, "panel": 14, "news": 14},
    "tcg_card": {"card": 16, "panel": 11, "news": 9},
    "football_manager": {"card": 14},
    "kawaii_pink": {"card": 18, "game": 8, "panel": 14, "news": 14},
    "fluent": {"card": 1},
    "material": {"card": 1},
    "minimal": {"card": 2},
}


def insets_for(theme_id: str) -> dict[str, float]:
    return {**DEFAULT_INSETS, **INSETS.get(theme_id, {})}


def _generic(theme_id: str, mode: str):
    st = style_for(theme_id, mode)
    rx = {"square": 3, "pixel": 3, "chamfer": 8}.get(st.shape, 16)

    def back(w: int, h: int) -> str:
        return (f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="{st.bg}" stroke="{st.border}" stroke-width="2"/>'
                f'<rect x="6" y="6" width="{w - 12}" height="{h - 12}" rx="{max(2, rx - 4)}" fill="none" stroke="{st.accent}" '
                'stroke-opacity=".28"/>')

    return Shell(pad=16, back=back, radius=10, sign_color=st.sub)


def _rpg(mode: str):
    def back(w: int, h: int) -> str:
        return (f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="9" fill="#070B22"/>'
                f'<rect x="4" y="4" width="{w - 8}" height="{h - 8}" rx="7" fill="#101A4A" stroke="#F4F7FF" stroke-width="2.5"/>'
                f'<rect x="8.5" y="8.5" width="{w - 17}" height="{h - 17}" rx="4" fill="none" stroke="#C9D3EE" stroke-opacity=".7"/>')

    return Shell(pad=16, back=back, radius=6, sign_color="#C9D3EE")


def _arcade(mode: str):
    def back(w: int, h: int) -> str:
        return (f'<rect width="{w}" height="{h}" rx="16" fill="#0B0E2D"/>'
                f'<rect x="5" y="5" width="{w - 10}" height="{h - 10}" rx="12" fill="none" stroke="#00E5FF" stroke-width="3"/>'
                f'<rect x="11" y="11" width="{w - 22}" height="{h - 22}" rx="8" fill="none" stroke="#FF3366" stroke-opacity=".6"/>')

    return Shell(pad=18, back=back, radius=8, sign_color="#7DD3FC")


def _tcg(stats: UserStats):
    from .base import REDUCED_MOTION
    from .tcg_card import STYLE, _defs, _foil_card, _sweep, rarity

    tier = rarity(stats)
    return Shell(pad=26, back=lambda w, h: f"<style>{STYLE}{REDUCED_MOTION}</style>" + _defs(tier) + _foil_card(w, h, 22, tier),
                 front=lambda w, h: _sweep(w, h, 22), radius=12, sign_color="#2A1546")


def shell_for(theme_id: str, mode: str, stats: UserStats, native_light: bool) -> tuple[Shell, dict[str, float]]:
    if theme_id == "tcg_card":
        shell = _tcg(stats)
    elif theme_id == "rpg":
        shell = _rpg(mode)
    elif theme_id == "arcade":
        shell = _arcade(mode)
    else:
        shell = _generic(theme_id, mode)
    if mode == "light" and not native_light:  # dark-only themes: lighten the frame like their cards
        back, front = shell.back, shell.front
        shell = Shell(pad=shell.pad, back=lambda w, h: auto_light(back(w, h)), front=lambda w, h: auto_light(front(w, h)),
                      gap=shell.gap, radius=shell.radius, sign_color=auto_light(shell.sign_color))
    return shell, insets_for(theme_id)
