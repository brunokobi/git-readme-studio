"""Anime hero card: the trading-card layout redrawn as an anime title screen.

Neon cyan frame with a violet aura, speed lines, drifting embers, purple flame wisps, katakana tags and
an original hooded-hero silhouette with glowing eyes when there is no avatar. Every text comes from the
trading card's table (tcg_card.TEXT), so the six studio languages work the same way.
"""

from ..i18n import fit as fit_units
from ..i18n import pick
from ..models import UserStats
from .base import SANS, RenderOptions, archetype, esc, fmt_compact, log_score, svg_document
import math

from .tcg_card import (
    NO_SPACING, SERIF, TEXT, TcgCardTheme, _bolt, _fit, _full_defs, _ls, _set_line, _text_px, rarity,
)
from .tcg_card import _section as _tcg_section

CYAN = "#22D3EE"
VIOLET = "#A855F7"
INK = "#E0F2FE"
DIM = "#7DA2C9"
NIGHT = "#070B1E"
PANEL = "#0B1230"

STYLE = (
    f".s{{font-family:{SANS}}}.r{{font-family:{SERIF}}}.ink{{fill:{INK}}}.dim{{fill:{DIM}}}"
    ".grow{transform-box:fill-box;transform-origin:left;animation:grow 1s ease-out both}"
    "@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
    ".deal{animation:deal .5s ease-out both}@keyframes deal{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}"
    ".ember{animation:ember 5s linear infinite both}"
    "@keyframes ember{0%{opacity:0;transform:translateY(0)}15%{opacity:1}100%{opacity:0;transform:translateY(-90px)}}"
    ".flick{transform-box:fill-box;transform-origin:bottom;animation:flick 2.2s ease-in-out infinite alternate both}"
    "@keyframes flick{from{transform:scaleY(1) skewX(0)}to{transform:scaleY(1.08) skewX(-4deg)}}"
    ".glow{animation:glow 2.6s ease-in-out infinite alternate both}@keyframes glow{from{opacity:1}to{opacity:.55}}"
    ".rise{animation:rise 4s ease-in-out infinite alternate both}@keyframes rise{to{transform:translateY(-5px);opacity:.8}}"
    ".orb{transform-box:fill-box;transform-origin:center;animation:orb 2.4s ease-in-out infinite}"
    "@keyframes orb{50%{transform:scale(1.06)}}"
)

# decorative tags: katakana is part of the look in every language
TAGS = {"abilities": "レベルアップ", "battle": "システム", "deck": "デッキ"}


def _defs() -> str:
    return (
        "<defs>"
        '<linearGradient id="neon" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#22D3EE"/>'
        '<stop offset=".55" stop-color="#3B82F6"/><stop offset="1" stop-color="#A855F7"/></linearGradient>'
        '<radialGradient id="aura" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#7C3AED" stop-opacity=".55"/>'
        '<stop offset="1" stop-color="#7C3AED" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="aura2" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#0EA5E9" stop-opacity=".4"/>'
        '<stop offset="1" stop-color="#0EA5E9" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="flame" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#6D28D9"/>'
        '<stop offset=".6" stop-color="#A855F7" stop-opacity=".8"/><stop offset="1" stop-color="#E879F9" stop-opacity="0"/></linearGradient>'
        '<linearGradient id="artbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#101B44"/>'
        '<stop offset="1" stop-color="#1C0F3F"/></linearGradient>'
        '<linearGradient id="steel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E0F2FE"/>'
        '<stop offset=".5" stop-color="#93C5FD"/><stop offset="1" stop-color="#3B82F6"/></linearGradient>'
        '<radialGradient id="mana" cx=".35" cy=".35" r=".7"><stop offset="0" stop-color="#BFDBFE"/>'
        '<stop offset=".6" stop-color="#2563EB"/><stop offset="1" stop-color="#1E1B4B"/></radialGradient>'
        '<filter id="nglow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        '<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2"/></filter>'
        "</defs>"
    )


