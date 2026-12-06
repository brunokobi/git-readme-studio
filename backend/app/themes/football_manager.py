"""Football player card: the GitHub profile as a collectible soccer card.

Card tier follows the overall rating (bronze, silver, gold, special), the six classic football
attributes are mapped to developer metrics, and the right side shows the season stats, the
language "chemistry" and the top repositories as the squad.
"""

from datetime import date, datetime, timedelta, timezone

from ..models import UserStats
from .base import (
    ARCHETYPES, SANS, RenderOptions, Theme, archetype, esc, fmt_compact, fmt_int, log_score, svg_document, truncate,
)

PITCH = "#0B1F14"
STRIPE = "#0E2619"
LINE = "rgba(255,255,255,.15)"
GREEN = "#22C55E"
GOLD = "#EAB308"
INK = "#F8FAFC"
DIM = "#9FB7A8"

POSITIONS = {
    "data": "CAM", "frontend": "LW", "backend": "CB", "systems": "CDM",
    "enterprise": "CM", "devops": "GK", "mobile": "RW", "general": "ST",
}

# (name, gradient stops top->bottom, text, accent, shine opacity)
TIERS = {
    "bronze": ("BRONZE", ("#F0C29A", "#C98A55", "#7A4A24"), "#2B1709", "#5C3416", 0.25),
    "silver": ("SILVER", ("#F4F6F8", "#BCC3CC", "#6B7480"), "#141A22", "#3B4450", 0.30),
    "gold": ("GOLD", ("#FFF1A8", "#E2B84A", "#8C6A17"), "#2A1F04", "#5E460B", 0.35),
    "special": ("TEAM OF THE YEAR", ("#2B4FD8", "#14247A", "#070D33"), "#F8E7A6", "#E8C25A", 0.45),
}

STYLE = (
    f".s{{font-family:{SANS}}}.ink{{fill:{INK}}}.dim{{fill:{DIM}}}.gr{{fill:{GREEN}}}.gd{{fill:{GOLD}}}"
    ".shine{animation:shine 4.5s ease-in-out infinite}"
    "@keyframes shine{0%,55%{transform:translateX(-320px)}100%{transform:translateX(320px)}}"
    ".pop{transform-box:fill-box;transform-origin:center;animation:pop .7s cubic-bezier(.2,1.6,.4,1) both}"
    "@keyframes pop{from{transform:scale(.6);opacity:0}to{transform:scale(1);opacity:1}}"
    ".grow{transform-box:fill-box;transform-origin:left;animation:grow 1s ease-out both}"
    "@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
    ".live{animation:live 1.4s ease-in-out infinite}@keyframes live{50%{opacity:.25}}"
    ".beam{animation:beam 6s ease-in-out infinite alternate}@keyframes beam{from{opacity:.05}to{opacity:.16}}"
)


def _curve(norm: float) -> float:
    """log_score is generous in the middle; this keeps 90+ for the truly exceptional."""
    return max(0.0, min(1.0, norm)) ** 1.8


def attributes(stats: UserStats) -> list[tuple[str, float]]:
    """The six card attributes, 0..1, in card order (left column then right column)."""
    return [(code, _curve(v)) for code, v in _raw_attributes(stats)]


def _raw_attributes(stats: UserStats) -> list[tuple[str, float]]:
    dri = min(1.0, len(stats.languages) / 5) * 0.6 + log_score(stats.total_code_bytes, 5_000_000) * 0.4
    phy = min(1.0, stats.account_age_years / 12) * 0.5 + log_score(stats.longest_streak_days, 120) * 0.5
    return [
        ("PAC", log_score(stats.contributions_last_year, 1500)),  # pace: how active this year
        ("SHO", log_score(stats.total_commits, 5000)),  # shooting: commits are goals
        ("PAS", log_score(stats.total_prs, 500)),  # passing: pull requests
        ("DRI", dri),  # dribbling: languages and code volume
        ("DEF", log_score(stats.total_issues, 300)),  # defending: issues opened
        ("PHY", phy),  # physical: account age and longest streak
    ]


def rating(norm: float) -> int:
    return max(30, min(99, round(32 + 67 * norm)))


def overall(attrs: list[tuple[str, float]]) -> int:
    weights = (1.2, 1.4, 1.1, 1.0, 0.7, 0.9)
    avg = sum(v * w for (_, v), w in zip(attrs, weights)) / sum(weights)
    return max(40, min(99, round(42 + 57 * avg)))


def tier_of(ovr: int) -> str:
    if ovr >= 85:
        return "special"
    if ovr >= 75:
        return "gold"
    if ovr >= 65:
        return "silver"
    return "bronze"


def market_value(stats: UserStats) -> str:
    millions = 0.4 + stats.total_stars * 0.03 + stats.followers * 0.06 + stats.total_commits * 0.002
    if millions >= 1000:
        return f"€{millions / 1000:.1f}B"
    return f"€{millions:.1f}M"


