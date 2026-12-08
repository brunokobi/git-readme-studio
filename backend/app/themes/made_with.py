"""The "made with Git README Studio BK" plaque under every profile, drawn as an object of the theme so it
matches the profile's frame: a gold filigree plate for Fantasy RPG, a screwed metal tag for Tactical Ops, a
pitch-lined plate for Football Card, a satin ribbon for Candy Pink, a closed neon bar for Anime Hero, a foil
set strip for War Cards, an INSERT COIN plate for Arcade, a terminal line for Matrix BK, a neon sign with a
siren sweep for Neon Sunset and a clean button for Fluent, Material and Minimal.

Every plaque is 40px tall (the snippets show it at that height), carries the studio's icon, the localised
"made with" and the studio's name, and keeps any motion light; with reduced motion it simply rests."""

from __future__ import annotations

from dataclasses import dataclass, field

from ..i18n import pick
from .base import MONO, esc, svg_document

H = 40


@dataclass
class Plaque:
    left: float  # where the icon starts
    right: float  # room after the text
    made: str  # colour of the "made with" line
    name: str  # colour of the studio's name
    icon: str  # colour of the icon strokes
    back: object = None  # (w) -> SVG under the text
    front: object = None  # (w) -> SVG over the text
    css: str = ""
    upper: bool = False
    font: str = ""
    divider: str = ""  # colour of the line between icon and text ("" = none)
    extra_w: float = 0
    one_line: bool = False  # Matrix: a single terminal line
    shadow: str = ""  # text shadow colour (a 1px offset copy)
    defs: list[str] = field(default_factory=list)


def _screw(cx: float, cy: float, r: float = 3.6) -> str:
    return (f'<circle cx="{cx:g}" cy="{cy:g}" r="{r}" fill="url(#mscrew)" stroke="#090B0A"/>'
            f'<path d="M{cx - r * .6:.1f},{cy + r * .3:.1f} L{cx + r * .6:.1f},{cy - r * .3:.1f}" stroke="#090B0A" stroke-width="1.1"/>')


def _sweep(w: float, color: str = "#FFFFFF", opacity: float = .45, cls: str = "msw", clip: str = "mclip") -> str:
    return (f'<defs><linearGradient id="{cls}g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{color}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{color}" stop-opacity="{opacity}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/>'
            f'</linearGradient></defs><g clip-path="url(#{clip})"><rect class="{cls}" x="-80" y="-10" width="60" height="{H + 20}" '
            f'fill="url(#{cls}g)" transform="skewX(-20)"/></g>')


SWEEP_CSS = (".msw{animation:msw 5s ease-in-out infinite}"
             "@keyframes msw{0%,55%{transform:skewX(-20deg) translateX(0)}100%{transform:skewX(-20deg) translateX(560px)}}")


