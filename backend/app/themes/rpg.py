import math
from datetime import date, timedelta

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
    ".rise{transform-box:fill-box;transform-origin:bottom;animation:rise 1s ease-out both}"
    "@keyframes rise{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
    ".appear{animation:appear .5s ease-out both}@keyframes appear{from{opacity:0}to{opacity:1}}"
)

TRACK = "#2A2336"
PANEL = "#0F0C16"
HEAT = (TRACK, "#4A3B1C", "#7A6024", "#B08A2C", GOLD)
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
NUMERALS = ("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X")
# (min stars, rarity, color): item rarity of a repository, by stars.
RARITIES = ((500, "Legendary", "#F59E0B"), (100, "Epic", "#C084FC"), (25, "Rare", "#60A5FA"),
            (5, "Uncommon", "#4ADE80"), (0, "Common", INK))


def fit(text: str, max_px: float, size: float) -> str:
    """Truncate `text` so its approximate rendered width stays under `max_px` (bold serif/sans)."""
    text = " ".join((text or "").split())

    def width(chars: str) -> float:
        return sum(size * (0.95 if c in "WMmw@%" else 0.72 if c.isupper() or c.isdigit() else 0.32 if c in "il.,:;|!'" else 0.58)
                   for c in chars)

    if width(text) <= max_px:
        return text
    while text and width(text + "…") > max_px:
        text = text[:-1]
    return text.rstrip() + "…"