def _flame(x: float, y: float, s: float, flip: bool = False, delay: float = 0) -> str:
    """Purple flame wisp, its base at (x, y)."""
    k = -1 if flip else 1
    d = (f"M{x},{y} C{x + k * 30 * s},{y - 30 * s} {x - k * 10 * s},{y - 60 * s} {x + k * 20 * s},{y - 100 * s} "
         f"C{x + k * 40 * s},{y - 70 * s} {x + k * 60 * s},{y - 50 * s} {x + k * 44 * s},{y - 18 * s} "
         f"C{x + k * 70 * s},{y - 40 * s} {x + k * 80 * s},{y - 10 * s} {x + k * 60 * s},{y} Z")
    return f'<path class="flick" style="animation-delay:{delay:.1f}s" d="{d}" fill="url(#flame)" opacity=".75"/>'


def _backdrop(w: int, h: int) -> str:
    """Night sky with auras, speed lines, flames, embers and the double neon frame."""
    cx, cy = w * 0.72, h * 0.25
    lines = "".join(
        f'<line x1="{cx:.0f}" y1="{cy:.0f}" x2="{cx + 900 * math.cos(a / 36 * 6.283):.0f}" '
        f'y2="{cy + 900 * math.sin(a / 36 * 6.283):.0f}" stroke="#93C5FD" stroke-opacity=".045" '
        f'stroke-width="{1 + a % 3}"/>' for a in range(36)
    )
    embers = "".join(
        f'<circle class="ember" style="animation-delay:{(i * 0.7) % 5:.1f}s" cx="{(i * 97) % (w - 20) + 10}" '
        f'cy="{h - 30 - (i * 53) % (h // 2)}" r="{1.4 + (i % 3) * 0.6:.1f}" fill="#FB923C"/>' for i in range(14)
    )
    return (
        f'<rect width="{w}" height="{h}" rx="20" fill="{NIGHT}"/>'
        f'<clipPath id="bd"><rect width="{w}" height="{h}" rx="20"/></clipPath><g clip-path="url(#bd)">'
        f'<circle cx="{w - 60}" cy="80" r="320" fill="url(#aura)"/><circle cx="60" cy="{h - 60}" r="300" fill="url(#aura2)"/>'
        f'{lines}'
        + embers + "</g>"
        f'<rect class="glow" x="6" y="6" width="{w - 12}" height="{h - 12}" rx="16" fill="none" stroke="url(#neon)" '
        'stroke-width="4" filter="url(#nglow)"/>'
        f'<rect x="16" y="16" width="{w - 32}" height="{h - 32}" rx="12" fill="{PANEL}" fill-opacity=".9" stroke="{CYAN}" '
        'stroke-opacity=".45"/>'
        f'<g clip-path="url(#bd)" opacity=".55">'
        + _flame(w - 30, 200, 1.1, flip=True, delay=0.3) + _flame(w - 20, h - 20, 1.4, flip=True, delay=1.1)
        + _flame(20, h - 10, 1.0, delay=0.7) + _flame(w - 50, 26, 0.6, delay=1.5) + "</g>"
    )


def _section(x: float, y: float, label: str, lang: str, tag: str = "", max_px: float = 440) -> str:
    label = _fit(label, max_px, 11 if lang in NO_SPACING else 13)
    out = (f'<text x="{x}" y="{y}" class="s" font-size="11.5" font-weight="800"{_ls(lang, 1.6)} '
           f'fill="{CYAN}">{esc(label)}</text>')
    if tag:
        tx = x + _text_px(label, 11.5) * (1.2 if lang in NO_SPACING else 1.12) + 14
        tw = len(tag) * 11 + 14
        out += (f'<rect x="{tx:.1f}" y="{y - 13}" width="{tw}" height="18" rx="3" fill="{CYAN}" fill-opacity=".12" '
                f'stroke="{CYAN}" stroke-opacity=".5"/>'
                f'<text x="{tx + tw / 2:.1f}" y="{y + 1}" text-anchor="middle" class="s" font-size="10.5" fill="{CYAN}">{tag}</text>')
    return out


