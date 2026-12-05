from ..models import UserStats
from .base import (
    SANS, RenderOptions, Theme, archetype, esc, fmt_compact, fmt_int, svg_document, truncate,
)

SERIF = "'Palatino Linotype','Book Antiqua',Palatino,Georgia,'Times New Roman',serif"
INK = "#F1F5F9"
DIM = "#94A3B8"
PANEL = "#12141C"

# name, light, dark, accent
RARITIES = {
    "COMMON": ("#E5E7EB", "#9CA3AF", "#C0C7D1"),
    "RARE": ("#93C5FD", "#1E3A8A", "#2563EB"),
    "EPIC": ("#D8B4FE", "#581C87", "#9333EA"),
    "LEGENDARY": ("#FDE68A", "#92400E", "#F59E0B"),
}

TYPES = {
    "data": "Data Sorcerer", "frontend": "Pixel Illusionist", "backend": "API Guardian",
    "systems": "Metal Golem", "enterprise": "Enterprise Knight", "devops": "Pipeline Ranger",
    "mobile": "Pocket Bard", "general": "Code Wanderer",
}

STYLE = (
    f".s{{font-family:{SANS}}}.r{{font-family:{SERIF}}}.ink{{fill:{INK}}}.dim{{fill:{DIM}}}"
    ".holo{animation:holo 4s linear infinite}@keyframes holo{from{transform:translateX(-800px)}to{transform:translateX(800px)}}"
    ".orb{transform-box:fill-box;transform-origin:center;animation:orb 2.4s ease-in-out infinite}"
    "@keyframes orb{50%{transform:scale(1.06)}}"
)


def rarity(stats: UserStats) -> str:
    power = stats.total_stars + stats.followers * 2 + stats.total_commits / 20
    if power >= 2000:
        return "LEGENDARY"
    if power >= 500:
        return "EPIC"
    if power >= 100:
        return "RARE"
    return "COMMON"


def _defs(tier: str) -> str:
    light, dark, accent = RARITIES[tier]
    return (
        "<defs>"
        f'<linearGradient id="metal" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{light}"/>'
        f'<stop offset=".5" stop-color="{accent}"/><stop offset="1" stop-color="{dark}"/></linearGradient>'
        '<linearGradient id="shine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        '<radialGradient id="mana" cx=".35" cy=".35" r=".7"><stop offset="0" stop-color="#BFDBFE"/>'
        '<stop offset=".6" stop-color="#2563EB"/><stop offset="1" stop-color="#1E1B4B"/></radialGradient>'
        '<linearGradient id="art" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1E293B"/>'
        f'<stop offset="1" stop-color="{dark}"/></linearGradient>'
        "</defs>"
    )


def _bolt(cx: float, cy: float) -> str:
    return (f'<circle cx="{cx}" cy="{cy}" r="8" fill="#FACC15" stroke="#713F12" stroke-width="1"/>'
            f'<path d="M{cx + 1},{cy - 5} L{cx - 3},{cy + 1} H{cx} L{cx - 1},{cy + 5} L{cx + 3},{cy - 1} H{cx} Z" fill="#713F12"/>')


def _emblem(x: float, y: float, size: float, accent: str) -> str:
    cx, cy, r = x + size / 2, y + size / 2, size * 0.32
    return (f'<polygon points="{cx},{cy - r} {cx + r},{cy} {cx},{cy + r} {cx - r},{cy}" fill="none" stroke="{accent}" stroke-width="3"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * .45:.1f}" fill="{accent}" fill-opacity=".6"/>')


