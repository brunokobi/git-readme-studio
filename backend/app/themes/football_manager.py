"""Football player card: the GitHub profile as a collectible soccer card.

Card tier follows the overall rating (bronze, silver, gold, special), the six classic football
attributes are mapped to developer metrics, and the right side shows the season stats, the
language "chemistry" and the top repositories as the squad.
"""

from datetime import datetime, timezone

from ..models import UserStats
from .base import (
    SANS, RenderOptions, Theme, archetype, esc, fmt_compact, log_score, svg_document, truncate,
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


def _stadium(width: int, height: int) -> str:
    stripes = "".join(
        f'<rect x="{x}" y="{height - 120}" width="50" height="120" fill="{STRIPE}"/>' for x in range(0, width, 100)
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
        f'<line x1="0" y1="{height - 120}" x2="{width}" y2="{height - 120}" stroke="{LINE}"/></g>'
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


class FootballManagerTheme(Theme):
    id = "football_manager"
    name = "Football Player Card"
    group = "games"
    description = "Carta de jogador colecionável: nota geral, posição, 6 atributos e tier bronze, prata, ouro ou especial."

    width = 800
    height = 440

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