def rarity(stars: int) -> tuple[str, str]:
    return next((name, color) for floor, name, color in RARITIES if stars >= floor)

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
    description = ("Ficha de personagem: classe pela linguagem dominante, nível, XP, atributos, grimório e itens lendários. "
                   "layout=full mostra o inventário com o top 10, crônica e diário de missões.")
    layouts = ("compact", "full")

    width = 800
    height = 440
    full_height = 840
    inventory_height = 206  # vertical space the inventory takes in the full layout
    quest_height = 170  # ... and the quest log / favored days row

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
        if not rows and opts.layout == "full":
            out.append(f'<text x="{x}" y="{y + 36}" class="r dim" font-size="12" font-style="italic">Attributes concealed</text>')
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

    def _header(self, stats: UserStats, opts: RenderOptions, level: int, xp: int, low: int, high: int, role: str,
                full: bool = False) -> list[str]:
        w = self.width
        parts = []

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
            f'<text x="{name_x}" y="56" class="r ink" font-size="25" font-weight="700">'
            f'{esc(fit(stats.display_name, w - 140 - name_x, 25) if full else truncate(stats.display_name, 30))}</text>'
            f'<text x="{name_x}" y="80" class="r gold" font-size="15" font-style="italic">Level {level} {role}'
            f'{"  ·  " + esc(fit(epithet, w - 240 - name_x - 7.5 * len(role), 13) if full else truncate(epithet, 28)) if epithet else ""}</text>'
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
        return parts

    def _render_compact(self, stats: UserStats, opts: RenderOptions) -> str:
        w, h = self.width, self.height
        level, xp, low, high = level_info(stats)
        role = CLASSES[archetype(stats)]
        parts = [DEFS, _frame(w, h)]
        parts += self._header(stats, opts, level, xp, low, high, role)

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

    # ------------------------------------------------------------------ full

    def _chronicle(self, stats: UserStats, opts: RenderOptions, x: float, y: float) -> str:
        out = [_heading(x, y, "CHRONICLE", 340)]
        totals = stats.weekday_totals
        peak = WEEKDAYS[max(range(7), key=lambda d: totals[d])] if any(totals) else "None yet"
        cells = [
            ("streak", "LONGEST STREAK", f"{stats.longest_streak_days} days"),
            ("activity", "DEEDS THIS YEAR", fmt_int(stats.contributions_last_year)),
            ("activity", "FAVORED DAY", peak),
            ("forks", "FORKS SPAWNED", fmt_compact(stats.total_forks)),
            ("followers", "COMPANIONS", fmt_compact(stats.followers)),
            ("age", "YEARS ADVENTURING", str(stats.account_age_years)),
        ]
        cells = [c for c in cells if opts.show(c[0])]
        if not cells:
            out.append(f'<text x="{x}" y="{y + 36}" class="r dim" font-size="12" font-style="italic">The chronicle is sealed</text>')
        bw, bh = 110, 42
        for i, (_, label, value) in enumerate(cells):
            bx, by = x + (i % 3) * (bw + 10), y + 20 + (i // 3) * (bh + 8)
            out.append(
                f'<g class="appear" style="animation-delay:{0.4 + i * 0.08:.2f}s">'
                f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="4" fill="{PANEL}" stroke="{GOLD}" stroke-opacity=".35"/>'
                f'<text x="{bx + bw / 2}" y="{by + 20}" text-anchor="middle" class="r gold" font-size="16" font-weight="700">{esc(value)}</text>'
                f'<text x="{bx + bw / 2}" y="{by + 34}" text-anchor="middle" class="s dim" font-size="8.5" letter-spacing=".6">{label}</text></g>'
            )
        return "".join(out)

    def _inventory(self, stats: UserStats, x: float, y: float) -> str:
        width = self.width - 2 * x
        repos = stats.top_repos[:10]
        legend = "".join(
            f'<tspan fill="{color}">◆ {name}</tspan>{"   " if name != "Common" else ""}' for _, name, color in RARITIES
        )
        out = [
            _heading(x, y, "INVENTORY · LEGENDARY ITEMS", width),
            f'<text x="{x + width}" y="{y}" text-anchor="end" class="s" font-size="9.5">{legend}</text>',
        ]
        if not repos:
            out.append(
                f'<rect x="{x}" y="{y + 26}" width="{width}" height="150" rx="6" fill="{PANEL}" stroke="{GOLD}" '
                f'stroke-opacity=".35" stroke-dasharray="4 5"/>'
                f'<text x="{x + width / 2}" y="{y + 96}" text-anchor="middle" class="r ink" font-size="16" font-style="italic">'
                f'The inventory is empty</text>'
                f'<text x="{x + width / 2}" y="{y + 120}" text-anchor="middle" class="r dim" font-size="12" font-style="italic">'
                f'Forge a public repository and it will appear here as your first legendary item</text>'
            )
            return "".join(out)
        col_w = (width - 20) / 2
        for i in range(10):
            cx = x + (i // 5) * (col_w + 20)
            ry = y + 30 + (i % 5) * 31
            if i >= len(repos):
                out.append(
                    f'<rect x="{cx}" y="{ry}" width="{col_w}" height="26" rx="4" fill="none" stroke="{DIM}" '
                    f'stroke-opacity=".3" stroke-dasharray="3 4"/>'
                    f'<text x="{cx + 18}" y="{ry + 17}" text-anchor="middle" class="r dim" font-size="11" opacity=".5">{NUMERALS[i]}</text>'
                    f'<text x="{cx + col_w / 2}" y="{ry + 17}" text-anchor="middle" class="r dim" font-size="11" '
                    f'font-style="italic" opacity=".6">— empty slot —</text>'
                )
                continue
            repo = repos[i]
            name, color = rarity(repo.stars)
            gx, gy = cx + 44, ry + 13
            out.append(
                f'<g class="appear" style="animation-delay:{0.2 + i * 0.07:.2f}s">'
                f'<rect x="{cx}" y="{ry}" width="{col_w}" height="26" rx="4" fill="{PANEL}" stroke="{color}" stroke-opacity=".45"/>'
                f'<rect x="{cx}" y="{ry}" width="3" height="26" rx="1.5" fill="{color}"/>'
                f'<text x="{cx + 18}" y="{ry + 17}" text-anchor="middle" class="r gold" font-size="11.5" font-weight="700">{NUMERALS[i]}</text>'
                f'<polygon points="{gx},{gy - 7} {gx + 6},{gy} {gx},{gy + 7} {gx - 6},{gy}" fill="{esc(repo.language_color)}" '
                f'stroke="{color}" stroke-width="1.2"/>'
                f'<text x="{cx + 58}" y="{ry + 17.5}" class="r" font-size="13" font-weight="700" fill="{color}">'
                f'{esc(fit(repo.name, col_w - 172, 13))}</text>'
                f'<text x="{cx + col_w - 58}" y="{ry + 17}" text-anchor="end" class="s gold" font-size="11">★ {esc(fmt_compact(repo.stars))}</text>'
                f'<text x="{cx + col_w - 10}" y="{ry + 17}" text-anchor="end" class="s dim" font-size="11">⑂ {esc(fmt_compact(repo.forks))}</text>'
                f'<title>{esc(name)} · {esc(truncate(repo.name, 60))}</title></g>'
            )
        return "".join(out)

    def _quest_log(self, stats: UserStats, x: float, y: float) -> str:
        """12-week contribution grid (one column per week, Mon..Sun rows)."""
        activity = stats.recent_activity
        out = [_heading(x, y, "QUEST LOG", 330)]
        if not activity:
            out.append(f'<text x="{x}" y="{y + 36}" class="r dim" font-size="12" font-style="italic">No quests recorded yet</text>')
            return "".join(out)
        try:
            end = date.fromisoformat(stats.recent_activity_end) if stats.recent_activity_end else date.today()
        except ValueError:
            end = date.today()
        start = end - timedelta(days=len(activity) - 1)
        first_monday = start - timedelta(days=start.weekday())
        peak = max(activity) or 1
        cell, gap = 12, 3
        gx, gy = x + 18, y + 24
        for row, label in ((0, "M"), (2, "W"), (4, "F"), (6, "S")):
            out.append(f'<text x="{x}" y="{gy + row * (cell + gap) + 10}" class="s dim" font-size="8.5">{label}</text>')
        columns = 0
        for i, count in enumerate(activity):
            day = start + timedelta(days=i)
            col = (day - first_monday).days // 7
            columns = max(columns, col + 1)
            level = 0 if count == 0 else min(4, 1 + int(3 * count / peak))
            out.append(
                f'<rect x="{gx + col * (cell + gap)}" y="{gy + day.weekday() * (cell + gap)}" width="{cell}" height="{cell}" '
                f'rx="2" fill="{HEAT[level]}"/>'
            )
        grid_w = columns * (cell + gap) - gap
        tx = gx + grid_w + 16
        active = sum(1 for d in activity if d > 0)
        out.append(
            f'<text x="{tx}" y="{gy + 12}" class="s dim" font-size="9" letter-spacing=".6">DAYS ON QUEST</text>'
            f'<text x="{tx}" y="{gy + 34}" class="r gold" font-size="20" font-weight="700">{active}'
            f'<tspan class="dim" font-size="12"> / {len(activity)}</tspan></text>'
            f'<text x="{tx}" y="{gy + 60}" class="s dim" font-size="9" letter-spacing=".6">BEST DAY</text>'
            f'<text x="{tx}" y="{gy + 78}" class="r ink" font-size="14" font-weight="700">{max(activity)} deeds</text>'
            + "".join(f'<rect x="{tx + k * 13}" y="{gy + 92}" width="10" height="10" rx="2" fill="{HEAT[k]}"/>' for k in range(5))
        )
        return "".join(out)

    def _favored_days(self, stats: UserStats, x: float, y: float) -> str:
        totals = stats.weekday_totals
        out = [_heading(x, y, "FAVORED DAYS", 340)]
        if not any(totals):
            out.append(f'<text x="{x}" y="{y + 36}" class="r dim" font-size="12" font-style="italic">The calendar holds no tales yet</text>')
            return "".join(out)
        top = max(totals)
        peak = totals.index(top)
        slot, bar_w, max_h, base = 340 / 7, 26, 72, y + 108
        for d, total in enumerate(totals):
            bx = x + d * slot + (slot - bar_w) / 2
            bh = max(2, max_h * total / top)
            color = GOLD if d == peak else ARCANE
            out.append(
                f'<rect x="{bx:.1f}" y="{base - max_h}" width="{bar_w}" height="{max_h}" rx="3" fill="{TRACK}" fill-opacity=".6"/>'
                f'<rect class="rise" style="animation-delay:{0.3 + d * 0.06:.2f}s" x="{bx:.1f}" y="{base - bh:.1f}" '
                f'width="{bar_w}" height="{bh:.1f}" rx="3" fill="{color}" fill-opacity="{1 if d == peak else 0.7}"/>'
                f'<text x="{bx + bar_w / 2:.1f}" y="{base - max_h - 6}" text-anchor="middle" class="s {"gold" if d == peak else "dim"}" '
                f'font-size="9.5">{esc(fmt_compact(total))}</text>'
                f'<text x="{bx + bar_w / 2:.1f}" y="{base + 14}" text-anchor="middle" class="r {"gold" if d == peak else "ink"}" '
                f'font-size="11" font-weight="{700 if d == peak else 400}">{WEEKDAYS[d][:3]}</text>'
            )
        return "".join(out)

    def _render_full(self, stats: UserStats, opts: RenderOptions) -> str:
        w = self.width
        show_inventory = opts.show("top_repos")
        h = (self.full_height - (0 if show_inventory else self.inventory_height)
             - (0 if opts.show("activity") else self.quest_height))
        level, xp, low, high = level_info(stats)
        role = CLASSES[archetype(stats)]
        parts = [DEFS, _frame(w, h)]
        parts += self._header(stats, opts, level, xp, low, high, role, full=True)

        parts.append(self._attributes(stats, opts, 40, 140))
        if opts.show("languages"):
            parts.append(self._spellbook(stats, 410, 140))
            parts.append(self._chronicle(stats, opts, 410, 306 if stats.languages else 216))
        else:
            parts.append(self._chronicle(stats, opts, 410, 140))

        y = 446
        if show_inventory:
            parts.append(self._inventory(stats, 40, y))
            y += self.inventory_height
        if opts.show("activity"):
            parts.append(self._quest_log(stats, 40, y))
            parts.append(self._favored_days(stats, 410, y))

        quest = (f"Adventuring for {stats.account_age_years} years · {fmt_int(stats.public_repos)} quests · "
                 f"{fmt_compact(stats.followers)} companions · {fmt_int(stats.total_issues)} curses lifted")
        parts.append(f'<text x="{w / 2}" y="{h - 26}" text-anchor="middle" class="r dim" font-size="11" font-style="italic">{esc(quest)}</text>')
        return svg_document(w, h, "".join(parts), style=STYLE, title=f"GitHub stats of @{stats.username}",
                            desc=f"Level {level} {role}: top {len(stats.top_repos[:10])} repositories, "
                                 f"{stats.total_commits} commits, {stats.total_stars} stars")

    # ------------------------------------------------------------------ API

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        if opts.layout == "full":
            return self._render_full(stats, opts)
        return self._render_compact(stats, opts)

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