def _card_path(x: float, y: float, w: float, h: float) -> str:
    """Shield-like collectible card silhouette."""
    m = w / 2
    return (
        f"M{x + 26},{y + 14} Q{x + m},{y - 8} {x + w - 26},{y + 14} "
        f"L{x + w - 4},{y + 30} Q{x + w},{y + 34} {x + w},{y + 42} "
        f"L{x + w},{y + h - 70} Q{x + w},{y + h - 50} {x + w - 22},{y + h - 38} "
        f"L{x + m + 18},{y + h - 6} Q{x + m},{y + h + 4} {x + m - 18},{y + h - 6} "
        f"L{x + 22},{y + h - 38} Q{x},{y + h - 50} {x},{y + h - 70} "
        f"L{x},{y + 42} Q{x},{y + 34} {x + 4},{y + 30} Z"
    )


def _stadium(width: int, height: int, pitch: int = 120) -> str:
    stripes = "".join(
        f'<rect x="{x}" y="{height - pitch}" width="50" height="{pitch}" fill="{STRIPE}"/>' for x in range(0, width, 100)
    )
    return (
        '<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#05070F"/><stop offset=".7" stop-color="#0A1A12"/>'
        f'<stop offset="1" stop-color="{PITCH}"/></linearGradient>'
        '<radialGradient id="flood" cx=".5" cy="0" r=".9"><stop offset="0" stop-color="#fff" stop-opacity=".9"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>'
        f'<rect width="{width}" height="{height}" rx="14" fill="url(#sky)"/>'
        f'<g clip-path="url(#frame)">{stripes}'
        f'<polygon class="beam" opacity=".1" points="120,0 200,0 420,{height} 60,{height}" fill="url(#flood)"/>'
        f'<polygon class="beam" opacity=".1" style="animation-delay:-3s" points="600,0 680,0 760,{height} 380,{height}" fill="url(#flood)"/>'
        f'<line x1="0" y1="{height - pitch}" x2="{width}" y2="{height - pitch}" stroke="{LINE}"/></g>'
        f'<clipPath id="frame"><rect width="{width}" height="{height}" rx="14"/></clipPath>'
    )


def _pitch(width: int, height: int) -> str:
    stripes = "".join(f'<rect x="{x}" y="0" width="50" height="{height}" fill="{STRIPE}"/>' for x in range(0, width, 100))
    return (
        f'<rect width="{width}" height="{height}" rx="14" fill="{PITCH}"/>{stripes}'
        f'<g fill="none" stroke="{LINE}" stroke-width="1.5"><rect x="14" y="14" width="{width - 28}" height="{height - 28}"/>'
        f'<line x1="{width / 2}" y1="14" x2="{width / 2}" y2="{height - 14}"/>'
        f'<circle cx="{width / 2}" cy="{height / 2}" r="40"/></g>'
    )


FULL_STYLE = STYLE + (
    ".rise{transform-box:fill-box;transform-origin:bottom;animation:rise .9s ease-out both}"
    "@keyframes rise{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
)
# Shirt numbers handed out to the squad list, in rank order.
SHIRTS = (10, 9, 7, 11, 8, 4, 6, 5, 3, 1)
HEAT = ("#13241A", "#14532D", "#15803D", "#22C55E", "#86EFAC")
WEEKDAYS = ("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN")
POS_GROUP = {  # position -> badge colour (goalkeeper / defence / midfield / attack)
    "GK": "#CA8A04", "CB": "#2563EB", "CDM": "#16A34A", "CM": "#16A34A", "CAM": "#16A34A",
    "LW": "#DC2626", "RW": "#DC2626", "ST": "#DC2626",
}
TIER_BADGE = {"bronze": ("#C98A55", "#2B1709"), "silver": ("#BCC3CC", "#141A22"),
              "gold": ("#E2B84A", "#2A1F04"), "special": ("#2B4FD8", "#F8E7A6")}


def repo_rating(stars: int, forks: int) -> int:
    return max(40, min(99, round(40 + 59 * log_score(stars + forks * 2, 5000))))


def repo_position(language: str) -> str:
    group = next((key for key, langs in ARCHETYPES.items() if language in langs), "general")
    return POSITIONS[group]


def form_guide(activity: list[int]) -> list[str]:
    """W/D/L for the last five full weeks, compared with the 12-week weekly average."""
    weeks = [sum(activity[max(0, i - 7):i]) for i in range(len(activity), 0, -7)][:12]
    if not weeks:
        return []
    avg = sum(weeks) / len(weeks)
    result = []
    for total in reversed(weeks[:5]):
        if total == 0 or total < avg * 0.6:
            result.append("L")
        elif total >= avg * 1.1:
            result.append("W")
        else:
            result.append("D")
    return result


def _text_px(text: str, size: float) -> float:
    """Rough rendered width of `text` at `size` px (bold UI font); errs on the wide side."""
    wide, narrow = "MWmw@%#&", "iljI.,:;'|!() "
    em = sum(0.95 if ch in wide else 0.32 if ch in narrow else 0.72 if ch.isupper() or ch.isdigit() else 0.6 for ch in text)
    return em * size


def _fit(text: str | None, max_px: float, size: float) -> str:
    """Truncate so the text stays within `max_px` at font size `size`."""
    text = truncate(text, 200)
    if _text_px(text, size) <= max_px:
        return text
    while len(text) > 1 and _text_px(text + "…", size) > max_px:
        text = text[:-1]
    return text.rstrip() + "…"