def _plaque(theme_id: str, mode: str, st) -> Plaque:  # noqa: C901 - one small drawing per theme
    light = mode == "light"
    if theme_id == "matrix_8bit":
        def back(w):
            return (f'<rect x="1" y="1" width="{w - 2}" height="{H - 2}" rx="4" fill="#020A04" stroke="#00FF41" stroke-opacity=".7"/>'
                    '<defs><pattern id="mscan" width="3" height="3" patternUnits="userSpaceOnUse">'
                    '<rect width="3" height="1" fill="#00FF41" fill-opacity=".07"/></pattern></defs>'
                    f'<rect x="1" y="1" width="{w - 2}" height="{H - 2}" rx="4" fill="url(#mscan)"/>')

        return Plaque(left=10, right=22, made="#7CFC9A", name="#00FF41", icon="#00FF41", back=back, one_line=True, font=MONO,
                      css=".mcur{animation:mcur 1s steps(1) infinite}@keyframes mcur{50%{opacity:0}}")

    if theme_id == "neon_sunset":
        def back(w):
            return (f'<clipPath id="mclip"><rect x="2" y="2" width="{w - 4}" height="{H - 4}" rx="{(H - 4) / 2}"/></clipPath>'
                    f'<rect x="2" y="2" width="{w - 4}" height="{H - 4}" rx="{(H - 4) / 2}" fill="#1A0B2E" stroke="#FF2A85" stroke-width="2"/>'
                    f'<rect x="5" y="5" width="{w - 10}" height="{H - 10}" rx="{(H - 10) / 2}" fill="none" stroke="#00F5D4" stroke-opacity=".55"/>')

        def front(w):
            band = "".join(
                f'<rect class="{c}" x="-70" y="0" width="50" height="{H}" fill="url(#{c}g)"/>' for c in ("msr", "msb"))
            grads = "".join(
                f'<linearGradient id="{c}g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{col}" stop-opacity="0"/>'
                f'<stop offset=".5" stop-color="{col}" stop-opacity=".35"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>'
                for c, col in (("msr", "#FF2D55"), ("msb", "#2D7BFF")))
            return f'<defs>{grads}</defs><g clip-path="url(#mclip)">{band}</g>'

        return Plaque(left=14, right=18, made="#00F5D4", name="#FFFFFF", icon="#00F5D4", back=back, front=front, font=st.font,
                      divider="#FF2A85",
                      css=(".msr,.msb{animation:6s ease-in-out infinite}.msr{animation-name:msr}.msb{animation-name:msb}"
                           "@keyframes msr{0%{transform:translateX(0)}35%,100%{transform:translateX(560px)}}"
                           "@keyframes msb{0%,50%{transform:translateX(0)}85%,100%{transform:translateX(560px)}}"))

    if theme_id == "rpg":
        def back(w):
            gem = "".join(f'<circle cx="{x}" cy="{H / 2}" r="5.2" fill="url(#mgold)" stroke="#4A3208"/>'
                          f'<circle class="mgem" cx="{x}" cy="{H / 2}" r="2.8" fill="#C0392B" stroke="#5A0F0F" stroke-width=".6"/>'
                          f'<circle cx="{x - .8}" cy="{H / 2 - .8}" r=".8" fill="#FFF" fill-opacity=".8"/>' for x in (11, w - 11))
            return ('<defs><linearGradient id="mgold" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="40" y2="40" spreadMethod="reflect">'
                    '<stop offset="0" stop-color="#FFF0A8"/><stop offset=".45" stop-color="#E2B544"/><stop offset="1" stop-color="#8E6216"/>'
                    '</linearGradient><linearGradient id="mnavy" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1B3283"/>'
                    '<stop offset="1" stop-color="#0E1B55"/></linearGradient></defs>'
                    f'<rect x="2" y="2" width="{w - 4}" height="{H - 4}" rx="6" fill="url(#mnavy)" stroke="#4A3208" stroke-width="4"/>'
                    f'<rect x="2" y="2" width="{w - 4}" height="{H - 4}" rx="6" fill="none" stroke="url(#mgold)" stroke-width="2.4"/>'
                    f'<rect x="6.5" y="6.5" width="{w - 13}" height="{H - 13}" rx="3" fill="none" stroke="url(#mgold)" stroke-width=".8"/>'
                    + gem)

        return Plaque(left=22, right=24, made="#EAC45C", name="#FFFFFF", icon="#EAC45C", back=back, font=st.font, divider="#EAC45C",
                      css=".mgem{animation:mgem 2.6s ease-in-out infinite}@keyframes mgem{50%{fill:#FF5A4A}}")

    if theme_id == "arcade":
        def back(w):
            return ('<defs><pattern id="mscan" width="3" height="3" patternUnits="userSpaceOnUse">'
                    '<rect width="3" height="1" fill="#000" fill-opacity=".25"/></pattern>'
                    '<linearGradient id="mroll" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#BFF7FF" stop-opacity="0"/>'
                    '<stop offset="1" stop-color="#BFF7FF" stop-opacity=".18"/></linearGradient></defs>'
                    f'<clipPath id="mclip"><rect x="2" y="2" width="{w - 4}" height="{H - 4}" rx="6"/></clipPath>'
                    f'<rect x="2" y="2" width="{w - 4}" height="{H - 4}" rx="6" fill="#0B0E2D" stroke="#00E5FF" stroke-width="2.5"/>'
                    f'<rect x="6" y="6" width="{w - 12}" height="{H - 12}" rx="3" fill="none" stroke="#FF3366" stroke-opacity=".7"/>')

        def front(w):
            return (f'<g clip-path="url(#mclip)"><rect width="{w}" height="{H}" fill="url(#mscan)"/>'
                    f'<rect class="mroll" x="0" y="-16" width="{w}" height="14" fill="url(#mroll)"/></g>')

        return Plaque(left=14, right=18, made="#FF3366", name="#FFE14D", icon="#FFE14D", back=back, front=front, upper=True, font=MONO,
                      divider="#00E5FF", shadow="#7A1030",
                      css=".mroll{animation:mroll 3.5s linear infinite}@keyframes mroll{to{transform:translateY(58px)}}")

    if theme_id == "scifi_hud":
        def back(w):
            return ('<defs><linearGradient id="mmetal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3A423D"/>'
                    '<stop offset="1" stop-color="#1A1E1C"/></linearGradient>'
                    '<pattern id="mbrush" width="8" height="2" patternUnits="userSpaceOnUse"><rect width="8" height="1" fill="#FFF" opacity=".04"/></pattern>'
                    '<linearGradient id="mscrew" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8A948C"/>'
                    '<stop offset="1" stop-color="#1E2320"/></linearGradient></defs>'
                    f'<rect x="1" y="1" width="{w - 2}" height="{H - 2}" rx="5" fill="url(#mmetal)" stroke="#090B0A" stroke-width="2"/>'
                    f'<rect x="1" y="1" width="{w - 2}" height="{H - 2}" rx="5" fill="url(#mbrush)"/>'
                    f'<path d="M4,3 H{w - 4}" stroke="#5A635C" stroke-opacity=".8"/>'
                    + _screw(10, H / 2) + _screw(w - 10, H / 2)
                    + f'<circle class="mled" cx="{w - 22}" cy="10" r="2" fill="#4ADE80"/>')

        return Plaque(left=20, right=30, made="#A99F8A", name="#F28C28", icon="#F28C28", back=back, upper=True, font=MONO,
                      divider="#5A635C", css=".mled{animation:mled 1.4s steps(1) infinite}@keyframes mled{50%{opacity:.2}}")

    if theme_id == "tcg_card":
        def back(w):
            return ('<defs><linearGradient id="mfoil" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F9D976"/>'
                    '<stop offset=".25" stop-color="#F59E0B"/><stop offset=".5" stop-color="#A855F7"/><stop offset=".75" stop-color="#38BDF8"/>'
                    '<stop offset="1" stop-color="#F9D976"/></linearGradient></defs>'
                    f'<clipPath id="mclip"><rect x="2" y="2" width="{w - 4}" height="{H - 4}" rx="7"/></clipPath>'
                    f'<rect x="2" y="2" width="{w - 4}" height="{H - 4}" rx="7" fill="url(#mfoil)"/>'
                    f'<rect x="5" y="5" width="{w - 10}" height="{H - 10}" rx="5" fill="#12141C"/>'
                    f'<path d="M{w - 16},{H / 2 - 6} l1.8,4 4.2,.4 -3.2,2.8 1,4.2 -3.8,-2.2 -3.8,2.2 1,-4.2 -3.2,-2.8 4.2,-.4z" fill="url(#mfoil)"/>')

        return Plaque(left=12, right=30, made="#C4B5FD", name="#F1F5F9", icon="#F59E0B", back=back, front=lambda w: _sweep(w, opacity=.35),
                      font=st.font, divider="#F59E0B", css=SWEEP_CSS)

    if theme_id == "anime":
        def shape(w, i):
            c = 10 - i
            return (f"M{c + i},{i} H{w - c - i} L{w - i},{H / 2} L{w - c - i},{H - i} H{c + i} L{i},{H / 2} Z")

        def back(w):
            return ('<defs><linearGradient id="mvbar" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#6D28D9"/>'
                    '<stop offset=".5" stop-color="#C026D3"/><stop offset="1" stop-color="#7C3AED"/></linearGradient>'
                    '<filter id="mglow" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="2.2" result="b"/>'
                    '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'
                    f'<clipPath id="mclip"><path d="{shape(w, 1)}"/></clipPath>'
                    f'<path d="{shape(w, 1)}" fill="url(#mvbar)" filter="url(#mglow)"/>'
                    f'<path d="{shape(w, 1)}" fill="none" stroke="#000" stroke-width="1"/>'
                    f'<path d="{shape(w, 5)}" fill="#03060F" stroke="#000" stroke-width="1"/>')

        return Plaque(left=16, right=18, made="#C084FC", name="#FFFFFF", icon="#BAE6FD", back=back, font=st.font, divider="#A855F7",
                      front=lambda w: _sweep(w, opacity=.4), css=SWEEP_CSS)

    if theme_id == "football_manager":
        def back(w):
            stripes = "".join(f'<rect x="{x}" y="0" width="16" height="{H}" fill="#2E8B47"/>' for x in range(0, int(w), 32))
            return (f'<clipPath id="mclip"><rect x="1" y="1" width="{w - 2}" height="{H - 2}" rx="5"/></clipPath>'
                    f'<g clip-path="url(#mclip)"><rect width="{w}" height="{H}" fill="#277A3E"/>{stripes}</g>'
                    f'<rect x="4" y="4" width="{w - 8}" height="{H - 8}" rx="2" fill="none" stroke="#F8FAFC" stroke-width="1.6"/>'
                    f'<path d="M{w - 34},4 V{H - 4}" stroke="#F8FAFC" stroke-width="1.2" stroke-opacity=".8"/>'
                    f'<circle cx="{w - 34}" cy="{H / 2}" r="7" fill="none" stroke="#F8FAFC" stroke-width="1.2" stroke-opacity=".8"/>'
                    f'<rect x="{w - 12}" y="{H / 2 - 7}" width="8" height="14" fill="none" stroke="#F8FAFC" stroke-width="1.2" stroke-opacity=".8"/>'
                    f'<rect x="1" y="1" width="{w - 2}" height="{H - 2}" rx="5" fill="none" stroke="#14532D" stroke-width="2"/>')

        return Plaque(left=12, right=48, made="#FDE047", name="#FFFFFF", icon="#FFFFFF", back=back, upper=True, font=st.font,
                      divider="#F8FAFC", shadow="#14532D")

    if theme_id == "kawaii_pink":
        rib, edge, ink, sub = (("#FF7DB8", "#FFB3D9", "#3A0F2C", "#5A1440") if not light
                               else ("#FF8FC2", "#FFC2DB", "#FFFFFF", "#FFF0F6"))

        def back(w):
            scallops = "".join(f'<circle cx="{x}" cy="{y}" r="3.2"/>' for x in range(14, int(w) - 12, 7) for y in (5, H - 5))
            tails = (f'<path d="M14,8 H1 L7,{H / 2} L1,{H - 8} H14 Z" fill="{edge}"/>'
                     f'<path d="M{w - 14},8 H{w - 1} L{w - 7},{H / 2} L{w - 1},{H - 8} H{w - 14} Z" fill="{edge}"/>')
            bow = (f'<g transform="translate(19 {H / 2})"><path d="M0,0 C-4,-6 -9,-6 -9,0 C-9,6 -4,6 0,0 C4,-6 9,-6 9,0 C9,6 4,6 0,0z" '
                   f'fill="#FF4F9A" stroke="#FFF" stroke-width=".8"/><circle r="2.2" fill="#FFF"/></g>')
            dots = "".join(f'<circle cx="{x}" cy="{y}" r="1.1" fill="#FFF" fill-opacity=".55"/>'
                           for x in range(36, int(w) - 16, 14) for y in (13, H - 13))
            return (tails + f'<g fill="{edge}">{scallops}</g>'
                    f'<rect x="12" y="5" width="{w - 24}" height="{H - 10}" rx="4" fill="{rib}"/>'
                    f'<rect x="15" y="8" width="{w - 30}" height="{H - 16}" rx="3" fill="none" stroke="#FFF" stroke-opacity=".8" '
                    'stroke-dasharray="3 2.5"/>' + dots + bow)

        return Plaque(left=33, right=20, made=sub, name=ink, icon=ink, back=back, font=st.font,
                      front=lambda w: (f'<path class="mtw" d="M{w - 22},9 q0,3 3,3 q-3,0 -3,3 q0,-3 -3,-3 q3,0 3,-3z" fill="#FFF"/>'),
                      css=(".mtw{transform-box:fill-box;transform-origin:center;animation:mtw 2s ease-in-out infinite}"
                           "@keyframes mtw{50%{opacity:.2;transform:scale(.5)}}"))

    # Fluent, Material, Minimal: a clean button in each system's own look
    if theme_id == "fluent":
        def back(w):
            return (f'<rect x="1" y="2" width="{w - 2}" height="{H - 3}" rx="8" fill="#000" fill-opacity=".08"/>'
                    f'<rect x="1" y="1" width="{w - 2}" height="{H - 3}" rx="8" fill="{st.bg}" stroke="{st.border}"/>'
                    f'<rect x="1" y="10" width="3" height="{H - 22}" rx="1.5" fill="{st.accent}"/>')

        return Plaque(left=12, right=16, made=st.sub, name=st.text, icon=st.accent, back=back, font=st.font)
    if theme_id == "material":
        def back(w):
            tone = "#E8F0FE" if light else "#1E2A3C"
            return (f'<rect x="1" y="2.5" width="{w - 2}" height="{H - 4}" rx="{(H - 4) / 2}" fill="#000" fill-opacity=".18"/>'
                    f'<rect x="1" y="1" width="{w - 2}" height="{H - 4}" rx="{(H - 4) / 2}" fill="{tone}"/>')

        return Plaque(left=14, right=20, made=st.sub, name=st.accent if light else "#D2E3FC", icon=st.accent, back=back, font=st.font)

    def back(w):  # minimal
        return f'<rect x=".5" y=".5" width="{w - 1}" height="{H - 1}" rx="6" fill="{st.bg}" stroke="{st.text}" stroke-opacity=".75"/>'

    return Plaque(left=12, right=16, made=st.sub, name=st.text, icon=st.text, back=back, font=st.font, divider=st.border)