def _hero(x: float, y: float, size: float) -> str:
    """Original hooded silhouette: aura flames behind, dark hood, glowing cyan and violet eyes."""
    cx = x + size / 2
    s = size / 236
    hood = (f"M{cx - 70 * s:.1f},{y + size:.1f} C{cx - 78 * s:.1f},{y + 150 * s:.1f} {cx - 66 * s:.1f},{y + 52 * s:.1f} "
            f"{cx:.1f},{y + 40 * s:.1f} C{cx + 66 * s:.1f},{y + 52 * s:.1f} {cx + 78 * s:.1f},{y + 150 * s:.1f} "
            f"{cx + 70 * s:.1f},{y + size:.1f} Z")
    face = (f"M{cx - 36 * s:.1f},{y + 112 * s:.1f} C{cx - 36 * s:.1f},{y + 80 * s:.1f} {cx + 36 * s:.1f},{y + 80 * s:.1f} "
            f"{cx + 36 * s:.1f},{y + 112 * s:.1f} L{cx + 26 * s:.1f},{y + 160 * s:.1f} L{cx:.1f},{y + 172 * s:.1f} "
            f"L{cx - 26 * s:.1f},{y + 160 * s:.1f} Z")
    rays = "".join(
        f'<line x1="{cx:.1f}" y1="{y + 115 * s:.1f}" x2="{cx + 200 * math.cos(a / 18 * 6.283):.1f}" '
        f'y2="{y + 115 * s + 200 * math.sin(a / 18 * 6.283):.1f}" stroke="#E0F2FE" stroke-opacity=".08" '
        f'stroke-width="2"/>' for a in range(18)
    )
    return (
        f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="6" fill="url(#artbg)"/>'
        f'<g clip-path="url(#av)">{rays}'
        f'<circle cx="{cx:.1f}" cy="{y + 130 * s:.1f}" r="{110 * s:.1f}" fill="url(#aura2)"/>'
        + _flame(cx - 112 * s, y + size, 2.0 * s, delay=0.2) + _flame(cx + 112 * s, y + size, 2.0 * s, flip=True, delay=0.9)
        + _flame(cx - 40 * s, y + 70 * s, 0.9 * s, delay=0.5) + _flame(cx + 40 * s, y + 70 * s, 0.9 * s, flip=True, delay=1.3)
        + f'<path d="{hood}" fill="#0A0F24" stroke="#22D3EE" stroke-opacity=".5" stroke-width="1.5"/>'
        f'<path d="{face}" fill="#151B3A"/>'
        f'<path d="M{cx - 40 * s:.1f},{y + 100 * s:.1f} Q{cx:.1f},{y + 70 * s:.1f} {cx + 40 * s:.1f},{y + 100 * s:.1f} '
        f'L{cx + 30 * s:.1f},{y + 112 * s:.1f} Q{cx:.1f},{y + 92 * s:.1f} {cx - 30 * s:.1f},{y + 112 * s:.1f} Z" fill="#0A0F24"/>'
        f'<ellipse class="glow" cx="{cx - 15 * s:.1f}" cy="{y + 124 * s:.1f}" rx="{7 * s:.1f}" ry="{3.2 * s:.1f}" fill="#67E8F9" filter="url(#nglow)"/>'
        f'<ellipse class="glow" style="animation-delay:.6s" cx="{cx + 15 * s:.1f}" cy="{y + 124 * s:.1f}" rx="{7 * s:.1f}" '
        f'ry="{3.2 * s:.1f}" fill="#D8B4FE" filter="url(#nglow)"/></g>'
    )


# Hunter rank from E to S: a blend of log-scaled activity, so steady work counts as much as fame.
RANKS = (("S", 0.70), ("A", 0.58), ("B", 0.46), ("C", 0.34), ("D", 0.22), ("E", 0.0))
RANK_COLORS = {"S": ("#FDE68A", "#A855F7"), "A": ("#E9D5FF", "#8B5CF6"), "B": ("#A5F3FC", "#22D3EE"),
               "C": ("#BBF7D0", "#22C55E"), "D": ("#CBD5E1", "#64748B"), "E": ("#E2E8F0", "#475569")}
RANK_LABEL = {"pt": "RANK", "en": "RANK", "de": "RANG", "hi": "रैंक", "zh": "等级", "ja": "ランク"}