def _shirt(cx: float, cy: float, color: str, number: str, vacant: bool = False) -> str:
    path = (f"M{cx - 6},{cy - 10} L{cx - 13},{cy - 6} L{cx - 15},{cy - 1} L{cx - 10},{cy + 1} L{cx - 10},{cy + 10} "
            f"L{cx + 10},{cy + 10} L{cx + 10},{cy + 1} L{cx + 15},{cy - 1} L{cx + 13},{cy - 6} L{cx + 6},{cy - 10} "
            f"Q{cx},{cy - 6} {cx - 6},{cy - 10} Z")
    if vacant:
        return f'<path d="{path}" fill="none" stroke="{DIM}" stroke-opacity=".4" stroke-dasharray="2 2"/>'
    return (f'<path d="{path}" fill="{esc(color)}" stroke="#000" stroke-opacity=".35"/>'
            f'<text x="{cx}" y="{cy + 6}" text-anchor="middle" class="s" font-size="10" font-weight="800" fill="#fff" '
            f'stroke="#000" stroke-opacity=".45" stroke-width="2" paint-order="stroke">{number}</text>')


class FootballManagerTheme(Theme):
    id = "football_manager"
    name = "Football Player Card"
    group = "games"
    description = "Carta de jogador colecionável: nota geral, posição, 6 atributos e tier bronze, prata, ouro ou especial."

    width = 800
    height = 440
    layouts = ("compact", "full")
    full_height = 820

    def _card(self, stats: UserStats, opts: RenderOptions, attrs: list[tuple[str, float]], ovr: int) -> str:
        x, y, w, h = 34, 26, 262, 392
        tier_name, (c1, c2, c3), ink, accent, shine = TIERS[tier_of(ovr)]
        path = _card_path(x, y, w, h)
        out = [
            '<defs>'
            f'<linearGradient id="cardbg" x1="0" y1="0" x2=".35" y2="1"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset=".5" stop-color="{c2}"/><stop offset="1" stop-color="{c3}"/></linearGradient>'
            '<linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="#fff" stop-opacity="{shine}"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            '<radialGradient id="fade" cx=".5" cy=".46" r=".52"><stop offset=".55" stop-color="#fff"/>'
            '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            f'<mask id="photofade"><rect x="{x + 100}" y="{y + 30}" width="150" height="150" fill="url(#fade)"/></mask>'
            f'<clipPath id="cardclip"><path d="{path}"/></clipPath></defs>',
            f'<path d="{path}" fill="#000" opacity=".45" transform="translate(5 7)"/>',
            f'<path d="{path}" fill="url(#cardbg)"/>',
            f'<g clip-path="url(#cardclip)">',
        ]
        # decorative diagonal facets
        for i, (dx, op) in enumerate(((-40, 0.10), (60, 0.07), (150, 0.12), (230, 0.06))):
            out.append(
                f'<polygon points="{x + dx},{y + h} {x + dx + 70},{y} {x + dx + 110},{y} {x + dx + 40},{y + h}" '
                f'fill="#fff" opacity="{op}"/>'
            )
        out.append(f'<rect class="shine" x="{x - 40}" y="{y}" width="120" height="{h}" fill="url(#sheen)" transform="skewX(-12)"/>')
        out.append("</g>")
        out.append(f'<path d="{path}" fill="none" stroke="{accent}" stroke-width="2" stroke-opacity=".8"/>')
        inner = _card_path(x + 9, y + 10, w - 18, h - 20)
        out.append(f'<path d="{inner}" fill="none" stroke="{accent}" stroke-width="1" stroke-opacity=".45"/>')

        # rating block
        out.append(
            f'<g class="pop"><text x="{x + 52}" y="{y + 84}" text-anchor="middle" class="s" font-size="50" font-weight="800" fill="{ink}">{ovr}</text>'
            f'<text x="{x + 52}" y="{y + 108}" text-anchor="middle" class="s" font-size="19" font-weight="700" fill="{ink}">'
            f'{POSITIONS[archetype(stats)]}</text></g>'
            f'<line x1="{x + 34}" y1="{y + 118}" x2="{x + 70}" y2="{y + 118}" stroke="{ink}" stroke-opacity=".4"/>'
        )
        # "nation" = main language, "club" = GitHub mark-free crest with the initial
        if opts.show("languages") and stats.languages:
            lang = stats.languages[0]
            out.append(
                f'<rect x="{x + 36}" y="{y + 126}" width="32" height="20" rx="3" fill="{esc(lang.color)}" stroke="{ink}" stroke-opacity=".5"/>'
                f'<text x="{x + 52}" y="{y + 140}" text-anchor="middle" class="s" font-size="9" font-weight="800" fill="#fff">'
                f'{esc(lang.name[:3].upper())}</text>'
            )
        crest_y = y + 156
        out.append(
            f'<path d="M{x + 40},{crest_y} h24 v14 q0,10 -12,15 q-12,-5 -12,-15 Z" fill="{ink}" fill-opacity=".85"/>'
            f'<text x="{x + 52}" y="{crest_y + 17}" text-anchor="middle" class="s" font-size="12" font-weight="800" fill="{c2}">'
            f'{esc((stats.username[:1] or "?").upper())}</text>'
        )
        if opts.show("avatar") and stats.avatar_b64:
            out.append(
                f'<image href="{esc(stats.avatar_b64)}" x="{x + 100}" y="{y + 30}" width="150" height="150" '
                'preserveAspectRatio="xMidYMid slice" mask="url(#photofade)"/>'
            )
        else:  # player silhouette
            cx = x + 175
            out.append(
                f'<g fill="{ink}" fill-opacity=".22" mask="url(#photofade)">'
                f'<circle cx="{cx}" cy="{y + 82}" r="30"/>'
                f'<path d="M{cx - 64},{y + 186} Q{cx - 60},{y + 124} {cx},{y + 120} Q{cx + 60},{y + 124} {cx + 64},{y + 186} Z"/></g>'
            )
        name = truncate(stats.display_name.upper(), 22)
        size = 22 if len(name) <= 12 else 18 if len(name) <= 16 else 14
        if _text_px(name, size) > w - 36:  # very wide glyphs: keep the name on the card
            name = _fit(name, w - 36, size)
        out.append(
            f'<text x="{x + w / 2}" y="{y + 214}" text-anchor="middle" class="s" font-size="{size}" font-weight="800" '
            f'letter-spacing=".5" fill="{ink}">{esc(name)}</text>'
            f'<line x1="{x + 30}" y1="{y + 228}" x2="{x + w - 30}" y2="{y + 228}" stroke="{ink}" stroke-opacity=".35"/>'
            f'<line x1="{x + w / 2}" y1="{y + 238}" x2="{x + w / 2}" y2="{y + 320}" stroke="{ink}" stroke-opacity=".35"/>'
        )
        for i, (code, norm) in enumerate(attrs):
            col, row = i // 3, i % 3
            ax = x + 66 + col * 110
            ay = y + 258 + row * 27
            out.append(
                f'<text x="{ax}" y="{ay}" text-anchor="end" class="s" font-size="20" font-weight="800" fill="{ink}">{rating(norm)}</text>'
                f'<text x="{ax + 8}" y="{ay}" class="s" font-size="16" font-weight="500" fill="{ink}">{code}</text>'
            )
        out.append(
            f'<text x="{x + w / 2}" y="{y + 346}" text-anchor="middle" class="s" font-size="9" font-weight="700" '
            f'letter-spacing="2" fill="{ink}" fill-opacity=".75">{tier_name}</text>'
        )
        return "".join(out)

    def _season(self, stats: UserStats, opts: RenderOptions) -> str:
        x, y = 330, 98
        items = [("commits", "GOALS", stats.total_commits), ("prs", "ASSISTS", stats.total_prs),
                 ("stars", "FANS", stats.total_stars), ("repos", "CAPS", stats.public_repos),
                 ("streak", "WIN STREAK", stats.streak_days)]
        items = [i for i in items if opts.show(i[0])][:5]
        out = [f'<text x="{x}" y="{y}" class="s dim" font-size="10" font-weight="700" letter-spacing="2">SEASON STATS</text>']
        for i, (_, label, value) in enumerate(items):
            bx = x + i * 88
            out.append(
                f'<rect x="{bx}" y="{y + 10}" width="80" height="54" rx="8" fill="#fff" fill-opacity=".05" stroke="{LINE}"/>'
                f'<text x="{bx + 40}" y="{y + 40}" text-anchor="middle" class="s ink" font-size="21" font-weight="800">'
                f'{esc(fmt_compact(value))}</text>'
                f'<text x="{bx + 40}" y="{y + 56}" text-anchor="middle" class="s gd" font-size="8.5" font-weight="700" letter-spacing="1">{label}</text>'
            )
        return "".join(out)

    def _chemistry(self, stats: UserStats, opts: RenderOptions) -> str:
        if not opts.show("languages") or not stats.languages:
            return ""
        x, y, w = 330, 196, 432
        out = [f'<text x="{x}" y="{y}" class="s dim" font-size="10" font-weight="700" letter-spacing="2">CHEMISTRY</text>']
        cursor = x
        bar = []
        for lang in stats.languages:
            seg = w * lang.percentage / 100
            bar.append(f'<rect x="{cursor:.1f}" y="{y + 10}" width="{max(seg - 2, 1):.1f}" height="10" rx="2" fill="{esc(lang.color)}"/>')
            cursor += seg
        out.append(f'<g class="grow">{"".join(bar)}</g>')
        lx = x
        for lang in stats.languages[:4]:
            label = f"{truncate(lang.name, 12)} {lang.percentage:.0f}%"
            out.append(
                f'<circle cx="{lx + 4}" cy="{y + 34}" r="4" fill="{esc(lang.color)}"/>'
                f'<text x="{lx + 12}" y="{y + 38}" class="s ink" font-size="10.5">{esc(label)}</text>'
            )
            lx += 18 + len(label) * 6
        return "".join(out)

    def _squad(self, stats: UserStats, opts: RenderOptions) -> str:
        x, y = 330, 262
        out = [f'<text x="{x}" y="{y}" class="s dim" font-size="10" font-weight="700" letter-spacing="2">STARTING XI · TOP REPOS</text>']
        if not opts.show("top_repos") or not stats.top_repos:
            out.append(f'<text x="{x}" y="{y + 40}" class="s dim" font-size="12">No squad selected yet</text>')
            return "".join(out)
        for i, repo in enumerate(stats.top_repos[:3]):
            bx = x + i * 146
            score = max(40, min(99, round(40 + 59 * log_score(repo.stars + repo.forks * 2, 5000))))
            out.append(
                f'<g class="pop" style="animation-delay:{0.15 * i + 0.3:.2f}s">'
                f'<rect x="{bx}" y="{y + 10}" width="136" height="76" rx="9" fill="#fff" fill-opacity=".06" stroke="{GOLD}" stroke-opacity=".45"/>'
                f'<rect x="{bx}" y="{y + 10}" width="5" height="76" rx="2" fill="{esc(repo.language_color)}"/>'
                f'<text x="{bx + 16}" y="{y + 38}" class="s gd" font-size="22" font-weight="800">{score}</text>'
                f'<text x="{bx + 50}" y="{y + 30}" class="s dim" font-size="9" font-weight="700">{esc(truncate(repo.primary_language or "CODE", 12).upper())}</text>'
                f'<text x="{bx + 50}" y="{y + 42}" class="s ink" font-size="10">★ {esc(fmt_compact(repo.stars))} · ⑂ {esc(fmt_compact(repo.forks))}</text>'
                f'<text x="{bx + 16}" y="{y + 70}" class="s ink" font-size="12" font-weight="700">{esc(truncate(repo.name, 18))}</text></g>'
            )
        return "".join(out)

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        if opts.layout == "full":
            return self._render_full(stats, opts)
        return self._render_compact(stats, opts)

    def _render_compact(self, stats: UserStats, opts: RenderOptions) -> str:
        w, h = self.width, self.height
        attrs = attributes(stats)
        ovr = overall(attrs)
        season = datetime.now(timezone.utc).year
        title = (opts.custom_title or "PLAYER CARD").upper()[:22]
        parts = [_stadium(w, h), self._card(stats, opts, attrs, ovr)]
        parts.append(
            f'<text x="330" y="52" class="s ink" font-size="20" font-weight="800" letter-spacing="1.5">{esc(title)}</text>'
            f'<text x="330" y="72" class="s dim" font-size="12">@{esc(truncate(stats.username, 24))}'
            f'{" · " + esc(truncate(stats.location, 26)) if stats.location else ""}</text>'
            f'<circle class="live" cx="{w - 150}" cy="47" r="4" fill="{GREEN}"/>'
            f'<text x="{w - 140}" y="51" class="s gr" font-size="10" font-weight="700" letter-spacing="1.5">SEASON {season}</text>'
        )
        parts.append(self._season(stats, opts))
        parts.append(self._chemistry(stats, opts))
        parts.append(self._squad(stats, opts))
        foot = [f"MARKET VALUE {market_value(stats)}"]
        if opts.show("followers"):
            foot.append(f"{fmt_compact(stats.followers)} SUPPORTERS")
        if opts.show("age"):
            foot.append(f"{stats.account_age_years} SEASON{'S' if stats.account_age_years != 1 else ''}")
        parts.append(
            f'<text x="330" y="392" class="s gd" font-size="12" font-weight="800" letter-spacing="1">{esc(foot[0])}</text>'
            f'<text x="{w - 34}" y="392" text-anchor="end" class="s dim" font-size="11" font-weight="700" letter-spacing="1">'
            f'{esc(" · ".join(foot[1:]))}</text>'
        )
        return svg_document(w, h, "".join(parts), style=STYLE, title=f"GitHub stats of @{stats.username}",
                            desc=f"OVR {ovr} {POSITIONS[archetype(stats)]}: {stats.total_commits} commits, {stats.total_stars} stars")

    # ------------------------------------------------------------------ full layout

    def _render_full(self, stats: UserStats, opts: RenderOptions) -> str:
        w, h = self.width, self.full_height
        attrs = attributes(stats)
        ovr = overall(attrs)
        season = datetime.now(timezone.utc).year
        title = (opts.custom_title or "PLAYER CARD").upper()[:22]
        parts = [_stadium(w, h, pitch=370), self._card(stats, opts, attrs, ovr)]
        title = _fit(title, 280, 21.5)
        parts.append(
            f'<text x="330" y="52" class="s ink" font-size="20" font-weight="800" letter-spacing="1.5">{esc(title)}</text>'
            f'<text x="330" y="72" class="s dim" font-size="12">@{esc(truncate(stats.username, 24))}'
            f'{" · " + esc(truncate(stats.location, 26)) if stats.location else ""}</text>'
            f'<circle class="live" cx="{w - 150}" cy="47" r="4" fill="{GREEN}"/>'
            f'<text x="{w - 140}" y="51" class="s gr" font-size="10" font-weight="700" letter-spacing="1.5">SEASON {season}</text>'
        )
        parts.append(self._season_full(stats, opts))
        parts.append(self._chemistry_full(stats, opts))
        parts.append(self._form(stats, opts))
        parts.append(self._squad_list(stats, opts, 446))
        foot = [f"MARKET VALUE {market_value(stats)}"]
        if opts.show("age"):
            foot.append(f"{stats.account_age_years} SEASON{'S' if stats.account_age_years != 1 else ''} AT THE CLUB")
        foot.append(f"OVR {ovr} · {POSITIONS[archetype(stats)]}")
        parts.append(
            f'<text x="34" y="{h - 22}" class="s gd" font-size="12" font-weight="800" letter-spacing="1">{esc(foot[0])}</text>'
            f'<text x="{w - 34}" y="{h - 22}" text-anchor="end" class="s dim" font-size="11" font-weight="700" letter-spacing="1">'
            f'{esc(" · ".join(foot[1:]))}</text>'
        )
        shown = min(10, len(stats.top_repos))
        return svg_document(w, h, "".join(parts), style=FULL_STYLE, title=f"GitHub stats of @{stats.username}",
                            desc=f"OVR {ovr} {POSITIONS[archetype(stats)]}: {stats.total_commits} commits, "
                                 f"{stats.total_stars} stars, squad of {shown} repositories")

    def _season_full(self, stats: UserStats, opts: RenderOptions) -> str:
        x, y = 330, 98
        items = [("commits", "GOALS", stats.total_commits), ("prs", "ASSISTS", stats.total_prs),
                 ("issues", "TACKLES", stats.total_issues), ("stars", "FANS", stats.total_stars),
                 ("forks", "TRANSFERS", stats.total_forks), ("repos", "CAPS", stats.public_repos),
                 ("followers", "SUPPORTERS", stats.followers), ("activity", "MATCHES", stats.contributions_last_year),
                 ("streak", "WIN STREAK", stats.streak_days), ("streak", "BEST RUN", stats.longest_streak_days)]
        items = [i for i in items if opts.show(i[0])]
        out = [f'<text x="{x}" y="{y}" class="s dim" font-size="10" font-weight="700" letter-spacing="2">SEASON STATS</text>']
        if not items:
            out.append(f'<text x="{x}" y="{y + 40}" class="s dim" font-size="12">Season stats are under embargo</text>')
        for i, (_, label, value) in enumerate(items):
            bx, by = x + (i % 5) * 88, y + 10 + (i // 5) * 58
            out.append(
                f'<rect x="{bx}" y="{by}" width="80" height="52" rx="8" fill="#fff" fill-opacity=".05" stroke="{LINE}"/>'
                f'<text x="{bx + 40}" y="{by + 29}" text-anchor="middle" class="s ink" font-size="20" font-weight="800">'
                f'{esc(fmt_compact(value))}</text>'
                f'<text x="{bx + 40}" y="{by + 44}" text-anchor="middle" class="s gd" font-size="8" font-weight="700" letter-spacing=".8">{label}</text>'
            )
        return "".join(out)

    def _chemistry_full(self, stats: UserStats, opts: RenderOptions) -> str:
        x, y, w = 330, 240, 432
        out = [f'<text x="{x}" y="{y}" class="s dim" font-size="10" font-weight="700" letter-spacing="2">CHEMISTRY</text>']
        if not opts.show("languages"):
            out.append(f'<text x="{x}" y="{y + 24}" class="s dim" font-size="11">Tactics kept secret</text>')
            return "".join(out)
        if not stats.languages:
            out.append(f'<rect x="{x}" y="{y + 10}" width="{w}" height="10" rx="2" fill="#fff" fill-opacity=".06"/>'
                       f'<text x="{x}" y="{y + 38}" class="s dim" font-size="11">No chemistry yet: the squad has not trained together</text>')
            return "".join(out)
        cursor, bar = x, []
        for lang in stats.languages:
            seg = w * lang.percentage / 100
            bar.append(f'<rect x="{cursor:.1f}" y="{y + 10}" width="{max(seg - 2, 1):.1f}" height="10" rx="2" fill="{esc(lang.color)}"/>')
            cursor += seg
        out.append(f'<g class="grow">{"".join(bar)}</g>')
        lx = x
        for lang in stats.languages[:5]:
            label = f"{truncate(lang.name, 12)} {lang.percentage:.0f}%"
            width = 18 + len(label) * 5.6
            if lx + width > x + w + 10:
                break
            out.append(
                f'<circle cx="{lx + 4}" cy="{y + 34}" r="4" fill="{esc(lang.color)}"/>'
                f'<text x="{lx + 12}" y="{y + 38}" class="s ink" font-size="10">{esc(label)}</text>'
            )
            lx += width
        return "".join(out)

    def _form(self, stats: UserStats, opts: RenderOptions) -> str:
        x, y = 330, 300
        out = [f'<text x="{x}" y="{y}" class="s dim" font-size="10" font-weight="700" letter-spacing="2">SEASON CALENDAR · 12 WEEKS</text>']
        if not opts.show("activity"):
            out.append(f'<text x="{x}" y="{y + 40}" class="s dim" font-size="12">Fixture list not published</text>')
            return "".join(out)
        cell, gap = 11, 3
        gx, gy = x + 22, y + 12
        for d in range(7):
            out.append(f'<text x="{x}" y="{gy + d * (cell + gap) + 9}" class="s dim" font-size="7.5" font-weight="700">{WEEKDAYS[d][:2]}</text>')
            for c in range(13):
                out.append(f'<rect x="{gx + c * (cell + gap)}" y="{gy + d * (cell + gap)}" width="{cell}" height="{cell}" rx="2" fill="#fff" fill-opacity=".04"/>')
        activity = stats.recent_activity[-84:]
        if activity and any(activity):
            try:
                end = date.fromisoformat(stats.recent_activity_end) if stats.recent_activity_end else date.today()
            except ValueError:
                end = date.today()
            start = end - timedelta(days=len(activity) - 1)
            first_monday = start - timedelta(days=start.weekday())
            peak = max(activity)
            for i, count in enumerate(activity):
                day = start + timedelta(days=i)
                col = (day - first_monday).days // 7
                if count == 0 or col > 12:
                    continue
                level = min(4, 1 + int(3 * count / peak))
                out.append(f'<rect x="{gx + col * (cell + gap)}" y="{gy + day.weekday() * (cell + gap)}" width="{cell}" height="{cell}" '
                           f'rx="2" fill="{HEAT[level]}"/>')
        else:
            out.append(f'<rect x="{gx + 22}" y="{gy + 37}" width="138" height="22" rx="6" fill="{PITCH}" fill-opacity=".95"/>'
                       f'<text x="{gx + 91}" y="{gy + 52}" text-anchor="middle" class="s ink" font-size="11">Off-season: no matches</text>')
        # form guide (last five weeks)
        form = form_guide(activity) if any(activity) else []
        fy = gy + 7 * (cell + gap) + 14
        out.append(f'<text x="{x}" y="{fy + 4}" class="s dim" font-size="9" font-weight="700" letter-spacing="1.5">FORM</text>')
        colors = {"W": GREEN, "D": "#A3A3A3", "L": "#EF4444"}
        for i, res in enumerate(form):
            cx = x + 52 + i * 21
            out.append(f'<circle class="pop" style="animation-delay:{0.1 * i + 0.4:.1f}s" cx="{cx}" cy="{fy}" r="8.5" fill="{colors[res]}"/>'
                       f'<text x="{cx}" y="{fy + 3.5}" text-anchor="middle" class="s" font-size="9.5" font-weight="800" fill="#0B1F14">{res}</text>')
        if not form:
            out.append(f'<text x="{x + 44}" y="{fy + 4}" class="s dim" font-size="10">— — — — —</text>')

        # matchday load: weekday totals as vertical bars
        mx, base = 560, gy + 84
        totals = (list(stats.weekday_totals) + [0] * 7)[:7]
        top = max(totals)
        peak_day = WEEKDAYS[totals.index(top)] if top else "—"
        out.append(f'<text x="{mx}" y="{y}" class="s dim" font-size="10" font-weight="700" letter-spacing="2">MATCHDAYS</text>'
                   f'<text x="766" y="{y}" text-anchor="end" class="s gd" font-size="10" font-weight="800" letter-spacing="1">PEAK {peak_day}</text>')
        for d, total in enumerate(totals):
            bx = mx + d * 30
            bh = 70 * total / top if top else 0
            is_peak = top and total == top
            out.append(f'<rect x="{bx}" y="{base - 70}" width="20" height="70" rx="3" fill="#fff" fill-opacity=".05"/>')
            if bh:
                out.append(f'<rect class="rise" x="{bx}" y="{base - bh:.1f}" width="20" height="{bh:.1f}" rx="3" '
                           f'fill="{GOLD if is_peak else GREEN}" fill-opacity="{1 if is_peak else .75}"/>')
            out.append(f'<text x="{bx + 10}" y="{base + 13}" text-anchor="middle" class="s {"gd" if is_peak else "dim"}" '
                       f'font-size="8" font-weight="700">{WEEKDAYS[d][:2]}</text>')
        out.append(f'<text x="{mx}" y="{fy + 4}" class="s dim" font-size="10">{esc(fmt_int(stats.contributions_last_year))} matches this year</text>')
        return "".join(out)

    def _squad_list(self, stats: UserStats, opts: RenderOptions, y: float) -> str:
        x, w = 34, 732
        rh = 26
        top = y + 52
        out = [
            f'<rect x="{x}" y="{y}" width="{w}" height="{52 + rh * 10 + 10}" rx="12" fill="#04100A" fill-opacity=".72" stroke="{LINE}"/>',
            f'<text x="{x + 16}" y="{y + 22}" class="s ink" font-size="12" font-weight="800" letter-spacing="2">SQUAD LIST</text>'
            f'<text x="{x + 112}" y="{y + 22}" class="s dim" font-size="10" font-weight="700" letter-spacing="1.5">TOP 10 REPOSITORIES</text>',
        ]
        if not opts.show("top_repos"):
            out.append(f'<text x="{x + w / 2}" y="{top + 130}" text-anchor="middle" class="s dim" font-size="13">The squad list is confidential</text>')
            return "".join(out)
        repos = stats.top_repos[:10]
        if not repos:
            out.append(
                f'<text x="{x + w / 2}" y="{top + 120}" text-anchor="middle" class="s ink" font-size="15" font-weight="700">No squad registered yet</text>'
                f'<text x="{x + w / 2}" y="{top + 142}" text-anchor="middle" class="s dim" font-size="11">Publish a repository to sign your first player.</text>'
            )
            return "".join(out)
        cols = ((x + 52, "start", "No"), (x + 92, "middle", "POS"), (x + 122, "start", "PLAYER"),
                (x + 486, "start", "STYLE"), (x + 616, "middle", "RTG"), (x + 676, "end", "★"), (x + w - 16, "end", "⑂"))
        out.append(f'<text x="{x + w - 16}" y="{y + 22}" text-anchor="end" class="s dim" font-size="9" font-weight="700" letter-spacing="1">'
                   f'<tspan class="gr">▌</tspan> STARTING XI   <tspan fill="#5B6B60">▌</tspan> BENCH</text>'
                   f'<line x1="{x + 12}" y1="{y + 32}" x2="{x + w - 12}" y2="{y + 32}" stroke="{LINE}"/>')
        out.append("".join(f'<text x="{cx}" y="{y + 45}" text-anchor="{anchor}" class="s dim" font-size="9" font-weight="700" '
                           f'letter-spacing="1">{label}</text>' for cx, anchor, label in cols[1:]))
        for i in range(10):
            ry = top + i * rh
            mid = ry + rh / 2
            if i % 2 == 0:
                out.append(f'<rect x="{x + 8}" y="{ry}" width="{w - 16}" height="{rh}" rx="4" fill="#fff" fill-opacity=".035"/>')
            if i >= len(repos):
                out.append(_shirt(x + 52, mid, DIM, "", vacant=True)
                           + f'<text x="{x + 122}" y="{mid + 4}" class="s dim" font-size="11" letter-spacing="2" fill-opacity=".6">VACANT</text>')
                continue
            repo = repos[i]
            pos = repo_position(repo.primary_language)
            rtg = repo_rating(repo.stars, repo.forks)
            badge_bg, badge_ink = TIER_BADGE[tier_of(rtg)]
            zone = GREEN if i < 3 else "#3B4A40"
            name = _fit(repo.name, 300, 12.5)
            # rough text widths (bold 12.5px name, 10px description) so the row never runs into STYLE
            name_px = _text_px(name, 12.5)
            room = 476 - 140 - name_px
            desc = _fit(repo.description, room, 10) if room >= 50 and repo.description.strip() else ""
            out.append(
                f'<g class="pop" style="animation-delay:{0.05 * i + 0.2:.2f}s">'
                f'<rect x="{x + 8}" y="{ry + 3}" width="3" height="{rh - 6}" rx="1.5" fill="{zone}"/>'
                f'<text x="{x + 24}" y="{mid + 4}" text-anchor="middle" class="s dim" font-size="10" font-weight="700">{i + 1}</text>'
                + _shirt(x + 52, mid, repo.language_color, str(SHIRTS[i]))
                + f'<rect x="{x + 77}" y="{mid - 8}" width="30" height="16" rx="3" fill="{POS_GROUP[pos]}"/>'
                f'<text x="{x + 92}" y="{mid + 4}" text-anchor="middle" class="s" font-size="9" font-weight="800" fill="#fff">{pos}</text>'
                f'<text x="{x + 122}" y="{mid + 4.5}" class="s ink" font-size="12.5" font-weight="700">{esc(name)}'
                + (f'<tspan class="dim" font-size="10" font-weight="400" dx="8">{esc(desc)}</tspan>' if desc else "")
                + '</text>'
                f'<circle cx="{x + 490}" cy="{mid}" r="4" fill="{esc(repo.language_color)}"/>'
                f'<text x="{x + 500}" y="{mid + 4}" class="s ink" font-size="10.5">{esc(_fit(repo.primary_language or "Utility", 88, 10.5))}</text>'
                f'<rect x="{x + 600}" y="{mid - 9}" width="32" height="18" rx="4" fill="{badge_bg}"/>'
                f'<text x="{x + 616}" y="{mid + 4.5}" text-anchor="middle" class="s" font-size="11.5" font-weight="800" fill="{badge_ink}">{rtg}</text>'
                f'<text x="{x + 676}" y="{mid + 4}" text-anchor="end" class="s gd" font-size="11.5" font-weight="700">{esc(fmt_compact(repo.stars))}</text>'
                f'<text x="{x + w - 16}" y="{mid + 4}" text-anchor="end" class="s dim" font-size="11">{esc(fmt_compact(repo.forks))}</text></g>'
            )
        return "".join(out)

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        w, h = self.width, 200
        body = (
            _pitch(w, h)
            + f'<rect x="{w / 2 - 22}" y="34" width="44" height="58" rx="5" fill="#DC2626" transform="rotate(10 {w / 2} 63)"/>'
            + f'<text x="{w / 2}" y="132" text-anchor="middle" class="s ink" font-size="26" font-weight="800">{esc(truncate(title, 36))}</text>'
            + f'<text x="{w / 2}" y="160" text-anchor="middle" class="s dim" font-size="13">{esc(truncate(detail, 80))}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        w, h = 540, 64
        text = f"Torcedor de {truncate(label, 32)}"
        body = (
            f'<rect width="{w}" height="{h}" rx="12" fill="{PITCH}" stroke="{GREEN}" stroke-opacity=".6" stroke-width="2"/>'
            + f'<circle class="live" cx="28" cy="32" r="6" fill="{GREEN}"/>'
            + f'<text x="46" y="37" class="s gr" font-size="11" font-weight="800" letter-spacing="1.5">LIVE</text>'
            + f'<text x="90" y="38" class="s ink" font-size="15" font-weight="700">{esc(text)}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=text)