def render(theme_id: str, mode: str, lang: str, made: str, name: str, icon_svg: str, text_width, style_for) -> str:
    st = style_for(theme_id, mode)
    p = _plaque(theme_id, mode, st)
    mono = p.font == MONO
    top = made.upper() if p.upper else made
    font = esc(p.font or st.font)
    icon = icon_svg.replace('"S"', f'"{p.icon}"').replace('"B"', '"none"')
    ix = p.left
    if p.one_line:
        line = f"> {made} {name}"
        tw = text_width(line, 12, mono)
        w = round(ix + 24 + tw + p.right)
        tx = ix + 24
        body = (f'<g transform="translate({ix} 11) scale(1.1)">{icon}</g>'
                f'<text x="{tx}" y="25" font-family="{font}" font-size="12" font-weight="700" fill="{p.name}">'
                f'<tspan fill="{p.made}">&gt; {esc(made)}</tspan> {esc(name)}</text>'
                f'<rect class="mcur" x="{tx + tw + 3:.1f}" y="15" width="7" height="12" fill="{p.name}"/>')
    else:
        tw = max(text_width(top, 9.5, mono) * (1.12 if p.upper else 1), text_width(name, 12.5, mono)) + 10
        tx = ix + 30
        w = round(tx + tw + p.right + p.extra_w)
        shadow = ""
        if p.shadow:
            shadow = (f'<text x="{tx + 1}" y="32" font-family="{font}" font-size="12.5" font-weight="700" fill="{p.shadow}">'
                      f'{esc(name)}</text>')
        body = (f'<g transform="translate({ix} 10) scale(1.25)">{icon}</g>'
                + (f'<line x1="{ix + 24}" y1="10" x2="{ix + 24}" y2="{H - 10}" stroke="{p.divider}" stroke-opacity=".6"/>' if p.divider else "")
                + f'<text x="{tx}" y="17" font-family="{font}" font-size="9.5" font-weight="700" fill="{p.made}"'
                + (' letter-spacing="1"' if p.upper else "") + f">{esc(top)}</text>"
                + shadow
                + f'<text x="{tx}" y="31" font-family="{font}" font-size="12.5" font-weight="700" fill="{p.name}">{esc(name)}</text>')
    parts = [p.back(w) if p.back else "", body, p.front(w) if p.front else ""]
    return svg_document(w, H, "".join(parts), style=p.css, title=f"{made} {name}")
