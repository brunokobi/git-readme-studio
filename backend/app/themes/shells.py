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
INSETS: dict[str, dict[str, float | tuple[float, float, float]]] = {
    "matrix_8bit": {"card": 20},
    "rpg": {"card": 11, "game": 8, "panel": 10, "news": 10},
    "arcade": {"card": 15},
    # the news sits in a CRT monitor: crop its whole bezel (deeper under the screen) so only the screen shows
    "scifi_hud": {"card": 9, "panel": 14, "news": (31, 27, 41)},
    "tcg_card": {"card": 16, "panel": 11, "news": 9},
    "football_manager": {"card": 14},
    "kawaii_pink": {"card": 18, "game": 7, "panel": (10, 12, 10), "news": (10, 12, 10)},  # keep each card's pink rim
    "anime": {"card": (34, 48, 48)},  # the neon bars and pillars move out to the shell
    "fluent": {"card": 1},
    "material": {"card": 1},
    "minimal": {"card": 2},
}


def insets_for(theme_id: str) -> dict[str, float | tuple[float, float, float]]:
    return {**DEFAULT_INSETS, **INSETS.get(theme_id, {})}


def _generic(theme_id: str, mode: str):
    st = style_for(theme_id, mode)
    rx = {"square": 3, "pixel": 3, "chamfer": 8}.get(st.shape, 16)

    def back(w: int, h: int) -> str:
        return (f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="{st.bg}" stroke="{st.border}" stroke-width="2"/>'
                f'<rect x="6" y="6" width="{w - 12}" height="{h - 12}" rx="{max(2, rx - 4)}" fill="none" stroke="{st.accent}" '
                'stroke-opacity=".28"/>')

    return Shell(pad=16, back=back, radius=10, sign_color=st.sub)


def _matrix(mode: str):
    """Matrix BK: the green code keeps falling in the margins between the sections too."""
    from .effects import digital_rain

    shell = _generic("matrix_8bit", mode)
    return Shell(pad=shell.pad, back=lambda w, h: shell.back(w, h) + digital_rain("shell", 3, 3, w - 6, h - 6, opacity=.3, uid="ms"),
                 radius=shell.radius, sign_color=shell.sign_color)


def _neon(mode: str):
    """Neon Sunset: a police siren. Every few seconds a red light sweeps the card from left to right, then a
    blue one the same way, faint enough to read through, while the frame's edges flash red and blue in the margins. With motion
    off nothing shows: the lights rest outside the card and the flashes are dark."""
    shell = _generic("neon_sunset", mode)
    red, blue = "#FF2D55", "#2D7BFF"
    style = ("<style>.snr,.snb{animation:6s ease-in-out infinite}.snr{animation-name:snr}.snb{animation-name:snb}"
             ".snfr,.snfb{opacity:0;animation:6s linear infinite}.snfr{animation-name:snfr}.snfb{animation-name:snfb}"
             "@keyframes snfr{0%,2%,6%,10%,100%{opacity:0}3%,5%,7%,9%{opacity:.9}}"
             "@keyframes snfb{0%,50%,52%,56%,60%,100%{opacity:0}53%,55%,57%,59%{opacity:.9}}</style>")

    def back(w: int, h: int) -> str:
        frame = shell.back(w, h)
        edge = (f'<rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="15" fill="none" stroke-width="4" '
                f'filter="url(#snglow)"')
        return (frame + '<defs><filter id="snglow" x="-5%" y="-5%" width="110%" height="110%">'
                '<feGaussianBlur stdDeviation="3"/></filter></defs>'
                f'{edge} class="snfr" stroke="{red}"/>{edge} class="snfb" stroke="{blue}"/>')

    def front(w: int, h: int) -> str:
        band = 260

        def light(cls: str, color: str) -> str:
            return (f'<g class="{cls}"><rect x="{-band - 120}" y="-60" width="{band}" height="{h + 120}" '
                    f'fill="url(#sn{cls[-1]}g)"/></g>')

        travel = w + band + 260
        keys = (f"@keyframes snr{{0%{{transform:translateX(0)}}35%,100%{{transform:translateX({travel}px)}}}}"
                f"@keyframes snb{{0%,50%{{transform:translateX(0)}}85%,100%{{transform:translateX({travel}px)}}}}")
        grad = "".join(
            f'<linearGradient id="sn{k}g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{c}" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="{c}" stop-opacity=".16"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></linearGradient>'
            for k, c in (("r", red), ("b", blue)))
        return (f"{style.replace('</style>', keys + '</style>')}<defs>{grad}"
                f'<clipPath id="snclip"><rect width="{w}" height="{h}" rx="16"/></clipPath></defs>'
                f'<g clip-path="url(#snclip)" pointer-events="none">{light("snr", red)}{light("snb", blue)}</g>')

    return Shell(pad=shell.pad, back=back, front=front, radius=shell.radius, sign_color=shell.sign_color)


