"""Anime hero card: the trading-card layout redrawn as an anime title screen.

Neon cyan frame with a violet aura, speed lines, drifting embers, purple flame wisps, katakana tags and
an original hooded-hero silhouette with glowing eyes when there is no avatar. Every text comes from the
trading card's table (tcg_card.TEXT), so the six studio languages work the same way.
"""

from ..i18n import fit as fit_units
from ..i18n import pick
from ..models import UserStats
from .base import SANS, RenderOptions, archetype, esc, fmt_compact, svg_document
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
        out = [f'<rect x="{ax - 4}" y="{ay - 4}" width="{asz + 8}" height="{asz + 8}" rx="9" fill="none" stroke="url(#neon)" '
               'stroke-width="3" filter="url(#nglow)"/>',
               f'<clipPath id="av"><rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="6"/></clipPath>']
        if opts.show("avatar") and stats.avatar_b64:
            out.append(f'<image href="{esc(stats.avatar_b64)}" x="{ax}" y="{ay}" width="{asz}" height="{asz}" clip-path="url(#av)" '
                       'preserveAspectRatio="xMidYMid slice"/>')
        else:
            out.append(_hero(ax, ay, asz))
        gx, gy = ax + asz - 24, ay + 24
        out.append(f'<polygon points="{gx},{gy - 12} {gx + 12},{gy} {gx},{gy + 12} {gx - 12},{gy}" fill="none" stroke="{INK}" '
                   f'stroke-width="1.5"/><polygon points="{gx},{gy - 6} {gx + 6},{gy} {gx},{gy + 6} {gx - 6},{gy}" fill="{CYAN}"/>')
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
        parts += self._plate(stats, opts, tx, w, 44)
        parts.append(self._art(stats, opts, tx, 40, 88, 236))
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
        parts += self._plate(stats, opts, tx, w, 48)
        ax, ay, asz = 40, 92, 236
        parts.append(self._art(stats, opts, tx, ax, ay, asz))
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