class TcgCardTheme(Theme):
    id = "tcg_card"
    name = "Trading Card"
    group = "games"
    description = "Carta colecionável: raridade pela relevância, mana = repositórios, HP = commits, linguagens viram ataques."

    width = 800
    height = 440

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        w, h = self.width, self.height
        tier = rarity(stats)
        light, dark, accent = RARITIES[tier]
        parts = [_defs(tier)]
        parts.append(f'<rect width="{w}" height="{h}" rx="24" fill="url(#metal)"/>')
        if tier == "LEGENDARY":
            parts.append('<clipPath id="card"><rect width="800" height="440" rx="24"/></clipPath>'
                         '<g clip-path="url(#card)"><g class="holo"><rect x="0" y="0" width="260" height="440" '
                         'fill="url(#shine)" transform="skewX(-20)"/></g></g>')
        parts.append(f'<rect x="16" y="16" width="{w - 32}" height="{h - 32}" rx="16" fill="{PANEL}"/>')

        # Name plate + HP + mana --------------------------------------------------
        parts.append(
            f'<rect x="30" y="28" width="{w - 60}" height="44" rx="10" fill="url(#metal)" fill-opacity=".22" stroke="{accent}" stroke-opacity=".7"/>'
            f'<text x="46" y="58" class="r ink" font-size="23" font-weight="700">{esc(truncate(stats.display_name, 30))}</text>'
        )
        if opts.show("commits"):
            parts.append(
                f'<text x="{w - 92}" y="58" text-anchor="end" class="s" font-size="13" font-weight="700" fill="#FCA5A5">HP '
                f'<tspan font-size="22" fill="{INK}">{esc(fmt_compact(stats.total_commits))}</tspan></text>'
            )
        if opts.show("repos"):
            parts.append(
                f'<circle class="orb" cx="{w - 58}" cy="50" r="19" fill="url(#mana)" stroke="{light}" stroke-width="2"/>'
                f'<text x="{w - 58}" y="57" text-anchor="middle" class="s ink" font-size="17" font-weight="800">{min(stats.public_repos, 999)}</text>'
            )

        # Art window -------------------------------------------------------------
        ax, ay, asz = 40, 88, 236
        parts.append(f'<rect x="{ax - 4}" y="{ay - 4}" width="{asz + 8}" height="{asz + 8}" rx="10" fill="url(#metal)"/>'
                     f'<rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="7" fill="url(#art)"/>')
        if opts.show("avatar") and stats.avatar_b64:
            parts.append(
                f'<clipPath id="av"><rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="7"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="{ax}" y="{ay}" width="{asz}" height="{asz}" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>'
            )
        else:
            parts.append(_emblem(ax, ay, asz, accent))
        type_line = f"Developer — {TYPES[archetype(stats)]}"
        parts.append(
            f'<rect x="{ax - 4}" y="{ay + asz + 12}" width="{asz + 8}" height="28" rx="8" fill="url(#metal)" fill-opacity=".22" stroke="{accent}" stroke-opacity=".6"/>'
            f'<text x="{ax + 8}" y="{ay + asz + 31}" class="r ink" font-size="13" font-style="italic">{esc(truncate(type_line, 34))}</text>'
        )
        # Rarity seal + set number
        parts.append(
            f'<polygon points="{ax + asz - 18},{ay + 10} {ax + asz - 6},{ay + 22} {ax + asz - 18},{ay + 34} {ax + asz - 30},{ay + 22}" '
            f'fill="{accent}" stroke="{light}" stroke-width="1.5"/>'
            f'<text x="{ax}" y="{h - 34}" class="s dim" font-size="10" letter-spacing="1">{tier} · GH-{stats.account_age_years:02d}Y · '
            f'@{esc(truncate(stats.username, 18))}</text>'
        )

        # Abilities ------------------------------------------------------------
        bx = 300
        parts.append(f'<text x="{bx}" y="104" class="s" font-size="11" font-weight="700" letter-spacing="2" fill="{accent}">ABILITIES</text>')
        if opts.show("languages"):
            if not stats.languages:
                parts.append(f'<text x="{bx}" y="136" class="r dim" font-size="13" font-style="italic">This card has no abilities yet.</text>')
            for i, lang in enumerate(stats.languages[:3]):
                ry = 136 + i * 62
                cost = 3 if lang.percentage >= 40 else 2 if lang.percentage >= 15 else 1
                parts.append("".join(_bolt(bx + 9 + k * 19, ry - 5) for k in range(cost)))
                name_x = bx + 9 + cost * 19 + 4
                parts.append(
                    f'<text x="{name_x}" y="{ry}" class="r ink" font-size="17" font-weight="700">{esc(truncate(lang.name, 20))} Strike</text>'
                    f'<text x="{w - 44}" y="{ry}" text-anchor="end" class="s ink" font-size="20" font-weight="800">{round(lang.percentage)}'
                    f'<tspan font-size="11" fill="{DIM}"> DMG</tspan></text>'
                    f'<text x="{bx}" y="{ry + 21}" class="r dim" font-size="12" font-style="italic">'
                    f'Deals damage equal to {lang.percentage:.1f}% of the codebase.</text>'
                    f'<line x1="{bx}" y1="{ry + 36}" x2="{w - 44}" y2="{ry + 36}" stroke="{accent}" stroke-opacity=".25"/>'
                )
        else:
            parts.append(f'<text x="{bx}" y="136" class="r dim" font-size="13" font-style="italic">Abilities hidden.</text>')

        # Flavor + relics ----------------------------------------------------------
        flavor = stats.bio or f"Shipping code for {stats.account_age_years} years."
        parts.append(f'<text x="{bx}" y="334" class="r dim" font-size="12.5" font-style="italic">“{esc(truncate(flavor, 64))}”</text>')
        if opts.show("top_repos") and stats.top_repos:
            relics = " · ".join(truncate(r.name, 18) for r in stats.top_repos[:3])
            parts.append(f'<text x="{bx}" y="358" class="s" font-size="11" fill="{accent}">RELICS <tspan class="ink">{esc(relics)}</tspan></text>')

        # Power / toughness box -----------------------------------------------------
        pt = []
        if opts.show("stars"):
            pt.append(f"ATK {fmt_compact(stats.total_stars)}")
        if opts.show("followers"):
            pt.append(f"DEF {fmt_compact(stats.followers)}")
        if pt:
            text = " / ".join(pt)
            bw = len(text) * 10.5 + 28
            parts.append(
                f'<rect x="{w - 44 - bw}" y="{h - 72}" width="{bw}" height="34" rx="10" fill="url(#metal)" stroke="{light}"/>'
                f'<text x="{w - 44 - bw / 2}" y="{h - 49}" text-anchor="middle" class="s" font-size="16" font-weight="800" fill="{PANEL}">{esc(text)}</text>'
            )
        if opts.show("prs") or opts.show("streak"):
            extra = []
            if opts.show("prs"):
                extra.append(f"{fmt_int(stats.total_prs)} PRs")
            if opts.show("streak"):
                extra.append(f"{stats.streak_days}d streak")
            parts.append(f'<text x="{bx}" y="{h - 49}" class="s dim" font-size="11">{esc(" · ".join(extra))}</text>')
        if opts.custom_title:
            parts.append(f'<text x="{w / 2}" y="{h - 4}" text-anchor="middle" class="s" font-size="9" fill="{PANEL}" '
                         f'letter-spacing="2">{esc(opts.custom_title.upper())}</text>')
        return svg_document(w, h, "".join(parts), style=STYLE, title=f"GitHub stats of @{stats.username}",
                            desc=f"{tier} card: {stats.total_commits} HP, {stats.public_repos} mana")

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        w, h = self.width, 200
        body = (
            _defs("COMMON")
            + f'<rect width="{w}" height="{h}" rx="22" fill="url(#metal)"/>'
            + f'<rect x="14" y="14" width="{w - 28}" height="{h - 28}" rx="14" fill="{PANEL}"/>'
            + f'<text x="{w / 2}" y="84" text-anchor="middle" class="r ink" font-size="28" font-weight="700">{esc(truncate(title, 36))}</text>'
            + f'<text x="{w / 2}" y="116" text-anchor="middle" class="r dim" font-size="14" font-style="italic">'
            + f'This card is missing from the collection: {esc(truncate(detail, 60))}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        w, h = 540, 64
        text = f"Novo colecionador de {truncate(label, 30)}"
        body = (
            _defs("EPIC")
            + f'<rect width="{w}" height="{h}" rx="14" fill="url(#metal)"/>'
            + f'<rect x="5" y="5" width="{w - 10}" height="{h - 10}" rx="10" fill="{PANEL}"/>'
            + '<circle class="orb" cx="34" cy="32" r="13" fill="url(#mana)"/>'
            + f'<text x="58" y="38" class="r ink" font-size="15" font-weight="700">{esc(text)}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=text)