def _tactical(mode: str):
    """Tactical Ops: a target lock. The four corner brackets of a gun sight close in on the card from outside,
    flash bright when they lock, hold, then open again; the tick marks in the middle of each edge blink with the
    lock. All on the frame, off the text. With motion off the sight rests locked. Under it, one gunmetal plate
    screwed down all round holds every section."""
    shell = _generic("scifi_hud", mode)
    st = style_for("scifi_hud", mode)
    arm, e = 46, 5  # bracket arm length, inset from the image edge when locked

    def front(w: int, h: int) -> str:
        def corner(x: float, y: float, sx: int, sy: int) -> str:
            d = f"M{x},{y + sy * arm} V{y} H{x + sx * arm}"
            move = f"--dx:{-sx * 14}px;--dy:{-sy * 14}px"
            return (f'<g class="tqb" style="{move}">'
                    f'<path d="{d}" fill="none" stroke="{st.accent}" stroke-width="7" stroke-opacity=".35" filter="url(#tqglow)"/>'
                    f'<path d="{d}" fill="none" stroke="{st.accent}" stroke-width="3" stroke-linecap="square"/>'
                    f'<path class="tql" d="{d}" fill="none" stroke="#FFE2BF" stroke-width="3" stroke-linecap="square"/></g>')

        ticks = "".join(f'<path class="tqt" d="{d}" stroke="{st.accent}" stroke-width="2.5"/>' for d in (
            f"M{w / 2},{e - 2} V{e + 9}", f"M{w / 2},{h - e + 2} V{h - e - 9}",
            f"M{e - 2},{h / 2} H{e + 9}", f"M{w - e + 2},{h / 2} H{w - e - 9}"))
        return ("<style>.tqb{animation:tqb 5s cubic-bezier(.3,.7,.3,1) infinite}"
                "@keyframes tqb{0%,100%{transform:translate(var(--dx),var(--dy));opacity:.35}"
                "35%,80%{transform:translate(0,0);opacity:1}}"
                ".tql{opacity:0;animation:tql 5s steps(1) infinite}.tqt{animation:tqt 5s steps(1) infinite}"
                "@keyframes tql{0%,34%,46%,100%{opacity:0}36%,40%,44%{opacity:1}38%,42%{opacity:0}}"
                "@keyframes tqt{0%,81%,100%{opacity:.25}36%,40%,44%{opacity:1}38%,42%{opacity:.2}46%,80%{opacity:1}}"
                "</style>"
                '<defs><filter id="tqglow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2.5"/></filter></defs>'
                f'<g pointer-events="none">{corner(e, e, 1, 1)}{corner(w - e, e, -1, 1)}{corner(e, h - e, 1, -1)}'
                f'{corner(w - e, h - e, -1, -1)}{ticks}</g>')

    def screw(cx: float, cy: float, turn: float) -> str:
        r = 4.6
        return (f'<circle cx="{cx:g}" cy="{cy + .8:g}" r="{r + .8}" fill="#000" fill-opacity=".45"/>'
                f'<circle cx="{cx:g}" cy="{cy:g}" r="{r}" fill="url(#tqscrew)" stroke="#090B0A"/>'
                f'<path d="M{cx - r * .62:.1f},{cy:g} H{cx + r * .62:.1f}" stroke="#090B0A" stroke-width="1.3" '
                f'transform="rotate({turn:g} {cx:g} {cy:g})"/>')

    def back(w: int, h: int) -> str:
        """One gunmetal plate under everything: brushed, bevelled, and screwed down all round, so every section
        reads as a screen set into the same panel."""
        e = 8  # screws sit in the margin, clear of the sight's brackets and of the edge ticks
        tops = [x for x in (w * .1, w * .3, w * .7, w * .9)]
        sides = [y for y in (h * k / 8 for k in range(1, 8)) if abs(y - h / 2) > 30 and 60 < y < h - 60]
        heads = ([(x, e) for x in tops] + [(x, h - e) for x in tops] + [(e, y) for y in sides] + [(w - e, y) for y in sides])
        return ('<defs><linearGradient id="tqmetal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2D3430"/>'
                '<stop offset="1" stop-color="#191D1B"/></linearGradient>'
                '<pattern id="tqbrush" width="8" height="3" patternUnits="userSpaceOnUse">'
                '<rect width="8" height="1" fill="#FFFFFF" opacity=".03"/></pattern>'
                '<linearGradient id="tqscrew" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8A948C"/>'
                '<stop offset=".5" stop-color="#4C544E"/><stop offset="1" stop-color="#1E2320"/></linearGradient></defs>'
                f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="url(#tqmetal)" stroke="#090B0A" stroke-width="2"/>'
                f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="url(#tqbrush)"/>'
                f'<rect x="3" y="3" width="{w - 6}" height="{h - 6}" rx="10" fill="none" stroke="#48514B" stroke-opacity=".8"/>'
                + "".join(screw(x, y, (i * 37) % 180) for i, (x, y) in enumerate(heads)))

    return Shell(pad=shell.pad, back=back, front=front, radius=shell.radius, sign_color=shell.sign_color)


