"""Shared helpers for SVG themes.

Every theme returns a self-contained SVG string that survives GitHub's camo proxy:
no <script>, no <foreignObject>, no external fonts or images (the avatar is a data URI).
"""

from __future__ import annotations

import hashlib
import html
import math
import random
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import ClassVar, Literal

from ..i18n import DEFAULT_LANG, common
from ..i18n import fmt_month as _fmt_month
from ..models import UserStats

HIDEABLE = frozenset(
    {"commits", "prs", "issues", "stars", "forks", "repos", "followers", "streak", "age",
     "languages", "top_repos", "avatar", "activity"}
)

REDUCED_MOTION = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"

MONO = "'Courier New',Consolas,'DejaVu Sans Mono','Liberation Mono',monospace"
SANS = "'Segoe UI',Ubuntu,-apple-system,BlinkMacSystemFont,Roboto,'Helvetica Neue',Arial,sans-serif"


@dataclass(frozen=True)
class RenderOptions:
    mode: Literal["dark", "light"] = "dark"
    hide: frozenset[str] = field(default_factory=frozenset)
    custom_title: str | None = None
    layout: Literal["compact", "full"] = "full"
    lang: str = DEFAULT_LANG  # pt | en | hi | zh | ja | de, see app/i18n.py

    def show(self, key: str) -> bool:
        return key not in self.hide


class Theme(ABC):
    id: ClassVar[str]
    name: ClassVar[str]
    group: ClassVar[Literal["games", "corporate", "cute"]]
    description: ClassVar[str]
    modes: ClassVar[tuple[str, ...]] = ("dark",)
    # Mode the studio switches to when the theme is picked (pastel themes look best in light).
    default_mode: ClassVar[str] = "dark"
    # "full" = taller card with more stats; themes that don't offer it ignore the option.
    layouts: ClassVar[tuple[str, ...]] = ("compact",)

    @abstractmethod
    def render(self, stats: UserStats, opts: RenderOptions) -> str: ...

    @abstractmethod
    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str: ...

    @abstractmethod
    def render_visitor(self, label: str, opts: RenderOptions) -> str: ...

    def info(self) -> dict:
        return {"id": self.id, "name": self.name, "group": self.group,
                # every theme offers both modes: themes drawn for dark get an automatic light version
                "description": self.description, "modes": ["dark", "light"], "layouts": list(self.layouts),
                "default_mode": self.default_mode}


# --------------------------------------------------------------------------- text


def esc(value: object) -> str:
    """XML-escape any dynamic text before it goes into the SVG."""
    return html.escape(str(value), quote=True)


def truncate(text: str | None, limit: int) -> str:
    text = " ".join((text or "").split())
    return text if len(text) <= limit else text[: max(1, limit - 1)].rstrip() + "…"


def name_width(text: str, size: float, *, bold: bool = False, mono: bool = False) -> float:
    """Generous estimate of a line's width in px (better wide than short: a name must never spill out)."""
    import unicodedata

    from ..i18n import is_wide

    em = 0.0
    for ch in text:
        if unicodedata.category(ch) == "Mn":
            continue
        if is_wide(ch):
            em += 1.0
        elif mono:
            em += 0.62
        elif "\u0900" <= ch <= "\u097f":
            em += 0.72
        elif ch in "MWmw@%#&":
            em += 0.92
        elif ch in "iljI.,:;'|!() ":
            em += 0.32
        elif ch.isupper() or ch.isdigit():
            em += 0.7
        else:
            em += 0.58
    return em * size * (1.08 if bold else 1)


