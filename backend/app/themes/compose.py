"""One image out of several cards: the whole profile README as a single SVG.

Each card goes in as a nested ``<svg>`` (an ``<image>`` with an SVG data URI would freeze its
animations on the first frame). Cards reuse the same class names, ids and keyframe names (``.row``,
``#scan``, ``@keyframes in``...), so every card is scoped first: its classes, ids, keyframes and the
references to them get a per-card prefix, and its styles then only reach its own elements.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

from .base import esc

WIDTH = 800
GAP = 12  # space between rows and between the two half-width cards

_ROOT = re.compile(r"<svg\b[^>]*>")
_SIZE = re.compile(r'<svg[^>]*?\bwidth="(?P<w>[\d.]+)"[^>]*?\bheight="(?P<h>[\d.]+)"')
_STYLE = re.compile(r"<style>(.*?)</style>", re.S)
_CLASS_ATTR = re.compile(r'\bclass="([^"]*)"')
_ID_ATTR = re.compile(r'\bid="([^"]*)"')
_KEYFRAMES = re.compile(r"@keyframes\s+([A-Za-z_][\w-]*)")
_CSS_CLASS = re.compile(r"(?<![\w-])\.([A-Za-z_][\w-]*)")
_ANIMATION = re.compile(r"(animation(?:-name)?\s*:\s*)([^;}\"]+)")
_TITLE = re.compile(r"<title\b[^>]*>.*?</title>|<desc\b[^>]*>.*?</desc>", re.S)


def size(svg: str) -> tuple[float, float]:
    match = _SIZE.search(svg)
    return (float(match.group("w")), float(match.group("h"))) if match else (WIDTH, 200.0)


def scope(svg: str, prefix: str) -> str:
    """Prefix the card's classes, ids and keyframes so it can sit next to other cards in one document."""
    ids = set(_ID_ATTR.findall(svg))
    styles = " ".join(_STYLE.findall(svg))
    frames = set(_KEYFRAMES.findall(styles))

    def rename_animation(match: re.Match) -> str:
        names = re.sub(r"[A-Za-z_][\w-]*", lambda m: prefix + m.group(0) if m.group(0) in frames else m.group(0), match.group(2))
        return match.group(1) + names

    def css(text: str) -> str:
        text = _KEYFRAMES.sub(lambda m: f"@keyframes {prefix}{m.group(1)}", text)
        text = _ANIMATION.sub(rename_animation, text)
        text = _CSS_CLASS.sub(lambda m: f".{prefix}{m.group(1)}", text)
        for name in ids:
            text = re.sub(rf"#{re.escape(name)}(?![\w-])", f"#{prefix}{name}", text)
        return text

    svg = _STYLE.sub(lambda m: f"<style>{css(m.group(1))}</style>", svg)
    svg = _CLASS_ATTR.sub(lambda m: 'class="' + " ".join(prefix + c for c in m.group(1).split()) + '"', svg)
    svg = _ID_ATTR.sub(lambda m: f'id="{prefix}{m.group(1)}"', svg)
    for name in ids:
        svg = svg.replace(f"url(#{name})", f"url(#{prefix}{name})")
        svg = svg.replace(f'href="#{name}"', f'href="#{prefix}{name}"')
    # inline style="animation:..." (a few cards set the duration or name per element)
    svg = re.sub(r'style="([^"]*)"', lambda m: f'style="{_ANIMATION.sub(rename_animation, m.group(1))}"', svg)
    return svg


@dataclass(frozen=True)
class Shell:
    """One frame around every card, for themes where the whole profile should read as a single card: each card
    is then cropped by its ``inset`` (its own border goes) and sits inside as a rounded section."""
    pad: float  # from the image edge to the sections
    back: Callable[[int, int], str]  # drawn under the sections (width, height)
    front: Callable[[int, int], str] = lambda w, h: ""  # drawn over them (a light sweep, say)
    gap: float = 10
    radius: float = 12
    sign_color: str = "#8B949E"  # the studio's address, written once on the frame


Inset = float | tuple[float, float, float]  # the same all round, or (sides, top, bottom)
Card = str | tuple[str, Inset]  # an SVG, or (SVG, inset to crop when it sits inside a shell)


def _sides(inset: Inset) -> tuple[float, float, float]:
    return (inset, inset, inset) if isinstance(inset, (int, float)) else inset


def _crop(card: Card, shell: Shell | None) -> tuple[str, Inset, float, float]:
    svg, inset = (card, 0.0) if isinstance(card, str) else card
    if shell is None:
        inset = 0.0
    side, top, bottom = _sides(inset)
    w, h = size(svg)
    return svg, inset, w - 2 * side, h - top - bottom


def _nest(svg: str, prefix: str, x: float, y: float, w: float, h: float, inset: Inset = 0, radius: float = 0) -> str:
    width, height = size(svg)
    inner = _TITLE.sub("", scope(svg, prefix), count=2)
    side, top, bottom = _sides(inset)
    box = f"{side:g} {top:g} {width - 2 * side:g} {height - top - bottom:g}"
    root = f'<svg x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" viewBox="{box}">'
    nested = _ROOT.sub(lambda m: root, inner, count=1)
    if not radius:
        return nested
    return (f'<clipPath id="{prefix}k"><rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{radius:g}"/></clipPath>'
            f'<g clip-path="url(#{prefix}k)">{nested}</g>')


def compose(rows: list[list[Card]], title: str, desc: str = "", shell: Shell | None = None) -> str:
    """Stack the rows top to bottom; a row with two cards shows them side by side at half width."""
    pad = shell.pad if shell else 0
    gap = shell.gap if shell else GAP
    radius = shell.radius if shell else 0
    inner = WIDTH - 2 * pad
    parts: list[str] = []
    y = float(pad)
    n = 0
    for row in rows:
        cards = [_crop(card, shell) for card in row if card]
        if not cards:
            continue
        slot = inner if len(cards) == 1 else (inner - gap) / 2
        heights = []
        for i, (svg, inset, w, h) in enumerate(cards[:2]):
            scaled = h * slot / w
            heights.append(scaled)
            parts.append(_nest(svg, f"c{n}", pad + i * (slot + gap), y, slot, scaled, inset, radius))
            n += 1
        y += max(heights) + gap
    height = max(1, round(y - gap + pad))
    back = shell.back(WIDTH, height) if shell else ""
    front = shell.front(WIDTH, height) if shell else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" '
            f'role="img" aria-labelledby="t d"><title id="t">{esc(title)}</title><desc id="d">{esc(desc or title)}</desc>'
            f'{back}{"".join(parts)}{front}</svg>')
