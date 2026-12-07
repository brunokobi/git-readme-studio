"""One image out of several cards: the whole profile README as a single SVG.

Each card goes in as a nested ``<svg>`` (an ``<image>`` with an SVG data URI would freeze its
animations on the first frame). Cards reuse the same class names, ids and keyframe names (``.row``,
``#scan``, ``@keyframes in``...), so every card is scoped first: its classes, ids, keyframes and the
references to them get a per-card prefix, and its styles then only reach its own elements.
"""

from __future__ import annotations

import re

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


def _nest(svg: str, prefix: str, x: float, y: float, w: float, h: float) -> str:
    width, height = size(svg)
    inner = _TITLE.sub("", scope(svg, prefix), count=2)
    root = f'<svg x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" viewBox="0 0 {width:g} {height:g}">'
    return _ROOT.sub(lambda m: root, inner, count=1)


def compose(rows: list[list[str]], title: str, desc: str = "") -> str:
    """Stack the rows top to bottom; a row with two cards shows them side by side at half width."""
    parts: list[str] = []
    y = 0.0
    n = 0
    for row in rows:
        cards = [svg for svg in row if svg]
        if not cards:
            continue
        if len(cards) == 1:
            w, h = size(cards[0])
            scaled = h * WIDTH / w
            parts.append(_nest(cards[0], f"c{n}", 0, y, WIDTH, scaled))
            n += 1
            y += scaled + GAP
            continue
        half = (WIDTH - GAP) / 2
        heights = []
        for i, svg in enumerate(cards[:2]):
            w, h = size(svg)
            scaled = h * half / w
            heights.append(scaled)
            parts.append(_nest(svg, f"c{n}", i * (half + GAP), y, half, scaled))
            n += 1
        y += max(heights) + GAP
    height = max(1, round(y - GAP))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}" '
            f'role="img" aria-labelledby="t d"><title id="t">{esc(title)}</title><desc id="d">{esc(desc or title)}</desc>'
            f'{"".join(parts)}</svg>')
