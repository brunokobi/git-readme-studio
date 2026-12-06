from .arcade import ArcadeTheme
from ..i18n import normalize_lang
from .base import HIDEABLE, RenderOptions, Theme
from .effects import auto_light
from .fluent import FluentTheme
from .football_manager import FootballManagerTheme
from .kawaii_pink import KawaiiPinkTheme
from .material import MaterialTheme
from .matrix_8bit import Matrix8BitTheme
from .minimal import MinimalTheme
from .neon_sunset import NeonSunsetTheme
from .rpg import RpgTheme
from .scifi_hud import SciFiHudTheme
from .anime import AnimeTheme
from .tcg_card import TcgCardTheme

THEMES: dict[str, Theme] = {
    theme.id: theme
    for theme in (
        Matrix8BitTheme(), NeonSunsetTheme(), RpgTheme(), ArcadeTheme(), SciFiHudTheme(), TcgCardTheme(),
        AnimeTheme(), FootballManagerTheme(), KawaiiPinkTheme(), FluentTheme(), MaterialTheme(), MinimalTheme(),
    )
}

# Names used in the original spec, kept so old links keep working.
ALIASES = {"gta_vi": "neon_sunset", "ms_fluent": "fluent", "google_material": "material"}


def get_theme(theme_id: str | None, default: str = "matrix_8bit") -> Theme:
    key = (theme_id or "").strip().lower()
    key = ALIASES.get(key, key)
    return THEMES.get(key) or THEMES[default]


def build_options(
    mode: str | None = None, hide: str | None = None, custom_title: str | None = None, layout: str | None = None,
    lang: str | None = None,
) -> RenderOptions:
    hidden = frozenset(part.strip().lower() for part in (hide or "").split(",") if part.strip()) & HIDEABLE
    title = " ".join((custom_title or "").split())[:24] or None
    return RenderOptions(
        mode="light" if (mode or "").lower() == "light" else "dark",
        hide=hidden,
        custom_title=title,
        layout="compact" if (layout or "").lower() == "compact" else "full",
        lang=normalize_lang(lang),
    )


__all__ = ["ALIASES", "HIDEABLE", "THEMES", "RenderOptions", "Theme", "build_options", "get_theme"]


def finish(svg: str, theme_id: str, mode: str) -> str:
    """Last step of every image: themes drawn only for dark get their automatic light version."""
    theme = THEMES.get(theme_id)
    if mode == "light" and theme is not None and "light" not in theme.modes:
        return auto_light(svg, getattr(theme, "light_overrides", None))
    return svg