def _anime(mode: str):
    """Anime Hero: the main card's frame wraps the whole profile. The violet neon bars, with their band of light
    sweeping along, run across the top and the bottom, and the blue tech pillars down both sides; behind every
    section black and violet smoke drifts and curls like living shadow. The cards lose their own frames."""
    from .anime import NIGHT, _neon_bar

    def smoke(w: int, h: int) -> str:
        """The portrait's smoke spread over the whole background: a violet backlight, and black puffs that keep
        boiling up, swelling and fading through a turbulence field, so they read as shadow against the light."""
        lights = "".join(
            f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{rx:.0f}" ry="{ry:.0f}" fill="url(#anlight)"/>'
            for x, y, rx, ry in ([(0, h * k / 6, 120, 170) for k in range(7)] + [(w, h * (k + .5) / 6, 120, 170) for k in range(6)]
                                 + [(w * k / 4, 0, 170, 90) for k in range(5)] + [(w * k / 4, h, 170, 90) for k in range(5)]
                                 + [(w / 2, h * (k + .5) / 4, w * .55, 120) for k in range(4)]))
        puffs = []
        n = max(40, int(h / 18))
        for i in range(n):
            k = (i * 2654435761) % 4294967296 / 4294967296
            j = (i * 40503 + 7) % 65536 / 65536
            side = i % 3
            x = (j * 50) if side == 0 else (w - j * 50) if side == 1 else 30 + j * (w - 60)
            y = 60 + k * (h - 20)
            dx = (-1 if x < w / 2 else 1) * (14 + (i % 4) * 8)
            r = 20 + (i % 4) * 6
            fill = "#000000" if i % 3 else "#07030E"
            puffs.append(f'<circle class="anp" style="--dx:{dx}px;animation-delay:-{k * 6:.2f}s;animation-duration:{5 + (i % 4) * .7:.1f}s" '
                         f'cx="{x:.0f}" cy="{y:.0f}" r="{r * 1.35:.0f}" fill="{fill}"/>')
        return lights + f'<g filter="url(#ansmoke)">{"".join(puffs)}</g>'

    def back(w: int, h: int) -> str:
        pillars = "".join(
            f'<path d="M{x},50 h{d * 10} l{d * 8},12 V{h - 62} l{-d * 8},12 h{-d * 10} Z" fill="#0C1030" stroke="#3B82F6" '
            'stroke-opacity=".55"/>'
            f'<line x1="{x + d * 7}" y1="70" x2="{x + d * 7}" y2="{h - 70}" stroke="#60A5FA" stroke-opacity=".45" stroke-width="1.5"/>'
            for x, d in ((12, 1), (w - 12, -1)))
        return ("<style>.barshine{transform-box:fill-box;transform-origin:center;animation:barshine 4.5s ease-in-out infinite}"
                "@keyframes barshine{0%,50%{transform:skewX(-20deg) translateX(0)}100%{transform:skewX(-20deg) translateX(1100px)}}"
                ".anp{transform-box:fill-box;transform-origin:center;animation:anp 6s linear infinite}"
                "@keyframes anp{0%{transform:translate(0,0) scale(.55);opacity:0}18%{opacity:.95}"
                "100%{transform:translate(var(--dx),-170px) scale(1.9);opacity:0}}</style>"
                '<defs><linearGradient id="vbar" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#6D28D9"/>'
                '<stop offset=".5" stop-color="#C026D3"/><stop offset="1" stop-color="#7C3AED"/></linearGradient>'
                '<linearGradient id="bsheen" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                '<stop offset=".5" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
                '<filter id="vglow" x="-10%" y="-200%" width="120%" height="500%"><feGaussianBlur stdDeviation="3.5" result="b"/>'
                '<feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
                '<filter id="ansmoke" x="-20%" y="-20%" width="140%" height="140%">'
                '<feTurbulence type="fractalNoise" baseFrequency="0.016 0.022" numOctaves="3" seed="4" result="n"/>'
                '<feDisplacementMap in="SourceGraphic" in2="n" scale="42" xChannelSelector="R" yChannelSelector="G" result="d"/>'
                '<feGaussianBlur in="d" stdDeviation="4.5"/></filter>'
                '<radialGradient id="anlight"><stop offset="0" stop-color="#A855F7" stop-opacity=".75"/>'
                '<stop offset=".55" stop-color="#7C3AED" stop-opacity=".4"/><stop offset="1" stop-color="#4C1D95" stop-opacity="0"/>'
                '</radialGradient>'
                '<radialGradient id="anhaze" cx=".5" cy=".5" r=".7"><stop offset="0" stop-color="#4C1D95" stop-opacity=".45"/>'
                '<stop offset="1" stop-color="#4C1D95" stop-opacity="0"/></radialGradient>'
                # the smoke stays between the bars: it fades out before the top and bottom strips, which hold
                # only the neon bars on the dark ground
                f'<linearGradient id="anfade" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{h}">'
                f'<stop offset="{44 / h:.4f}" stop-color="#fff" stop-opacity="0"/><stop offset="{76 / h:.4f}" stop-color="#fff"/>'
                f'<stop offset="{1 - 76 / h:.4f}" stop-color="#fff"/><stop offset="{1 - 44 / h:.4f}" stop-color="#fff" stop-opacity="0"/>'
                '</linearGradient>'
                f'<mask id="anmask" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">'
                f'<rect width="{w}" height="{h}" fill="url(#anfade)"/></mask></defs>'
                f'<rect width="{w}" height="{h}" rx="12" fill="{NIGHT}"/>'
                f'<g mask="url(#anmask)"><rect width="{w}" height="{h}" fill="url(#anhaze)"/>{smoke(w, h)}</g>'
                + pillars + _neon_bar(w, 22, inset=10, lines=False)
                + _neon_bar(w, h - 22, flip=True, inset=10, lines=False))  # edge to edge, closed

    return Shell(pad=44, back=back, gap=16, radius=10, sign_color="#000000")


def _football(mode: str):
    """Football Card: the frame is a pitch. Mown grass stripes and the white lines of a field: touchlines all
    round, corner arcs, the goal areas at the top and bottom, the halfway line and centre circle, which show in
    the margins and between the sections."""
    line = 'fill="none" stroke="#F8FAFC" stroke-opacity=".92" stroke-width="3"'

    def back(w: int, h: int) -> str:
        m, r = 9, 16  # touchline inset, corner arc radius
        stripes = "".join(f'<rect x="0" y="{y}" width="{w}" height="30" fill="#166534"/>' for y in range(0, h, 60))
        mid = h / 2
        box_w, box_h, small_w, small_h = 300, 96, 150, 40
        goals = "".join(
            f'<rect x="{(w - box_w) / 2}" y="{y0}" width="{box_w}" height="{box_h}" {line}/>'
            f'<rect x="{(w - small_w) / 2}" y="{y1}" width="{small_w}" height="{small_h}" {line}/>'
            for y0, y1 in ((m, m), (h - m - box_h, h - m - small_h)))
        corners = (f'<path d="M{m},{m + r} A{r},{r} 0 0 0 {m + r},{m}" {line}/>'
                   f'<path d="M{w - m - r},{m} A{r},{r} 0 0 0 {w - m},{m + r}" {line}/>'
                   f'<path d="M{m},{h - m - r} A{r},{r} 0 0 1 {m + r},{h - m}" {line}/>'
                   f'<path d="M{w - m - r},{h - m} A{r},{r} 0 0 1 {w - m},{h - m - r}" {line}/>')
        return (f'<clipPath id="pitch"><rect width="{w}" height="{h}" rx="14"/></clipPath>'
                f'<g clip-path="url(#pitch)"><rect width="{w}" height="{h}" fill="#15803D"/>{stripes}</g>'
                f'<rect x="{m}" y="{m}" width="{w - 2 * m}" height="{h - 2 * m}" rx="2" {line}/>'
                f'<line x1="{m}" y1="{mid}" x2="{w - m}" y2="{mid}" {line}/>'
                f'<circle cx="{w / 2}" cy="{mid}" r="70" {line}/><circle cx="{w / 2}" cy="{mid}" r="4" fill="#F8FAFC"/>'
                + goals + corners)

    return Shell(pad=24, back=back, radius=8, sign_color="#F0FDF4")


def _kawaii(mode: str):
    """Candy Pink: a cloud-scalloped edge like lace, polka dots on pastel pink, a stitched seam, hearts in the
    corners, a bow on top and twinkling sparkles."""
    dark = mode == "dark"
    base, scallop, dots, stitch, heart, bow = (
        ("#2A1026", "#5A2450", "#FF7DB8", "#FF7DB8", "#FF7DB8", "#FF5FA8") if dark
        else ("#FFE4EF", "#FFC2DB", "#FFFFFF", "#FF8FC2", "#FF6FAE", "#FF4F9A"))

    def heart_at(cx: float, cy: float, k: float) -> str:
        return (f'<path d="M{cx},{cy + k * .55} C{cx - k * 1.1},{cy - k * .2} {cx - k * .55},{cy - k} {cx},{cy - k * .4} '
                f'C{cx + k * .55},{cy - k} {cx + k * 1.1},{cy - k * .2} {cx},{cy + k * .55}z" fill="{heart}" class="kbeat"/>')

    def sparkle(cx: float, cy: float, k: float, delay: float) -> str:
        return (f'<path class="kt" style="animation-delay:{delay:.1f}s" d="M{cx},{cy - k} Q{cx},{cy} {cx + k},{cy} '
                f'Q{cx},{cy} {cx},{cy + k} Q{cx},{cy} {cx - k},{cy} Q{cx},{cy} {cx},{cy - k}z" fill="#FFFFFF"/>')

    def back(w: int, h: int) -> str:
        m, r, step = 9, 8, 15
        edge = []
        for x in range(m, w - m + 1, step):
            edge.append(f'<circle cx="{x}" cy="{m}" r="{r}"/><circle cx="{x}" cy="{h - m}" r="{r}"/>')
        for y in range(m, h - m + 1, step):
            edge.append(f'<circle cx="{m}" cy="{y}" r="{r}"/><circle cx="{w - m}" cy="{y}" r="{r}"/>')
        polka = "".join(f'<circle cx="{x + (9 if (y // 18) % 2 else 0)}" cy="{y}" r="2.2"/>'
                        for y in range(18, h - 10, 18) for x in range(18, w - 10, 18))
        cx = w / 2
        bow_svg = (f'<path d="M{cx},{14} C{cx - 10},{2} {cx - 30},{4} {cx - 28},{14} C{cx - 30},{24} {cx - 10},{26} {cx},{14}z" fill="{bow}"/>'
                   f'<path d="M{cx},{14} C{cx + 10},{2} {cx + 30},{4} {cx + 28},{14} C{cx + 30},{24} {cx + 10},{26} {cx},{14}z" fill="{bow}"/>'
                   f'<circle cx="{cx}" cy="14" r="5" fill="{heart}" stroke="#FFFFFF" stroke-width="1.5"/>')
        hearts = "".join(heart_at(x, y, 9) for x, y in ((17, 18), (w - 17, 18), (17, h - 15), (w - 17, h - 15)))
        twinkles = "".join(sparkle(x, y, k, d) for x, y, k, d in
                           ((w * .25, 13, 5, 0), (w * .75, 13, 5, .9), (13, h * .33, 4, .4), (w - 13, h * .5, 5, 1.3),
                            (13, h * .7, 5, 1.8), (w - 13, h * .2, 4, .6), (w * .4, h - 12, 4, 1.1), (w * .62, h - 12, 5, .2)))
        return (f"<style>.kt{{transform-box:fill-box;transform-origin:center;animation:kt 2.4s ease-in-out infinite}}"
                ".kbeat{transform-box:fill-box;transform-origin:center;animation:kbeat 1.6s ease-in-out infinite}"
                "@keyframes kbeat{0%,40%,100%{transform:scale(1)}12%{transform:scale(1.22)}24%{transform:scale(.95)}"
                "32%{transform:scale(1.12)}}"
                f"@keyframes kt{{50%{{opacity:.2;transform:scale(.5)}}}}</style>"
                f'<rect width="{w}" height="{h}" fill="none"/>'  # the frame's bounds; the scalloped lace sits inside
                f'<g fill="{scallop}">{"".join(edge)}</g>'
                f'<rect x="{m}" y="{m}" width="{w - 2 * m}" height="{h - 2 * m}" fill="{scallop}"/>'
                f'<rect x="{m + 4}" y="{m + 4}" width="{w - 2 * m - 8}" height="{h - 2 * m - 8}" rx="14" fill="{base}"/>'
                f'<g fill="{dots}" fill-opacity="{.18 if dark else .75}">{polka}</g>'
                f'<rect x="{m + 8}" y="{m + 8}" width="{w - 2 * m - 16}" height="{h - 2 * m - 16}" rx="11" fill="none" '
                f'stroke="{stitch}" stroke-width="1.6" stroke-dasharray="6 5" stroke-linecap="round"/>'
                + hearts + bow_svg + twinkles)

    def front(w: int, h: int) -> str:
        """Sakura petals falling over the whole profile, swaying and turning as they go: small and soft, so
        the text stays easy to read. With motion off they rest where they are, scattered over the image."""
        from .kawaii_pink import PETAL_D

        petal = "#FF9CC8" if dark else "#FFB3D0"
        out = []
        n = max(12, int(h / 70))
        for i in range(n):
            k = (i * 2654435761) % 4294967296 / 4294967296
            j = (i * 40503 + 11) % 65536 / 65536
            x, y = 14 + j * (w - 28), 10 + k * (h - 20)
            size = 5 + (i % 3) * 1.6
            fall = 10 + (i % 5) * 1.8
            out.append(f'<g class="kpf" style="--a:{-y - 20:.0f}px;--b:{h - y + 20:.0f}px;animation-duration:{fall:.1f}s;'
                       f'animation-delay:-{k * fall:.2f}s"><g transform="translate({x:.1f} {y:.1f})">'
                       f'<g class="kps" style="animation-delay:-{j * 3:.2f}s">'
                       f'<path d="{PETAL_D}" transform="scale({size:.1f}) rotate({i * 47 % 360})" fill="{petal}" '
                       f'fill-opacity=".85" stroke="#FFFFFF" stroke-opacity=".5" stroke-width=".08"/></g></g></g>')
        return ("<style>.kpf{animation:kpf 12s linear infinite}"
                "@keyframes kpf{from{transform:translateY(var(--a))}to{transform:translateY(var(--b))}}"
                ".kps{animation:kps 3s ease-in-out infinite alternate}"
                "@keyframes kps{from{transform:translateX(-9px) rotate(-30deg)}to{transform:translateX(9px) rotate(40deg)}}</style>"
                f'<g pointer-events="none">{"".join(out)}</g>')

    return Shell(pad=27, back=back, front=front, radius=14, sign_color="#C2185B" if not dark else "#FFB3D9")


def _rpg(mode: str):
    """Fantasy RPG: the classic blue window, with mana motes (gold and blue) drifting up through the margins and
    the gaps between the sections, and golden lightning crackling over the frame. Both stay off the text.
    With motion off the motes rest as still sparkles and the lightning is hidden."""
    pad = 16

    def motes(w: int, h: int) -> str:
        out = []
        n = max(24, int((w + h) / 32))
        for i in range(n):
            k = (i * 2654435761) % 4294967296 / 4294967296  # a steady spread, the same on every render
            j = (i * 40503 + 17) % 65536 / 65536
            side = i % 4
            if side < 2:  # the left and right margins
                x = (pad / 2 + (j - .5) * 8) if side == 0 else (w - pad / 2 + (j - .5) * 8)
                y = 30 + k * (h - 60)
            else:  # anywhere: they show in the gaps between the sections and the top and bottom margins
                x, y = 20 + j * (w - 40), 20 + k * (h - 40)
            r = 1.4 + (i % 3) * .6
            color = "#FFD86B" if i % 3 else "#8FD3FF"
            out.append(f'<circle class="rpm" cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{color}" '
                       f'style="animation-delay:-{(k * 7):.2f}s;animation-duration:{5 + j * 4:.2f}s"/>')
        return f'<g filter="url(#rpglow)">{"".join(out)}</g>'

    def back(w: int, h: int) -> str:
        return (f"<style>.rpm{{animation:rpm 6s ease-in-out infinite;opacity:.85}}"
                "@keyframes rpm{0%{opacity:0;transform:translateY(14px)}25%{opacity:.95}75%{opacity:.6}"
                "100%{opacity:0;transform:translateY(-46px)}}"
                "</style>"
                '<defs><filter id="rpglow" x="-200%" y="-200%" width="500%" height="500%">'
                '<feGaussianBlur stdDeviation="1.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
                '<filter id="rpeglow" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="3"/></filter></defs>'
                f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="9" fill="#070B22"/>'
                # the frame in the gold of the window's filigree corners: a dark outline, a polished gold band
                # with a light glint, and a thin gold inner line
                '<linearGradient id="rpgold" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="70" y2="70" spreadMethod="reflect">'
                '<stop offset="0" stop-color="#FFF0A8"/><stop offset=".45" stop-color="#E2B544"/><stop offset="1" stop-color="#8E6216"/></linearGradient>'
                f'<rect x="4" y="4" width="{w - 8}" height="{h - 8}" rx="7" fill="#101A4A" stroke="#4A3208" stroke-width="5"/>'
                f'<rect x="4" y="4" width="{w - 8}" height="{h - 8}" rx="7" fill="none" stroke="url(#rpgold)" stroke-width="3"/>'
                f'<rect x="3.2" y="3.2" width="{w - 6.4}" height="{h - 6.4}" rx="7.5" fill="none" stroke="#FFF6CF" stroke-opacity=".55" stroke-width=".7"/>'
                f'<rect x="8.5" y="8.5" width="{w - 17}" height="{h - 17}" rx="4" fill="none" stroke="#4A3208" stroke-width="2.2"/>'
                f'<rect x="8.5" y="8.5" width="{w - 17}" height="{h - 17}" rx="4" fill="none" stroke="url(#rpgold)" stroke-width="1.1"/>'
                + motes(w, h))

    def bolt(x0: float, y0: float, dx: float, dy: float, length: float, seed: int) -> str:
        """A jagged golden lightning bolt along the frame, from (x0, y0) in the direction (dx, dy)."""
        nx, ny = -dy, dx  # across the edge
        pts, steps = [], 9
        for i in range(steps + 1):
            t = length * i / steps
            off = 0 if i in (0, steps) else (((seed * 7919 + i * 104729) % 97) / 97 - .5) * 10
            pts.append(f"{x0 + dx * t + nx * off:.1f},{y0 + dy * t + ny * off:.1f}")
        mid = steps // 2  # a short fork off the middle
        mx, my = map(float, pts[mid].split(","))
        fork = f"M{mx:.1f},{my:.1f} L{mx + dx * 18 + nx * 9:.1f},{my + dy * 18 + ny * 9:.1f} L{mx + dx * 30 + nx * 4:.1f},{my + dy * 30 + ny * 4:.1f}"
        d = "M" + " L".join(pts) + " " + fork
        return (f'<g class="rpz" style="animation-duration:{4.2 + (seed % 5) * .7:.1f}s;animation-delay:-{(seed * 1.37) % 5:.2f}s">'
                f'<path d="{d}" fill="none" stroke="#FFC83D" stroke-width="7" stroke-opacity=".6" filter="url(#rpeglow)"/>'
                f'<path d="{d}" fill="none" stroke="#FFD86B" stroke-width="2.6" stroke-linejoin="bevel"/>'
                f'<path d="{d}" fill="none" stroke="#FFFBEA" stroke-width="1.1" stroke-linejoin="bevel"/></g>')

    def front(w: int, h: int) -> str:
        """Golden lightning crackling round the frame: each bolt strikes on its own beat, flickers two or three
        times and goes dark, then the next one strikes elsewhere. Hidden with motion off."""
        e = 9  # along the frame, between its two lines, so the zigzag stays inside the image
        bolts = (bolt(w * .14, e, 1, 0, 150, 1) + bolt(w * .62, e, 1, 0, 170, 2)
                 + bolt(w - e, h * .22, 0, 1, 160, 3) + bolt(w - e, h * .66, 0, 1, 150, 4)
                 + bolt(w * .78, h - e, -1, 0, 160, 5) + bolt(w * .34, h - e, -1, 0, 150, 6)
                 + bolt(e, h * .8, 0, -1, 150, 7) + bolt(e, h * .38, 0, -1, 160, 8))
        return ("<style>.rpz{opacity:0;animation:rpz 5s linear infinite}"
                "@keyframes rpz{0%,9%,100%{opacity:0}1%{opacity:1}2%{opacity:.15}3.5%{opacity:1}4.5%{opacity:.3}"
                "6%{opacity:.95}8%{opacity:.4}}</style>"
                f'<g pointer-events="none">{bolts}</g>')

    return Shell(pad=pad, back=back, front=front, radius=6, sign_color="#C9D3EE")


def _arcade(mode: str):
    def back(w: int, h: int) -> str:
        return (f'<rect width="{w}" height="{h}" rx="16" fill="#0B0E2D"/>'
                f'<rect x="5" y="5" width="{w - 10}" height="{h - 10}" rx="12" fill="none" stroke="#00E5FF" stroke-width="3"/>'
                f'<rect x="11" y="11" width="{w - 22}" height="{h - 22}" rx="8" fill="none" stroke="#FF3366" stroke-opacity=".6"/>')

    def front(w: int, h: int) -> str:
        """An old TV: fine scanlines over the whole screen and a brighter roll bar that keeps sliding down it,
        both faint enough to read through. With motion off the bar rests above the screen."""
        band = 90
        return (f"<style>.acroll{{animation:acroll 7s linear infinite}}"
                f"@keyframes acroll{{0%{{transform:translateY(0)}}100%{{transform:translateY({h + band * 2}px)}}}}</style>"
                '<defs><pattern id="acscan" width="3" height="3" patternUnits="userSpaceOnUse">'
                '<rect width="3" height="1" fill="#000" fill-opacity=".18"/></pattern>'
                '<linearGradient id="acrollg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#BFF7FF" stop-opacity="0"/>'
                '<stop offset=".82" stop-color="#BFF7FF" stop-opacity=".07"/><stop offset=".97" stop-color="#E6FDFF" stop-opacity=".16"/>'
                '<stop offset="1" stop-color="#BFF7FF" stop-opacity="0"/></linearGradient>'
                f'<clipPath id="acclip"><rect width="{w}" height="{h}" rx="16"/></clipPath></defs>'
                f'<g clip-path="url(#acclip)" pointer-events="none"><rect width="{w}" height="{h}" fill="url(#acscan)"/>'
                f'<g class="acroll"><rect y="{-band * 2}" width="{w}" height="{band}" fill="url(#acrollg)"/></g></g>')

    return Shell(pad=18, back=back, front=front, radius=8, sign_color="#7DD3FC")


def _tcg(stats: UserStats):
    from .base import REDUCED_MOTION
    from .tcg_card import STYLE, _defs, _foil_card, _sweep, rarity

    tier = rarity(stats)
    return Shell(pad=26, back=lambda w, h: f"<style>{STYLE}{REDUCED_MOTION}</style>" + _defs(tier) + _foil_card(w, h, 22, tier),
                 front=lambda w, h: _sweep(w, h, 22), radius=12, sign_color="#2A1546")


def shell_for(theme_id: str, mode: str, stats: UserStats, native_light: bool) -> tuple[Shell, dict[str, float]]:
    if theme_id == "tcg_card":
        shell = _tcg(stats)
    elif theme_id == "matrix_8bit":
        shell = _matrix(mode)
    elif theme_id == "football_manager":
        shell = _football(mode)
    elif theme_id == "neon_sunset":
        shell = _neon(mode)
    elif theme_id == "scifi_hud":
        shell = _tactical(mode)
    elif theme_id == "anime":
        shell = _anime(mode)
    elif theme_id == "kawaii_pink":
        shell = _kawaii(mode)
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