def fit_name(text: str | None, room: float, size: float, *, bold: bool = False, mono: bool = False,
             floor: float = 0.55) -> str:
    """Attributes that keep a person's name (or login) whole in ``room`` px: the font shrinks down to
    ``floor`` x ``size`` and, past that, textLength squeezes the letters. Never cuts the name.
    Returns ' font-size="..."' (plus textLength/lengthAdjust when needed) for the <text> element."""
    text = " ".join((text or "").split())
    width = name_width(text, size, bold=bold, mono=mono)
    if width <= room:
        return f' font-size="{size:g}"'
    new = max(size * floor, size * room / width)
    attrs = f' font-size="{new:.1f}"'
    if name_width(text, new, bold=bold, mono=mono) > room:
        attrs += f' textLength="{room:.0f}" lengthAdjust="spacingAndGlyphs"'
    return attrs


def name_of(stats: UserStats) -> str:
    """The owner's name as written on a card: the display name, or the login when there is none."""
    return " ".join((stats.display_name or stats.username or "").split()) or stats.username


def fmt_int(value: int) -> str:
    return f"{value:,}"


def fmt_compact(value: int) -> str:
    for size, suffix in ((1_000_000_000, "B"), (1_000_000, "M"), (1_000, "k")):
        if abs(value) >= size:
            scaled = value / size
            return f"{scaled:.1f}".rstrip("0").rstrip(".") + suffix
    return str(value)


def fmt_month(iso: str, lang: str = "en") -> str:
    return _fmt_month(iso, lang)


# --------------------------------------------------------------------------- svg


def svg_document(width: int, height: int, body: str, *, style: str, title: str, desc: str = "") -> str:
    from .effects import count_up  # local import: effects is a leaf module, kept out of base's import time

    body, count_css = count_up(body)
    style += count_css
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="t d">'
        f'<title id="t">{esc(title)}</title><desc id="d">{esc(desc or title)}</desc>'
        f"<style>{style}{REDUCED_MOTION}</style>{body}</svg>"
    )


def avatar_image(stats: UserStats, x: float, y: float, size: float, clip_id: str, extra: str = "") -> str:
    if not stats.avatar_b64:
        return ""
    return (
        f'<image href="{esc(stats.avatar_b64)}" x="{x}" y="{y}" width="{size}" height="{size}" '
        f'clip-path="url(#{clip_id})" preserveAspectRatio="xMidYMid slice"{extra}/>'
    )


def star_points(cx: float, cy: float, outer: float, inner: float, points: int = 5) -> str:
    coords = []
    for i in range(points * 2):
        radius = outer if i % 2 == 0 else inner
        angle = math.pi / points * i - math.pi / 2
        coords.append(f"{cx + radius * math.cos(angle):.1f},{cy + radius * math.sin(angle):.1f}")
    return " ".join(coords)


def polar(cx: float, cy: float, radius: float, degrees: float) -> tuple[float, float]:
    rad = math.radians(degrees - 90)
    return cx + radius * math.cos(rad), cy + radius * math.sin(rad)


def arc_path(cx: float, cy: float, radius: float, start: float, end: float) -> str:
    """Arc from `start` to `end` degrees, 0 = 12 o'clock, clockwise."""
    end = min(end, start + 359.99)
    x1, y1 = polar(cx, cy, radius, start)
    x2, y2 = polar(cx, cy, radius, end)
    large = 1 if end - start > 180 else 0
    return f"M{x1:.2f},{y1:.2f} A{radius},{radius} 0 {large} 1 {x2:.2f},{y2:.2f}"


def wedge_path(cx: float, cy: float, radius: float, start: float, end: float) -> str:
    return f"M{cx},{cy} L" + arc_path(cx, cy, radius, start, end)[1:] + " Z"


def pixel_frame(x: float, y: float, w: float, h: float, s: float) -> str:
    """Polygon points of a rectangle with stepped (8-bit) corners."""
    pts = [
        (x + 2 * s, y), (x + w - 2 * s, y), (x + w - 2 * s, y + s), (x + w - s, y + s),
        (x + w - s, y + 2 * s), (x + w, y + 2 * s), (x + w, y + h - 2 * s), (x + w - s, y + h - 2 * s),
        (x + w - s, y + h - s), (x + w - 2 * s, y + h - s), (x + w - 2 * s, y + h), (x + 2 * s, y + h),
        (x + 2 * s, y + h - s), (x + s, y + h - s), (x + s, y + h - 2 * s), (x, y + h - 2 * s),
        (x, y + 2 * s), (x + s, y + 2 * s), (x + s, y + s), (x + 2 * s, y + s),
    ]
    return " ".join(f"{px:g},{py:g}" for px, py in pts)


