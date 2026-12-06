from datetime import date, timedelta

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


MANA_HEAT = ("#1E2433", "#1E3A8A", "#2563EB", "#60A5FA", "#BFDBFE")

FULL_STYLE = (
    ".grow{transform-box:fill-box;transform-origin:left;animation:grow 1s ease-out both}"
    "@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
    ".deal{animation:deal .5s ease-out both}@keyframes deal{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}"
)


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


def _full_defs() -> str:
    return ('<defs><linearGradient id="slot" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#1C2030"/>'
            '<stop offset="1" stop-color="#141722"/></linearGradient></defs>')


def _gem(cx: float, cy: float, r: float, fill: str, edge: str) -> str:
    return (f'<polygon points="{cx:.1f},{cy - r:.1f} {cx + r:.1f},{cy:.1f} {cx:.1f},{cy + r:.1f} {cx - r:.1f},{cy:.1f}" '
            f'fill="{fill}" stroke="{edge}" stroke-width="1.2"/>'
            f'<polygon points="{cx:.1f},{cy - r:.1f} {cx + r:.1f},{cy:.1f} {cx:.1f},{cy:.1f}" fill="#fff" fill-opacity=".3"/>')


def _section(x: float, y: float, label: str, accent: str) -> str:
    return f'<text x="{x}" y="{y}" class="s" font-size="11" font-weight="700" letter-spacing="2" fill="{accent}">{label}</text>'


def _repo_rarity(stars: int) -> str:
    if stars >= 500:
        return "LEGENDARY"
    if stars >= 100:
        return "EPIC"
    if stars >= 25:
        return "RARE"
    return "COMMON"