def hunter_rank(stats: UserStats) -> str:
    score = (log_score(stats.total_commits, 2000) + log_score(stats.contributions_last_year, 1000)
             + log_score(stats.total_stars, 500) + log_score(stats.followers, 200)
             + log_score(stats.total_prs, 200) + log_score(stats.account_age_years, 10)) / 6
    return next(letter for letter, floor in RANKS if score >= floor)


def _rank_badge(stats: UserStats, lang: str, cx: float, cy: float) -> str:
    letter = hunter_rank(stats)
    light, glow = RANK_COLORS[letter]
    r = 26
    hexagon = " ".join(f"{cx + r * math.cos(math.radians(60 * k - 90)):.1f},{cy + r * math.sin(math.radians(60 * k - 90)):.1f}"
                       for k in range(6))
    inner = " ".join(f"{cx + (r - 5) * math.cos(math.radians(60 * k - 90)):.1f},{cy + (r - 5) * math.sin(math.radians(60 * k - 90)):.1f}"
                     for k in range(6))
    label = RANK_LABEL.get(lang, "RANK")
    return (
        f'<g class="glow"><polygon points="{hexagon}" fill="#07020F" fill-opacity=".92" stroke="{glow}" stroke-width="2.5" '
        'filter="url(#nglow)"/>'
        f'<polygon points="{inner}" fill="none" stroke="{light}" stroke-opacity=".45"/></g>'
        f'<text x="{cx}" y="{cy + 11}" text-anchor="middle" font-family="Georgia,\'Times New Roman\',serif" font-size="32" '
        f'font-weight="700" font-style="italic" fill="{light}" filter="url(#nglow)">{letter}</text>'
        f'<rect x="{cx - 22}" y="{cy + r - 4}" width="44" height="14" rx="3" fill="{glow}"/>'
        f'<text x="{cx}" y="{cy + r + 6.5}" text-anchor="middle" class="s" font-size="8.5" font-weight="800" fill="#07020F"'
        f'{_ls(lang, 1.5)}>{label}</text>'
    )


def _shadow_defs() -> str:
    return (
        "<defs>"
        '<filter id="smoke" x="-60%" y="-60%" width="220%" height="220%">'
        '<feTurbulence type="fractalNoise" baseFrequency="0.012 0.028" numOctaves="2" seed="11" result="n"/>'
        '<feDisplacementMap in="SourceGraphic" in2="n" scale="26" xChannelSelector="R" yChannelSelector="G" result="d"/>'
        '<feGaussianBlur in="d" stdDeviation="3.6"/></filter>'
        '<filter id="haze" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="10"/></filter>'
        '<linearGradient id="sink" x1="0" y1="0" x2="0" y2="1"><stop offset=".45" stop-color="#05020C" stop-opacity="0"/>'
        '<stop offset=".8" stop-color="#05020C" stop-opacity=".55"/><stop offset="1" stop-color="#05020C" stop-opacity=".92"/></linearGradient>'
        "</defs>"
    )


def _tendril(x0: float, y0: float, x1: float, y1: float, sway: float, width: float, color: str, opacity: float) -> str:
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    return (f'<path d="M{x0:.1f},{y0:.1f} Q{mx + sway:.1f},{my:.1f} {x1:.1f},{y1:.1f}" fill="none" stroke="{color}" '
            f'stroke-opacity="{opacity}" stroke-width="{width:.1f}" stroke-linecap="round"/>')


