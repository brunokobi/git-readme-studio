import math

from ..models import UserStats
from .base import (
    SANS, RenderOptions, Theme, archetype, esc, fmt_compact, fmt_int, log_score, svg_document, truncate,
)

BG = "#16131E"
GOLD = "#D4AF37"
ARCANE = "#3B82F6"
RUBY = "#EF4444"
INK = "#E8DCC0"
DIM = "#A89F8A"
SERIF = "'Palatino Linotype','Book Antiqua',Palatino,Georgia,'Times New Roman',serif"

CLASSES = {
    "data": "Data Alchemist", "frontend": "Frontend Illusionist", "backend": "Backend Cleric",
    "systems": "Systems Paladin", "enterprise": "Enterprise Knight", "devops": "DevOps Ranger",
    "mobile": "Mobile Bard", "general": "Wandering Coder",
}

STYLE = (
    f".s{{font-family:{SANS}}}.r{{font-family:{SERIF}}}"
    f".ink{{fill:{INK}}}.dim{{fill:{DIM}}}.gold{{fill:{GOLD}}}"
    ".fill{transform-box:fill-box;transform-origin:left;animation:fill 1.2s ease-out both}"
    "@keyframes fill{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
    ".glint{animation:glint 3s ease-in-out infinite}@keyframes glint{0%,100%{opacity:.35}50%{opacity:1}}"
)

DEFS = (
    "<defs>"
    '<linearGradient id="xp" x1="0" x2="1"><stop offset="0" stop-color="#1D4ED8"/>'
    f'<stop offset="1" stop-color="{ARCANE}"/></linearGradient>'
    '<radialGradient id="vig" cx=".5" cy=".4" r=".8"><stop offset="0" stop-color="#231D30"/>'
    f'<stop offset="1" stop-color="{BG}"/></radialGradient>'
    "</defs>"
)


def level_info(stats: UserStats) -> tuple[int, int, int, int]:
    """(level, xp, xp at current level, xp needed for next level)."""
    xp = stats.total_commits + stats.total_prs * 3 + stats.total_issues * 2 + stats.total_stars * 5
    level = min(99, int(math.sqrt(xp / 5)) + 1)
    return level, xp, 5 * (level - 1) ** 2, 5 * level ** 2


def _frame(width: int, height: int) -> str:
    out = [
        f'<rect width="{width}" height="{height}" rx="10" fill="url(#vig)"/>',
        f'<rect x="8" y="8" width="{width - 16}" height="{height - 16}" rx="6" fill="none" stroke="{GOLD}" stroke-width="2"/>',
        f'<rect x="15" y="15" width="{width - 30}" height="{height - 30}" rx="4" fill="none" stroke="{GOLD}" stroke-opacity=".35"/>',
    ]
    for cx, cy in ((15, 15), (width - 15, 15), (15, height - 15), (width - 15, height - 15)):
        out.append(
            f'<polygon points="{cx},{cy - 9} {cx + 9},{cy} {cx},{cy + 9} {cx - 9},{cy}" fill="{BG}" stroke="{GOLD}" stroke-width="1.5"/>'
            f'<circle cx="{cx}" cy="{cy}" r="2.5" fill="{GOLD}"/>'
        )
    return "".join(out)


def _heading(x: float, y: float, text: str, width: float) -> str:
    return (
        f'<text x="{x}" y="{y}" class="r gold" font-size="13" font-weight="700" letter-spacing="3">{text}</text>'
        f'<line x1="{x}" y1="{y + 8}" x2="{x + width}" y2="{y + 8}" stroke="{GOLD}" stroke-opacity=".4"/>'
        f'<polygon points="{x + width},{y + 4} {x + width + 4},{y + 8} {x + width},{y + 12} {x + width - 4},{y + 8}" fill="{GOLD}"/>'
    )


