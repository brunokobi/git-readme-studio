from .arcade import ArcadeTheme
from ..i18n import normalize_lang
from .base import HIDEABLE, RenderOptions, Theme
from .effects import auto_light, sign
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


# Where each theme's cards carry the studio's address: (colour, (position, baseline lift from the bottom edge)).
# Mini-games and news use the same colour at the bottom centre, unless SIGNATURE_PLACES_WIDE says otherwise.
SIGNATURE_PLACES: dict[str, tuple[str, tuple[str, float]]] = {
    "matrix_8bit": ("#00C832", ("center", 19.0)),
    "neon_sunset": ("#E9D5FF", ("center", 5.0)),
    "rpg": ("#C9D3F5", ("center", 20.0)),
    "arcade": ("#FFF1C1", ("center", 14.0)),
    "scifi_hud": ("#A9BAB3", ("center", 5.0)),
    "tcg_card": ("#2A1546", ("center", 4.5)),
    "anime": ("#7FA6C9", ("center", 5.0)),
    "football_manager": ("#86EFAC", ("right", 5.0)),
    "kawaii_pink": ("#C2185B", ("center", 17.0)),
}
SIGNATURE_PLACES_WIDE: dict[str, tuple[str, float]] = {"rpg": ("center", 10.0)}


def finish(svg: str, theme_id: str, mode: str, signed: str = "") -> str:
    """Last step of every image: the studio's address when `signed` is "card", "game" or "news", then the
    automatic light version for themes drawn only for dark."""
    theme = THEMES.get(theme_id)
    if signed:
        color, place = SIGNATURE_PLACES.get(theme_id, ("#8B949E", ("center", 5.0)))
        if signed != "card":
            place = SIGNATURE_PLACES_WIDE.get(theme_id, ("center", 5.0))
        svg = sign(svg, color, place)
    if mode == "light" and theme is not None and "light" not in theme.modes:
        return auto_light(svg, getattr(theme, "light_overrides", None))
    return svg