def _shadows(ax: float, ay: float, asz: float, layer: str) -> str:
    """Wisps of shadow, displaced by turbulence into smoke. back: behind the frame and spilling past it;
    inner: rising over the bottom of the portrait; front: curling over the frame edges."""
    s = asz / 236
    bottom, right = ay + asz, ax + asz
    t = []
    if layer == "back":
        for i, (fx, top, sway, wd) in enumerate(((0.04, -14, -34, 40), (0.25, 4, 26, 30), (0.5, -14, -18, 34),
                                                (0.76, 2, 30, 32), (0.96, -12, 24, 40))):
            x = ax + asz * fx
            t.append(_tendril(x, bottom + 14, x + sway * s * .6, ay + top * s, sway * s, wd * s, "#12062A", .95))
            t.append(_tendril(x + 6, bottom, x + sway * s * .5, ay + (top + 22) * s, sway * s * .8, wd * s * .35, "#C084FC", .6))
        for side, k in ((ax, -1), (right, 1)):
            for j, fy in enumerate((0.25, 0.55, 0.85)):
                y = ay + asz * fy
                t.append(_tendril(side, y, side + k * 44 * s, y - 50 * s, k * 18 * s, (30 - j * 4) * s, "#12062A", .9))
                t.append(_tendril(side, y + 6, side + k * 36 * s, y - 38 * s, k * 14 * s, 6 * s, "#C084FC", .55))
        halo = (f'<rect x="{ax - 22}" y="{ay - 6}" width="{asz + 44}" height="{asz + 30}" rx="30" fill="#8B5CF6" fill-opacity=".75" '
                'filter="url(#haze)"/>'
                f'<ellipse cx="{ax + asz / 2}" cy="{ay + asz + 6}" rx="{asz * .62:.0f}" ry="26" fill="#A855F7" fill-opacity=".6" filter="url(#haze)"/>')
        return halo + f'<g class="rise" filter="url(#smoke)">{"".join(t)}</g>'
    if layer == "inner":
        for fx, sway in ((0.1, 20), (0.3, -24), (0.55, 18), (0.8, -20), (0.95, 14)):
            x = ax + asz * fx
            t.append(_tendril(x, bottom + 10, x + sway * s, bottom - asz * .3, sway * s, 40 * s, "#0B0418", .7))
            t.append(_tendril(x + 8, bottom + 10, x + sway * s * 1.3, bottom - asz * .2, sway * s, 7 * s, "#A855F7", .3))
        return f'<g class="rise" style="animation-delay:.8s" filter="url(#smoke)">{"".join(t)}</g>'
    for x, y, dx, dy, sway in ((ax, bottom, -30, -46, -16), (right, bottom, 30, -42, 16), (ax + asz * .5, bottom, 8, 36, 20),
                               (right, ay + asz * .45, 34, -30, 12), (ax, ay + asz * .55, -30, -28, -12)):
        t.append(_tendril(x, y, x + dx * s, y + dy * s, sway * s, 24 * s, "#0B0418", .85))
        t.append(_tendril(x, y, x + dx * s * .8, y + dy * s * .8, sway * s, 6 * s, "#C084FC", .35))
    return f'<g class="rise" style="animation-delay:1.6s" filter="url(#smoke)">{"".join(t)}</g>'