def seeded_rng(seed: str) -> random.Random:
    return random.Random(int(hashlib.sha256(seed.encode()).hexdigest()[:16], 16))


# --------------------------------------------------------------------------- metrics


def metric_items(stats: UserStats, opts: RenderOptions) -> list[tuple[str, str, int]]:
    """(key, label, value) for every visible metric, in a stable order."""
    names = common(opts.lang)["metrics"]
    items = [
        ("commits", names["commits"], stats.total_commits),
        ("prs", names["prs"], stats.total_prs),
        ("issues", names["issues"], stats.total_issues),
        ("stars", names["stars"], stats.total_stars),
        ("forks", names["forks"], stats.total_forks),
        ("repos", names["repos"], stats.public_repos),
        ("followers", names["followers"], stats.followers),
        ("streak", names["streak"], stats.streak_days),
        ("age", names["age"], stats.account_age_years),
    ]
    return [item for item in items if opts.show(item[0])]


def wanted_level(stats: UserStats) -> int:
    """Three classes of wanted level by contributions in the last year: 3, 4 or 5 stars."""
    activity = stats.contributions_last_year
    return 3 + sum(activity >= limit for limit in (1000, 2000))


def segments(percentage: float, count: int) -> int:
    filled = round(percentage / 100 * count)
    return max(1 if percentage > 0 else 0, min(count, filled))


def chamfer_points(x: float, y: float, w: float, h: float, c: float) -> str:
    """Rectangle with 45-degree cut corners (sci-fi visor)."""
    pts = [(x + c, y), (x + w - c, y), (x + w, y + c), (x + w, y + h - c),
           (x + w - c, y + h), (x + c, y + h), (x, y + h - c), (x, y + c)]
    return " ".join(f"{px:g},{py:g}" for px, py in pts)


def log_score(value: float, reference: float) -> float:
    """0..1 on a log scale where `reference` maps to 1 (values above it are capped)."""
    if value <= 0:
        return 0.0
    return min(1.0, math.log10(1 + value) / math.log10(1 + reference))


def nice_ceiling(value: int) -> int:
    """Next 'round' milestone above value: 10, 25, 50, 100, 250, 500, 1000..."""
    milestone = 10
    while milestone <= value:
        for step in (2.5, 2, 2):
            milestone = int(milestone * step)
            if milestone > value:
                break
    return milestone


ARCHETYPES = {
    "data": ("Python", "Jupyter Notebook", "R", "Julia", "MATLAB", "Scala"),
    "frontend": ("TypeScript", "JavaScript", "Vue", "Svelte", "HTML", "CSS", "SCSS", "Astro", "MDX", "Elm"),
    "backend": ("PHP", "Ruby", "SQL", "PLpgSQL", "TSQL", "Elixir", "Perl", "Clojure"),
    "systems": ("C", "C++", "Rust", "Zig", "Assembly", "Haskell", "OCaml"),
    "enterprise": ("Java", "C#", "Kotlin", "Go", "Visual Basic .NET", "F#"),
    "devops": ("Shell", "Dockerfile", "HCL", "Nix", "PowerShell", "Makefile", "Lua"),
    "mobile": ("Swift", "Dart", "Objective-C"),
}


def archetype(stats: UserStats) -> str:
    """Developer archetype from the dominant language: data, frontend, backend, systems,
    enterprise, devops, mobile or general."""
    if not stats.languages:
        return "general"
    top = stats.languages[0].name
    return next((key for key, langs in ARCHETYPES.items() if top in langs), "general")