class RpgTheme(Theme):
    id = "rpg"
    name = "Fantasy RPG Sheet"
    group = "games"
    description = "Ficha de personagem: classe pela linguagem dominante, nível, XP, atributos, grimório e itens lendários."

    width = 800
    height = 440

    def _attributes(self, stats: UserStats, opts: RenderOptions, x: float, y: float) -> str:
        langs = len(stats.languages)
        rows = [
            ("commits", "STR", "Strength", log_score(stats.total_commits, 5000), f"{fmt_int(stats.total_commits)} commits", RUBY),
            ("languages", "INT", "Intellect", min(1, langs / 5) * 0.7 + log_score(stats.total_code_bytes, 5_000_000) * 0.3,
             f"{langs} languages mastered", ARCANE),
            ("stars", "CHA", "Charisma", log_score(stats.total_stars + stats.followers, 2000),
             f"{fmt_compact(stats.total_stars)} stars · {fmt_compact(stats.followers)} followers", GOLD),
            ("prs", "DEX", "Dexterity", log_score(stats.total_prs + stats.streak_days * 5, 1000),
             f"{fmt_int(stats.total_prs)} PRs · {stats.streak_days}d streak", "#22C55E"),
        ]
        rows = [r for r in rows if opts.show(r[0])]
        out = [_heading(x, y, "ATTRIBUTES", 330)]
        for i, (_, abbr, label, norm, detail, color) in enumerate(rows):
            ry = y + 34 + i * 56
            score = max(1, round(3 + 17 * norm))
            out.append(
                f'<polygon points="{x + 22},{ry} {x + 44},{ry + 10} {x + 44},{ry + 30} {x + 22},{ry + 42} {x},{ry + 30} {x},{ry + 10}" '
                f'fill="#0F0C16" stroke="{color}" stroke-width="1.8"/>'
                f'<text x="{x + 22}" y="{ry + 26}" text-anchor="middle" class="r ink" font-size="13" font-weight="700">{abbr}</text>'
                f'<text x="{x + 58}" y="{ry + 14}" class="r ink" font-size="14" font-weight="700">{label}</text>'
                f'<text x="{x + 330}" y="{ry + 14}" text-anchor="end" class="r" font-size="18" font-weight="700" fill="{color}">{score}</text>'
                f'<rect x="{x + 58}" y="{ry + 21}" width="240" height="7" rx="3.5" fill="#2A2336"/>'
                f'<rect class="fill" style="animation-delay:{i * 0.15:.2f}s" x="{x + 58}" y="{ry + 21}" '
                f'width="{max(4, 240 * score / 20):.1f}" height="7" rx="3.5" fill="{color}"/>'
                f'<text x="{x + 58}" y="{ry + 42}" class="s dim" font-size="10.5">{esc(detail)}</text>'
            )
        return "".join(out)

    def _spellbook(self, stats: UserStats, x: float, y: float) -> str:
        out = [_heading(x, y, "SPELLBOOK", 340)]
        if not stats.languages:
            out.append(f'<text x="{x}" y="{y + 36}" class="r dim" font-size="12" font-style="italic">No spells learned yet</text>')
        for i, lang in enumerate(stats.languages[:5]):
            ry = y + 32 + i * 25
            out.append(
                f'<polygon points="{x + 6},{ry - 10} {x + 12},{ry - 4} {x + 6},{ry + 2} {x},{ry - 4}" fill="{esc(lang.color)}" stroke="{GOLD}" stroke-width=".8"/>'
                f'<text x="{x + 20}" y="{ry}" class="r ink" font-size="13">{esc(truncate(lang.name, 18))}</text>'
                f'<rect x="{x + 160}" y="{ry - 7}" width="130" height="5" rx="2.5" fill="#2A2336"/>'
                f'<rect class="fill" style="animation-delay:{0.3 + i * 0.1:.2f}s" x="{x + 160}" y="{ry - 7}" '
                f'width="{max(3, 130 * lang.percentage / 100):.1f}" height="5" rx="2.5" fill="{GOLD}"/>'
                f'<text x="{x + 340}" y="{ry}" text-anchor="end" class="s dim" font-size="11">{lang.percentage:.1f}%</text>'
            )
        return "".join(out)

    def _items(self, stats: UserStats, x: float, y: float) -> str:
        out = [_heading(x, y, "LEGENDARY ITEMS", 340)]
        if not stats.top_repos:
            out.append(f'<text x="{x}" y="{y + 36}" class="r dim" font-size="12" font-style="italic">Inventory empty</text>')
        for i, repo in enumerate(stats.top_repos[:3]):
            ry = y + 32 + i * 24
            out.append(
                f'<path d="M{x + 1},{ry + 1} L{x + 11},{ry - 9} M{x + 3},{ry - 5} L{x + 7},{ry - 1}" stroke="{GOLD}" stroke-width="1.8" stroke-linecap="round"/>'
                f'<text x="{x + 20}" y="{ry}" class="r ink" font-size="13" font-weight="700">{esc(truncate(repo.name, 28))}</text>'
                f'<text x="{x + 340}" y="{ry}" text-anchor="end" class="s gold" font-size="11">★ {esc(fmt_compact(repo.stars))}</text>'
            )
        return "".join(out)

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        w, h = self.width, self.height
        level, xp, low, high = level_info(stats)
        role = CLASSES[archetype(stats)]
        parts = [DEFS, _frame(w, h)]

        name_x = 40
        if opts.show("avatar") and stats.avatar_b64:
            parts.append(
                '<clipPath id="av"><circle cx="74" cy="70" r="36"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="38" y="34" width="72" height="72" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>'
                f'<circle cx="74" cy="70" r="37" fill="none" stroke="{GOLD}" stroke-width="3"/>'
                f'<circle cx="74" cy="70" r="42" fill="none" stroke="{GOLD}" stroke-opacity=".35" stroke-dasharray="2 4"/>'
            )
            name_x = 128
        epithet = opts.custom_title or f"of {stats.location}" if (opts.custom_title or stats.location) else ""
        parts.append(
            f'<text x="{name_x}" y="56" class="r ink" font-size="25" font-weight="700">{esc(truncate(stats.display_name, 30))}</text>'
            f'<text x="{name_x}" y="80" class="r gold" font-size="15" font-style="italic">Level {level} {role}'
            f'{"  ·  " + esc(truncate(epithet, 28)) if epithet else ""}</text>'
        )
        # XP bar
        progress = (xp - low) / max(1, high - low)
        bar_x, bar_w = name_x, w - 40 - name_x
        parts.append(
            f'<rect x="{bar_x}" y="94" width="{bar_w}" height="10" rx="5" fill="#2A2336" stroke="{GOLD}" stroke-opacity=".5"/>'
            f'<rect class="fill" x="{bar_x}" y="94" width="{max(6, bar_w * progress):.1f}" height="10" rx="5" fill="url(#xp)"/>'
            f'<text x="{w - 40}" y="84" text-anchor="end" class="s dim" font-size="10.5">XP {fmt_int(xp)} / {fmt_int(high)}</text>'
        )
        # Level crest top-right
        parts.append(
            f'<polygon class="glint" points="{w - 66},26 {w - 44},36 {w - 44},56 {w - 66},66 {w - 88},56 {w - 88},36" fill="none" stroke="{GOLD}" stroke-width="1.5"/>'
            f'<text x="{w - 66}" y="52" text-anchor="middle" class="r gold" font-size="16" font-weight="700">{level}</text>'
        )

        parts.append(self._attributes(stats, opts, 40, 140))
        right_y = 140
        if opts.show("languages"):
            parts.append(self._spellbook(stats, 410, right_y))
            right_y += 32 + min(5, max(1, len(stats.languages))) * 25 + 22
        if opts.show("top_repos"):
            parts.append(self._items(stats, 410, right_y))
        quest = f"Adventuring for {stats.account_age_years} years · {fmt_int(stats.public_repos)} quests · {fmt_compact(stats.followers)} companions"
        parts.append(f'<text x="{w / 2}" y="{h - 26}" text-anchor="middle" class="r dim" font-size="11" font-style="italic">{esc(quest)}</text>')
        return svg_document(w, h, "".join(parts), style=STYLE, title=f"GitHub stats of @{stats.username}",
                            desc=f"Level {level} {role}: {stats.total_commits} commits, {stats.total_stars} stars")

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        w, h = self.width, 200
        body = (
            DEFS + _frame(w, h)
            + f'<text x="{w / 2}" y="86" text-anchor="middle" class="r" font-size="30" font-weight="700" fill="{RUBY}">{esc(truncate(title, 34))}</text>'
            + f'<text x="{w / 2}" y="120" text-anchor="middle" class="r ink" font-size="14" font-style="italic">'
            + f'The oracle speaks: {esc(truncate(detail, 70))}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        w, h = 540, 64
        text = f"Um viajante chega de {truncate(label, 32)}"
        body = (
            DEFS
            + f'<rect width="{w}" height="{h}" rx="8" fill="url(#vig)" stroke="{GOLD}" stroke-width="2"/>'
            + f'<circle cx="32" cy="32" r="13" fill="none" stroke="{GOLD}" stroke-width="1.5"/>'
            + f'<polygon class="glint" points="32,21 35,32 32,43 29,32" fill="{RUBY}"/>'
            + f'<text x="56" y="38" class="r ink" font-size="15" font-style="italic">{esc(text)}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=text)
