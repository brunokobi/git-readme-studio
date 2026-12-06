"""Effects shared by every theme, applied to the finished SVG.

count_up: numbers that stand alone in a <text> (4,821 · 1.3k · 41.2% · $2,959,000 · 0086000 · 17d) count up
from zero when the image loads. Pure CSS: a few hidden copies of the text with intermediate values are shown
one after another, then the real value stays. With reduced motion (animation:none) only the real value shows.

auto_light: a light version of a theme drawn for dark backgrounds. Every colour keeps its hue and has its
lightness flipped: near-black backgrounds turn near-white, light text turns dark, and vivid accents are
darkened so they stay readable on white.
"""

import colorsys
import re

# --------------------------------------------------------------------------- count up

FRACTIONS = (0.12, 0.3, 0.5, 0.7, 0.86)  # values shown before the real one, eased towards the end
DURATION = 1.4
DELAY = 0.15

_TEXT = re.compile(r"<text(?P<attrs>[^>]*)>(?P<val>[^<]{1,14})</text>")
_NUMBER = re.compile(r"^(?P<pre>[$]?)(?P<num>\d{1,3}(?:,\d{3})+|\d+)(?P<dec>\.\d+)?(?P<suf>[kKMB%d]?)$")
_OWN_OPACITY = re.compile(r"(?<![-\w])opacity=")


def _frames_css() -> str:
    slots = len(FRACTIONS) + 1
    css = []
    for i in range(slots):
        start, end = i / slots * 80, (i + 1) / slots * 80
        if i < slots - 1:
            frames = f"0%{{opacity:0}}{start:.1f}%{{opacity:1}}{end:.1f}%{{opacity:0}}100%{{opacity:0}}"
        else:
            frames = f"0%{{opacity:0}}{start:.1f}%{{opacity:1}}100%{{opacity:1}}"
        css.append(f".cu{i}{{animation:cu{i} {DURATION}s step-end {DELAY}s both}}@keyframes cu{i}{{{frames}}}")
    return "".join(css)


COUNT_CSS = _frames_css()


def _format(m: re.Match, value: float) -> str:
    num, dec, suf, pre = m["num"], m["dec"] or "", m["suf"], m["pre"]
    decimals = len(dec) - 1 if dec else 0
    if decimals:
        text = f"{value:.{decimals}f}"
    else:
        text = f"{int(value):,}" if "," in num else str(int(value))
    if num.startswith("0") and len(num) > 1:  # zero-padded scores keep their width
        text = text.zfill(len(num))
    return f"{pre}{text}{suf}"


def _count_text(m: re.Match) -> str:
    attrs, val = m["attrs"], m["val"]
    n = _NUMBER.match(val)
    if not n or "xml:space" in attrs or " id=" in attrs or _OWN_OPACITY.search(attrs):
        return m[0]
    target = float(n["num"].replace(",", "") + (n["dec"] or ""))
    if target < 10:
        return m[0]

    def with_class(cls: str) -> str:
        if 'class="' in attrs:
            return attrs.replace('class="', f'class="cu{cls} ', 1)
        return f'{attrs} class="cu{cls}"'

    copies = [f'<text{with_class(str(i))} opacity="0" aria-hidden="true">{_format(n, target * f)}</text>'
              for i, f in enumerate(FRACTIONS)]
    return "".join(copies) + f"<text{with_class(str(len(FRACTIONS)))}>{val}</text>"


def count_up(body: str) -> tuple[str, str]:
    """(body with counting numbers, CSS to add); the CSS is empty when no number qualified."""
    out = _TEXT.sub(_count_text, body)
    return out, (COUNT_CSS if out != body else "")


# --------------------------------------------------------------------------- light mode

_HEX = re.compile(r"(?<!url\()(?<!href=\")(?<!href=')#(?P<hex>[0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-zA-Z_-])")


def light_color(hex_value: str) -> str:
    if len(hex_value) == 3:
        hex_value = "".join(c * 2 for c in hex_value)
    r, g, b = (int(hex_value[i:i + 2], 16) / 255 for i in (0, 2, 4))
    h, lum, sat = colorsys.rgb_to_hls(r, g, b)
    if sat < 0.25 or lum < 0.35:
        # backgrounds, panels and neutral text: mirror the lightness (keep a faint tint)
        lum = 0.97 - 0.9 * lum
        if lum > 0.8:
            sat *= 0.7
    elif lum > 0.75:
        lum = 0.24  # pastel text on dark -> deep tinted text
    else:
        lum = min(lum, 0.38)  # vivid accents: darker, so they read on white
    r, g, b = colorsys.hls_to_rgb(h, max(0.0, min(1.0, lum)), max(0.0, min(1.0, sat)))
    return "#{:02X}{:02X}{:02X}".format(round(r * 255), round(g * 255), round(b * 255))


def auto_light(svg: str, overrides: dict[str, str] | None = None) -> str:
    """Light version of a dark SVG. `overrides` maps upper-case #RRGGBB colours to hand-picked light ones."""
    overrides = {k.upper(): v for k, v in (overrides or {}).items()}

    def swap(m: re.Match) -> str:
        raw = m["hex"]
        full = ("#" + "".join(c * 2 for c in raw) if len(raw) == 3 else "#" + raw).upper()
        return overrides.get(full) or light_color(raw)

    return _HEX.sub(swap, svg)