class TcgCardTheme(Theme):
    id = "tcg_card"
    name = "Trading Card"
    group = "games"
    description = "Carta colecionável: raridade pela relevância, mana = repositórios, HP = commits, linguagens viram ataques."

    width = 800
    height = 440
    layouts = ("compact", "full")
    full_height = 840

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        if opts.layout == "full":
            return self._render_full(stats, opts)
        return self._render_compact(stats, opts)

    def _render_compact(self, stats: UserStats, opts: RenderOptions) -> str:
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

    # ------------------------------------------------------------------ full layout

    def _render_full(self, stats: UserStats, opts: RenderOptions) -> str:
        w, h = self.width, self.full_height
        tier = rarity(stats)
        light, dark, accent = RARITIES[tier]
        parts = [_defs(tier), _full_defs()]
        parts.append(f'<rect width="{w}" height="{h}" rx="26" fill="url(#metal)"/>')
        if tier == "LEGENDARY":
            parts.append(f'<clipPath id="card"><rect width="{w}" height="{h}" rx="26"/></clipPath>'
                         f'<g clip-path="url(#card)"><g class="holo"><rect x="0" y="0" width="300" height="{h}" '
                         'fill="url(#shine)" transform="skewX(-20)"/></g></g>')
        parts.append(f'<rect x="16" y="16" width="{w - 32}" height="{h - 32}" rx="16" fill="{PANEL}"/>'
                     f'<rect x="22" y="22" width="{w - 44}" height="{h - 44}" rx="12" fill="none" stroke="{accent}" stroke-opacity=".18"/>')

        # Name plate ------------------------------------------------------------
        parts.append(
            f'<rect x="30" y="28" width="{w - 60}" height="48" rx="10" fill="url(#metal)" fill-opacity=".22" stroke="{accent}" stroke-opacity=".7"/>'
            f'<text x="46" y="60" class="r ink" font-size="24" font-weight="700">{esc(_fit(stats.display_name, 520, 24))}</text>'
        )
        if opts.show("commits"):
            parts.append(
                f'<text x="{w - 94}" y="61" text-anchor="end" class="s" font-size="13" font-weight="700" fill="#FCA5A5">HP '
                f'<tspan font-size="23" fill="{INK}">{esc(fmt_compact(stats.total_commits))}</tspan></text>'
            )
        if opts.show("repos"):
            parts.append(
                f'<circle class="orb" cx="{w - 58}" cy="52" r="20" fill="url(#mana)" stroke="{light}" stroke-width="2"/>'
                f'<text x="{w - 58}" y="59" text-anchor="middle" class="s ink" font-size="17" font-weight="800">{min(stats.public_repos, 999)}</text>'
            )

        # Art window + type line ------------------------------------------------
        ax, ay, asz = 40, 92, 236
        parts.append(f'<rect x="{ax - 4}" y="{ay - 4}" width="{asz + 8}" height="{asz + 8}" rx="10" fill="url(#metal)"/>'
                     f'<rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="7" fill="url(#art)"/>')
        if opts.show("avatar") and stats.avatar_b64:
            parts.append(
                f'<clipPath id="av"><rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="7"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="{ax}" y="{ay}" width="{asz}" height="{asz}" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>'
            )
        else:
            parts.append(_emblem(ax, ay, asz, accent))
        parts.append(_gem(ax + asz - 18, ay + 22, 12, accent, light))
        type_line = f"Developer — {TYPES[archetype(stats)]}"
        parts.append(
            f'<rect x="{ax - 4}" y="{ay + asz + 12}" width="{asz + 8}" height="28" rx="8" fill="url(#metal)" fill-opacity=".22" stroke="{accent}" stroke-opacity=".6"/>'
            f'<text x="{ax + 8}" y="{ay + asz + 31}" class="r ink" font-size="13" font-style="italic">{esc(truncate(type_line, 34))}</text>'
        )

        # Abilities (all languages) -------------------------------------------------
        bx, right = 300, w - 44
        parts.append(_section(bx, 106, "ABILITIES", accent))
        if not opts.show("languages"):
            parts.append(f'<text x="{bx}" y="138" class="r dim" font-size="13" font-style="italic">Abilities hidden.</text>')
        elif not stats.languages:
            parts.append(f'<rect x="{bx}" y="120" width="{right - bx}" height="196" rx="10" fill="none" stroke="{accent}" stroke-opacity=".3" stroke-dasharray="6 5"/>'
                         f'<text x="{(bx + right) / 2}" y="214" text-anchor="middle" class="r dim" font-size="14" font-style="italic">This card has no abilities yet.</text>'
                         f'<text x="{(bx + right) / 2}" y="234" text-anchor="middle" class="s dim" font-size="10.5">Languages appear once code is pushed.</text>')
        for i, lang in enumerate(stats.languages[:5] if opts.show("languages") else []):
            ry = 136 + i * 44
            cost = 3 if lang.percentage >= 40 else 2 if lang.percentage >= 15 else 1
            parts.append("".join(_bolt(bx + 9 + k * 19, ry - 5) for k in range(cost)))
            name_x = bx + 9 + cost * 19 + 4
            parts.append(
                f'<text x="{name_x}" y="{ry}" class="r ink" font-size="16" font-weight="700">{esc(truncate(lang.name, 20))} Strike</text>'
                f'<text x="{right}" y="{ry}" text-anchor="end" class="s ink" font-size="19" font-weight="800">{round(lang.percentage)}'
                f'<tspan font-size="10" fill="{DIM}"> DMG</tspan></text>'
                f'<rect x="{bx}" y="{ry + 9}" width="{right - bx}" height="4" rx="2" fill="#fff" fill-opacity=".06"/>'
                f'<rect class="grow" style="animation-delay:{0.1 * i:.1f}s" x="{bx}" y="{ry + 9}" '
                f'width="{max(2.0, (right - bx) * lang.percentage / 100):.1f}" height="4" rx="2" fill="{esc(lang.color)}"/>'
            )
        flavor = stats.bio or f"Shipping code for {stats.account_age_years} years."
        parts.append(
            f'<line x1="{bx}" y1="{ay + asz + 4}" x2="{right}" y2="{ay + asz + 4}" stroke="{accent}" stroke-opacity=".25"/>'
            f'<text x="{bx}" y="{ay + asz + 31}" class="r dim" font-size="12.5" font-style="italic">“{esc(truncate(flavor, 64))}”</text>'
        )

        # Battle stats tiles ---------------------------------------------------------
        parts.append(self._battle_stats(stats, opts, bx, 388, right, accent))

        # Charge log heatmap + weekday bars ------------------------------------------
        parts.append(self._charge_log(stats, opts, ax - 4, 388, accent))

        # Deck list (top 10) ----------------------------------------------------------
        parts.append(self._deck_list(stats, opts, 36, 548, w - 72, accent))

        # Footer: set line + power/toughness -------------------------------------------
        fy = h - 52
        parts.append(f'<line x1="36" y1="{fy - 24}" x2="{w - 36}" y2="{fy - 24}" stroke="{accent}" stroke-opacity=".25"/>')
        parts.append(
            f'<text x="40" y="{fy}" class="s dim" font-size="10" letter-spacing="1">{tier} · GH-{stats.account_age_years:02d}Y · '
            f'@{esc(truncate(stats.username, 22))}</text>'
        )
        pt = []
        if opts.show("stars"):
            pt.append(f"ATK {fmt_compact(stats.total_stars)}")
        if opts.show("followers"):
            pt.append(f"DEF {fmt_compact(stats.followers)}")
        if pt:
            text = " / ".join(pt)
            bw = len(text) * 10.5 + 28
            parts.append(
                f'<rect x="{w - 44 - bw}" y="{fy - 17}" width="{bw}" height="30" rx="10" fill="url(#metal)" stroke="{light}"/>'
                f'<text x="{w - 44 - bw / 2}" y="{fy + 4}" text-anchor="middle" class="s" font-size="15" font-weight="800" fill="{PANEL}">{esc(text)}</text>'
            )
        if opts.custom_title:
            parts.append(f'<text x="{w / 2}" y="{h - 4}" text-anchor="middle" class="s" font-size="9" fill="{PANEL}" '
                         f'letter-spacing="2">{esc(truncate(opts.custom_title.upper(), 60))}</text>')
        shown = min(10, len(stats.top_repos))
        return svg_document(w, h, "".join(parts), style=STYLE + FULL_STYLE, title=f"GitHub stats of @{stats.username}",
                            desc=f"{tier} card: {stats.total_commits} HP, {stats.public_repos} mana, deck of {shown} repositories")

    def _battle_stats(self, stats: UserStats, opts: RenderOptions, x: float, y: float, right: float, accent: str) -> str:
        items = [
            ("commits", "HP", "COMMITS", stats.total_commits, "#FCA5A5"),
            ("prs", "PR", "PULL REQS", stats.total_prs, "#93C5FD"),
            ("issues", "IS", "ISSUES", stats.total_issues, "#FDBA74"),
            ("stars", "ATK", "STARS", stats.total_stars, "#FDE68A"),
            ("forks", "FK", "FORKS", stats.total_forks, "#A7F3D0"),
            ("followers", "DEF", "FOLLOWERS", stats.followers, "#C4B5FD"),
            ("activity", "XP", "THIS YEAR", stats.contributions_last_year, "#86EFAC"),
            ("streak", "SPD", "STREAK", stats.streak_days, "#F9A8D4"),
            ("streak", "MAX", "BEST STREAK", stats.longest_streak_days, "#F9A8D4"),
            ("age", "AGE", "YEARS", stats.account_age_years, "#CBD5E1"),
        ]
        items = [i for i in items if opts.show(i[0])]
        out = [_section(x, y, "BATTLE STATS", accent)]
        if not items:
            out.append(f'<text x="{x}" y="{y + 32}" class="r dim" font-size="13" font-style="italic">Stats are sealed in the booster pack.</text>')
            return "".join(out)
        cols, gap = 5, 6
        tw = (right - x - gap * (cols - 1)) / cols
        for i, (_, code, label, value, color) in enumerate(items):
            col, row = i % cols, i // cols
            tx, ty = x + col * (tw + gap), y + 12 + row * 56
            out.append(
                f'<g class="deal" style="animation-delay:{0.04 * i:.2f}s">'
                f'<rect x="{tx:.1f}" y="{ty}" width="{tw:.1f}" height="50" rx="7" fill="#fff" fill-opacity=".04" stroke="{accent}" stroke-opacity=".35"/>'
                f'<text x="{tx + 8:.1f}" y="{ty + 15}" class="s" font-size="9" font-weight="800" fill="{color}">{code}</text>'
                f'<text x="{tx + tw / 2:.1f}" y="{ty + 33}" text-anchor="middle" class="s ink" font-size="17" font-weight="800">{esc(fmt_compact(value))}</text>'
                f'<text x="{tx + tw / 2:.1f}" y="{ty + 45}" text-anchor="middle" class="s dim" font-size="7.5" font-weight="700" letter-spacing=".8">{label}</text></g>'
            )
        return "".join(out)

    def _charge_log(self, stats: UserStats, opts: RenderOptions, x: float, y: float, accent: str) -> str:
        out = [_section(x + 4, y, "CHARGE LOG · 12 WEEKS", accent)]
        if not opts.show("activity"):
            out.append(f'<text x="{x + 4}" y="{y + 32}" class="r dim" font-size="13" font-style="italic">Charge log hidden.</text>')
            return "".join(out)
        cell, gap = 10, 3
        gx, gy = x + 18, y + 14
        days = "MTWTFSS"
        for d in range(7):
            out.append(f'<text x="{x + 4}" y="{gy + d * (cell + gap) + 8.5}" class="s dim" font-size="7.5" font-weight="700">{days[d]}</text>')
        activity = stats.recent_activity[-84:]
        if not activity or not any(activity):
            for d in range(7):
                for c in range(13):
                    out.append(f'<rect x="{gx + c * (cell + gap)}" y="{gy + d * (cell + gap)}" width="{cell}" height="{cell}" rx="2" fill="#fff" fill-opacity=".05"/>')
            out.append(f'<rect x="{gx + 14}" y="{gy + 34}" width="142" height="22" rx="6" fill="{PANEL}" fill-opacity=".9"/>')
            out.append(f'<text x="{gx + 85}" y="{gy + 49}" text-anchor="middle" class="r ink" font-size="11.5" font-style="italic">No mana charged yet</text>')
        else:
            try:
                end = date.fromisoformat(stats.recent_activity_end) if stats.recent_activity_end else date.today()
            except ValueError:
                end = date.today()
            start = end - timedelta(days=len(activity) - 1)
            first_monday = start - timedelta(days=start.weekday())
            peak = max(activity)
            for d in range(7):
                for c in range(13):
                    out.append(f'<rect x="{gx + c * (cell + gap)}" y="{gy + d * (cell + gap)}" width="{cell}" height="{cell}" rx="2" fill="#fff" fill-opacity=".03"/>')
            for i, count in enumerate(activity):
                day = start + timedelta(days=i)
                col = (day - first_monday).days // 7
                if col > 12:
                    continue
                level = 0 if count == 0 else min(4, 1 + int(3 * count / peak))
                out.append(f'<rect x="{gx + col * (cell + gap)}" y="{gy + day.weekday() * (cell + gap)}" width="{cell}" height="{cell}" '
                           f'rx="2" fill="{MANA_HEAT[level]}"/>')
        # weekday "mana curve": one bar per row, peak day highlighted
        totals = list(stats.weekday_totals[:7]) + [0] * max(0, 7 - len(stats.weekday_totals))
        top = max(totals) if any(totals) else 0
        bx0 = gx + 13 * (cell + gap) + 6
        for d, total in enumerate(totals):
            bw = 40 * total / top if top else 0
            is_peak = top and total == top
            out.append(f'<rect x="{bx0}" y="{gy + d * (cell + gap) + 2}" width="40" height="{cell - 4}" rx="3" fill="#fff" fill-opacity=".05"/>')
            if bw:
                out.append(f'<rect class="grow" x="{bx0}" y="{gy + d * (cell + gap) + 2}" width="{max(bw, 2):.1f}" height="{cell - 4}" rx="3" '
                           f'fill="{"#FACC15" if is_peak else "#60A5FA"}" fill-opacity="{1 if is_peak else .7}"/>')
        foot_y = gy + 7 * (cell + gap) + 12
        if top:
            peak_day = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")[totals.index(top)]
            out.append(f'<text x="{x + 4}" y="{foot_y}" class="s dim" font-size="10">Peak day <tspan class="ink" font-weight="700">{peak_day}</tspan>'
                       f' · <tspan class="ink" font-weight="700">{esc(fmt_compact(stats.contributions_last_year))}</tspan> this year</text>')
        else:
            out.append(f'<text x="{x + 4}" y="{foot_y}" class="s dim" font-size="10">{esc(fmt_compact(stats.contributions_last_year))} contributions this year</text>')
        return "".join(out)

    def _deck_list(self, stats: UserStats, opts: RenderOptions, x: float, y: float, width: float, accent: str) -> str:
        repos = stats.top_repos[:10] if opts.show("top_repos") else []
        count = f"{len(repos)}/10" if opts.show("top_repos") else ""
        out = [_section(x + 4, y, "DECK LIST · TOP 10 RELICS", accent),
               f'<text x="{x + width - 4}" y="{y}" text-anchor="end" class="s dim" font-size="10" font-weight="700" letter-spacing="1">{count}</text>']
        if not opts.show("top_repos"):
            out.append(f'<text x="{x + width / 2}" y="{y + 100}" text-anchor="middle" class="r dim" font-size="14" font-style="italic">'
                       'The deck list is kept face down.</text>')
            return "".join(out)
        if not repos:
            out.append(
                f'<rect x="{x}" y="{y + 14}" width="{width}" height="186" rx="10" fill="none" stroke="{accent}" stroke-opacity=".35" stroke-dasharray="6 5"/>'
                f'<text x="{x + width / 2}" y="{y + 100}" text-anchor="middle" class="r ink" font-size="16" font-style="italic">No relics in this collection yet.</text>'
                f'<text x="{x + width / 2}" y="{y + 122}" text-anchor="middle" class="s dim" font-size="11">Publish a repository to draw your first card.</text>'
            )
            return "".join(out)
        gap, rh = 12, 34
        cw = (width - gap) / 2
        for i in range(10):
            col, row = i // 5, i % 5
            cx, cy = x + col * (cw + gap), y + 14 + row * (rh + 4)
            if i >= len(repos):
                out.append(
                    f'<rect x="{cx:.1f}" y="{cy}" width="{cw:.1f}" height="{rh}" rx="7" fill="none" stroke="{DIM}" stroke-opacity=".25" stroke-dasharray="4 4"/>'
                    f'<text x="{cx + cw / 2:.1f}" y="{cy + 21}" text-anchor="middle" class="s dim" font-size="9.5" letter-spacing="2" fill-opacity=".6">EMPTY SLOT</text>'
                )
                continue
            repo = repos[i]
            r_light, _, r_accent = RARITIES[_repo_rarity(repo.stars)]
            out.append(
                f'<g class="deal" style="animation-delay:{0.25 + 0.05 * i:.2f}s">'
                f'<rect x="{cx:.1f}" y="{cy}" width="{cw:.1f}" height="{rh}" rx="7" fill="url(#slot)" stroke="{r_accent}" stroke-opacity=".75"/>'
                f'<rect x="{cx + 3:.1f}" y="{cy + 3}" width="4" height="{rh - 6}" rx="2" fill="{esc(repo.language_color)}"/>'
                f'<text x="{cx + 26:.1f}" y="{cy + 22}" text-anchor="middle" class="r" font-size="15" font-weight="700" fill="{r_light}">{i + 1}</text>'
                + _gem(cx + 46, cy + rh / 2, 6, r_accent, r_light)
                + f'<text x="{cx + 60:.1f}" y="{cy + 15}" class="r ink" font-size="13" font-weight="700">{esc(_fit(repo.name, cw - 150, 13))}</text>'
                f'<text x="{cx + 60:.1f}" y="{cy + 28}" class="s dim" font-size="9">{esc(_fit(repo.primary_language or "Unknown element", cw - 210, 9))}'
                f' · {_repo_rarity(repo.stars).title()}</text>'
                f'<text x="{cx + cw - 10:.1f}" y="{cy + 15}" text-anchor="end" class="s" font-size="12" font-weight="800" fill="#FDE68A">★ {esc(fmt_compact(repo.stars))}</text>'
                f'<text x="{cx + cw - 10:.1f}" y="{cy + 28}" text-anchor="end" class="s dim" font-size="9.5">⑂ {esc(fmt_compact(repo.forks))}</text></g>'
            )
        return "".join(out)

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