class AnimeTheme(TcgCardTheme):
    id = "anime"
    name = "Anime Hero Card"
    group = "games"
    description = ("Carta de herói de anime: moldura neon ciano com aura violeta, linhas de velocidade, brasas e chamas, "
                   "etiquetas em katakana e herói encapuzado de olhos brilhantes quando não há avatar. "
                   "layout=full traz atributos, registro de cargas e deck top 10.")
    layouts = ("compact", "full")
    full_height = 840

    # ------------------------------------------------------------------ shared pieces

    def _plate(self, stats: UserStats, opts: RenderOptions, tx: dict, w: int, ph: int) -> list[str]:
        out = [f'<rect x="30" y="28" width="{w - 60}" height="{ph}" rx="10" fill="#0E1838" stroke="{CYAN}" stroke-opacity=".8"/>'
               f'<path d="M30,{28 + ph - 8} V38 Q30,28 40,28 H120" fill="none" stroke="{CYAN}" stroke-width="3" filter="url(#nglow)"/>',
               f'<text x="46" y="{28 + ph / 2 + 9:.0f}" font-family="Georgia,\'Times New Roman\',serif" font-size="25" font-weight="700" '
               f'fill="#F8FAFC">{esc(_fit(stats.display_name, 420, 25))}</text>']
        right = w - 92
        cy = 28 + ph / 2
        if opts.show("repos"):
            out.append(f'<circle class="orb" cx="{w - 58}" cy="{cy:.0f}" r="20" fill="url(#mana)" stroke="{CYAN}" stroke-width="2"/>'
                       f'<text x="{w - 58}" y="{cy + 6:.0f}" text-anchor="middle" class="s ink" font-size="16" font-weight="800">'
                       f'{min(stats.public_repos, 999)}</text>')
        if opts.show("commits"):
            hp = fmt_compact(stats.total_commits)
            out.append(f'<text x="{right}" y="{cy + 8:.0f}" text-anchor="end" class="s" font-size="13" font-weight="700" fill="#F87171">HP '
                       f'<tspan font-size="23" fill="#F8FAFC">{esc(hp)}</tspan></text>')
            right -= _text_px(f"HP {hp}", 18) + 22
        status = "STATUS"
        sw = _text_px(status, 11) + 34
        out.append(f'<rect x="{right - sw:.1f}" y="{cy - 13:.0f}" width="{sw:.1f}" height="26" rx="13" fill="{CYAN}" fill-opacity=".1" '
                   f'stroke="{CYAN}" filter="url(#nglow)"/>'
                   f'<circle class="glow" cx="{right - sw + 14:.1f}" cy="{cy:.0f}" r="5" fill="{CYAN}"/>'
                   f'<text x="{right - sw + 24:.1f}" y="{cy + 4:.0f}" class="s" font-size="11" font-weight="800" fill="{CYAN}" '
                   f'letter-spacing="1">{status}</text>')
        return out

    def _art(self, stats: UserStats, opts: RenderOptions, tx: dict, ax: float, ay: float, asz: float) -> str:
        out = [_shadow_defs(),
               f'<clipPath id="av"><rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="6"/></clipPath>',
               # shadows pouring out from behind the portrait, past every edge
               _shadows(ax, ay, asz, "back"),
               f'<rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="6" fill="#05020C"/>']
        if opts.show("avatar") and stats.avatar_b64:
            out.append(f'<image href="{esc(stats.avatar_b64)}" x="{ax}" y="{ay}" width="{asz}" height="{asz}" clip-path="url(#av)" '
                       'preserveAspectRatio="xMidYMid slice"/>')
        else:
            out.append(_hero(ax, ay, asz))
        out.append(
            # the portrait sinks into darkness from the bottom, with a violet rim light
            f'<rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="6" fill="url(#sink)"/>'
            f'<g clip-path="url(#av)">{_shadows(ax, ay, asz, "inner")}</g>'
            f'<rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="6" fill="none" stroke="#A855F7" stroke-width="2" '
            'stroke-opacity=".9" filter="url(#nglow)"/>'
            + _shadows(ax, ay, asz, "front")
        )
        out.append(_rank_badge(stats, opts.lang, ax + 30, ay + 34))
        type_line = tx["type_line"].format(type=tx["types"][archetype(stats)])
        out.append(f'<rect x="{ax - 4}" y="{ay + asz + 12}" width="{asz + 8}" height="28" rx="6" fill="#0E1838" stroke="{CYAN}" stroke-opacity=".6"/>'
                   f'<text x="{ax + 8}" y="{ay + asz + 31}" class="s ink" font-size="13" font-weight="700">{esc(fit_units(type_line, 34))}</text>')
        return "".join(out)

    def _abilities(self, stats: UserStats, opts: RenderOptions, tx: dict, bx: float, right: float, y: float, rows: int,
                   step: float) -> str:
        lang = opts.lang
        out = [_section(bx, y, tx["abilities"], lang, TAGS["abilities"])]
        if not opts.show("languages"):
            out.append(f'<text x="{bx}" y="{y + 32}" class="s dim" font-size="13" font-style="italic">{esc(tx["hidden"])}</text>')
            return "".join(out)
        if not stats.languages:
            out.append(f'<text x="{bx}" y="{y + 32}" class="s dim" font-size="13" font-style="italic">{esc(tx["no_abilities"])}</text>')
            return "".join(out)
        for i, lng in enumerate(stats.languages[:rows]):
            ry = y + 30 + i * step
            cost = 3 if lng.percentage >= 40 else 2 if lng.percentage >= 15 else 1
            out.append("".join(_bolt(bx + 9 + k * 19, ry - 5) for k in range(cost)))
            name_x = bx + 9 + cost * 19 + 4
            strike = tx["strike"].format(lang=fit_units(lng.name, 20))
            name = _fit(strike, right - name_x - 150, 16)
            out.append(f'<text x="{name_x}" y="{ry}" font-family="Georgia,\'Times New Roman\',serif" class="ink" font-size="16" '
                       f'font-weight="700">{esc(name)}</text>')
            if i < 2:
                lv = f"Lv.{round(lng.percentage)}"
                lx = name_x + _text_px(name, 16) + 10
                if lx + 50 < right - 120:
                    out.append(f'<rect x="{lx:.1f}" y="{ry - 14}" width="46" height="18" rx="3" fill="{CYAN}" fill-opacity=".1" '
                               f'stroke="{CYAN}" stroke-opacity=".6"/><text x="{lx + 23:.1f}" y="{ry - 1}" text-anchor="middle" '
                               f'class="s" font-size="10.5" font-weight="700" fill="{CYAN}">{lv}</text>')
            sx = right - 95
            out.append(f'<path d="M{sx},{ry + 10} L{sx + 22},{ry - 22}" stroke="{CYAN}" stroke-width="2" stroke-opacity=".7"/>'
                       f'<path d="M{sx + 6},{ry + 10} L{sx + 28},{ry - 22}" stroke="#93C5FD" stroke-width="1" stroke-opacity=".5"/>'
                       f'<text x="{right}" y="{ry}" text-anchor="end" class="s ink" font-size="19" font-weight="800">{round(lng.percentage)}'
                       f'<tspan font-size="10" class="dim"> {esc(tx["dmg"])}</tspan></text>'
                       f'<rect x="{bx}" y="{ry + 9}" width="{right - bx}" height="4" rx="2" fill="#fff" fill-opacity=".07"/>'
                       f'<rect class="grow" style="animation-delay:{0.1 * i:.1f}s" x="{bx}" y="{ry + 9}" '
                       f'width="{max(2.0, (right - bx) * lng.percentage / 100):.1f}" height="4" rx="2" fill="{esc(lng.color)}"/>')
        return "".join(out)

    def _pill(self, stats: UserStats, opts: RenderOptions, tx: dict, x_right: float, y: float) -> str:
        text = self._pt_box(stats, opts, tx)
        if not text:
            return ""
        bw = _text_px(text, 14) + 30
        return (f'<rect x="{x_right - bw:.1f}" y="{y - 17}" width="{bw:.1f}" height="32" rx="16" fill="url(#steel)" stroke="{INK}" '
                f'filter="url(#nglow)"/>'
                f'<text x="{x_right - bw / 2:.1f}" y="{y + 4}" text-anchor="middle" class="s" font-size="15" font-weight="800" '
                f'fill="#0B1230">{esc(text)}</text>')

    # ------------------------------------------------------------------ layouts

    def _render_compact(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        w, h, lang = self.width, self.height, opts.lang
        tier = rarity(stats)
        parts = [_defs(), _backdrop(w, h)]
        parts.append(self._art(stats, opts, tx, 40, 88, 236))
        parts += self._plate(stats, opts, tx, w, 44)
        bx, right = 300, w - 44
        parts.append(self._abilities(stats, opts, tx, bx, right, 104, 3, 52))
        flavor = stats.bio or tx["flavor"].format(n=stats.account_age_years)
        parts.append(f'<text x="{bx}" y="292" class="s dim" font-size="12.5" font-style="italic">“{esc(fit_units(flavor, 64))}”</text>')
        if opts.show("top_repos") and stats.top_repos:
            relics = _fit(" · ".join(fit_units(r.name, 18) for r in stats.top_repos[:3]), right - bx - 70, 11)
            parts.append(f'<text x="{bx}" y="318" class="s" font-size="11" font-weight="700" fill="{CYAN}">{esc(tx["relics"])} '
                         f'<tspan class="ink" font-weight="400">{esc(relics)}</tspan></text>')
        parts.append(f'<text x="40" y="{h - 34}" class="s dim" font-size="10"{_ls(lang, 1)}>{esc(_set_line(tx, tier, stats, 18))}</text>')
        parts.append(self._pill(stats, opts, tx, right, h - 52))
        return svg_document(w, h, "".join(parts), style=STYLE, title=tx["title"].format(user=stats.username),
                            desc=tx["desc"].format(tier=tx["rarity"][tier], commits=stats.total_commits,
                                                   repos=stats.public_repos))

    def _render_full(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        w, h, lang = self.width, self.full_height, opts.lang
        tier = rarity(stats)
        parts = [_defs(), _full_defs(), _backdrop(w, h)]
        ax, ay, asz = 40, 92, 236
        parts.append(self._art(stats, opts, tx, ax, ay, asz))
        parts += self._plate(stats, opts, tx, w, 48)
        bx, right = 300, w - 44
        parts.append(self._abilities(stats, opts, tx, bx, right, 106, 5, 44))
        flavor = stats.bio or tx["flavor"].format(n=stats.account_age_years)
        parts.append(f'<line x1="{bx}" y1="{ay + asz + 4}" x2="{right}" y2="{ay + asz + 4}" stroke="{CYAN}" stroke-opacity=".25"/>'
                     f'<text x="{bx}" y="{ay + asz + 31}" class="s dim" font-size="12.5" font-style="italic">“{esc(fit_units(flavor, 64))}”</text>')
        battle = self._battle_stats(stats, opts, tx, bx, 388, right, CYAN)
        parts.append(battle.replace(_tcg_section(bx, 388, tx["battle"], CYAN, lang),
                                    _section(bx, 388, tx["battle"], lang, TAGS["battle"]), 1))
        parts.append(self._charge_log(stats, opts, tx, ax - 4, 388, CYAN).replace('fill="#FACC15"', 'fill="#A855F7"'))
        deck = self._deck_list(stats, opts, tx, 36, 548, w - 72, CYAN)
        parts.append(deck.replace(_tcg_section(40, 548, tx["deck"], CYAN, lang, max_px=w - 132),
                                  _section(40, 548, tx["deck"], lang, TAGS["deck"], max_px=w - 200), 1))
        fy = h - 52
        parts.append(f'<line x1="36" y1="{fy - 24}" x2="{w - 36}" y2="{fy - 24}" stroke="{CYAN}" stroke-opacity=".3"/>'
                     f'<text x="40" y="{fy}" class="s dim" font-size="10"{_ls(lang, 1)}>{esc(_set_line(tx, tier, stats, 22))}</text>')
        parts.append(self._pill(stats, opts, tx, w - 44, fy))
        shown = min(10, len(stats.top_repos))
        return svg_document(w, h, "".join(parts), style=STYLE, title=tx["title"].format(user=stats.username),
                            desc=tx["desc_full"].format(tier=tx["rarity"][tier], commits=stats.total_commits,
                                                        repos=stats.public_repos, n=shown))

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        if opts.layout == "full":
            return self._render_full(stats, opts, tx)
        return self._render_compact(stats, opts, tx)

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        w, h = self.width, 200
        body = (_defs() + _backdrop(w, h)
                + f'<text x="{w / 2}" y="92" text-anchor="middle" font-family="Georgia,serif" font-size="28" font-weight="700" '
                f'fill="#F8FAFC">{esc(fit_units(title, 36))}</text>'
                + f'<text x="{w / 2}" y="124" text-anchor="middle" class="s" font-size="14" fill="{CYAN}">{esc(_fit(detail, w - 80, 14))}</text>')
        return svg_document(w, h, body, style=STYLE, title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = 540, 64
        text = tx["visitor"].format(label=fit_units(label, 30))
        body = (_defs()
                + f'<rect x="3" y="3" width="{w - 6}" height="{h - 6}" rx="12" fill="{PANEL}" stroke="url(#neon)" stroke-width="2.5" '
                'filter="url(#nglow)"/>'
                + '<circle class="orb" cx="34" cy="32" r="12" fill="url(#mana)" stroke="#22D3EE"/>'
                + f'<text x="58" y="38" class="s ink" font-size="15" font-weight="700">{esc(_fit(text, w - 80, 14))}</text>')
        return svg_document(w, h, body, style=STYLE, title=text)
