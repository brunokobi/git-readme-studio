"""Animated "snake eats your contributions" card.

Pure SVG + CSS keyframes (works inside a README image): the contribution calendar is
drawn as a grid, a snake walks a greedy path through every day that has contributions,
and each cell fades out at the moment the head passes over it.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from ..i18n import fit, pick, text_units
from ..models import UserStats
from .base import fit_name, name_of, name_width  # never cut the owner's name or login
from .base import MONO, SANS, RenderOptions, esc, fmt_int, svg_document
from .effects import digital_rain

# HUD strings shared by the snake and every mini-game in games.py.
TEXT: dict[str, dict[str, str]] = {
    "en": {
        "title": "SNAKE",
        "contributions": "{n} contributions · {w} weeks",
        "active": "{n} active days",
        "streak": "best streak {best}d · current {cur}d",
        "less": "Less", "more": "More",
        "empty": "Nothing to eat yet. Push some commits!",
        "svg_title": "Contribution snake of @{user}",
        "desc": "A snake eats {n} contributions from the last {d} days",
    },
    "pt": {
        "title": "COBRINHA",
        "contributions": "{n} contribuições · {w} semanas",
        "active": "{n} dias ativos",
        "streak": "melhor sequência {best}d · atual {cur}d",
        "less": "Menos", "more": "Mais",
        "empty": "Nada para comer ainda. Manda uns commits!",
        "svg_title": "Cobrinha das contribuições de @{user}",
        "desc": "Uma cobrinha come {n} contribuições dos últimos {d} dias",
    },
    "de": {
        "title": "SNAKE",
        "contributions": "{n} Beiträge · {w} Wochen",
        "active": "{n} aktive Tage",
        "streak": "längste Serie {best} T. · aktuell {cur} T.",
        "less": "Weniger", "more": "Mehr",
        "empty": "Noch nichts zu fressen. Pushe ein paar Commits!",
        "svg_title": "Beitrags-Snake von @{user}",
        "desc": "Eine Schlange frisst {n} Beiträge der letzten {d} Tage",
    },
    "hi": {
        "title": "स्नेक",
        "contributions": "{n} योगदान · {w} सप्ताह",
        "active": "{n} सक्रिय दिन",
        "streak": "सबसे लंबी स्ट्रीक {best} दिन · मौजूदा {cur} दिन",
        "less": "कम", "more": "ज़्यादा",
        "empty": "अभी खाने को कुछ नहीं। कुछ कमिट पुश करें!",
        "svg_title": "@{user} के योगदान वाला स्नेक",
        "desc": "एक साँप पिछले {d} दिनों के {n} योगदान खाता है",
    },
    "zh": {
        "title": "贪吃蛇",
        "contributions": "{n} 次贡献 · {w} 周",
        "active": "{n} 个活跃日",
        "streak": "最长连续 {best} 天 · 当前 {cur} 天",
        "less": "少", "more": "多",
        "empty": "还没有可吃的，快去推送提交吧！",
        "svg_title": "@{user} 的贡献贪吃蛇",
        "desc": "一条蛇吃掉了最近 {d} 天的 {n} 次贡献",
    },
    "ja": {
        "title": "スネーク",
        "contributions": "{n} 件の貢献 · {w} 週",
        "active": "活動日 {n} 日",
        "streak": "最長連続 {best} 日 · 現在 {cur} 日",
        "less": "少", "more": "多",
        "empty": "まだ食べるものがない。コミットをプッシュしよう！",
        "svg_title": "@{user} のコントリビューション・スネーク",
        "desc": "ヘビが直近 {d} 日間の {n} 件の貢献を食べる",
    },
}


def hud(lang: str) -> dict[str, str]:
    return pick(TEXT, lang)

SERIF = "'Palatino Linotype','Book Antiqua',Palatino,Georgia,serif"
CUTE = "'Nunito','Quicksand','Varela Round','Trebuchet MS'," + SANS  # same stack as themes/kawaii_pink.py

MARGIN = 34
MAX_STEP = 26  # short calendars (REST fallback, ~13 weeks) get bigger cells instead of a narrow strip
SEGMENTS = 5  # head + body


@dataclass(frozen=True)
class SnakePalette:
    bg: str
    border: str
    text: str
    sub: str
    empty: str
    levels: tuple[str, str, str, str]
    head: str
    body: str
    font: str = SANS


PALETTES: dict[tuple[str, str], SnakePalette] = {
    ("matrix_8bit", "dark"): SnakePalette("#050505", "#00FF41", "#00FF41", "#008F11", "#0A1F0A",
                                          ("#00440F", "#007A1C", "#00B82B", "#00FF41"), "#D1FFD6", "#00FF41", MONO),
    ("neon_sunset", "dark"): SnakePalette("#1A0B2E", "#00F5D4", "#FFFFFF", "#00F5D4", "#2A1240",
                                          ("#5B1E63", "#A0236E", "#FF2A85", "#FF8C42"), "#00F5D4", "#00F5D4"),
    ("rpg", "dark"): SnakePalette("#16131E", "#D4AF37", "#E8DCC0", "#A89F8A", "#241E30",
                                  ("#3A2F1A", "#7A6220", "#B8942C", "#D4AF37"), "#EF4444", "#3B82F6", SERIF),
    ("arcade", "dark"): SnakePalette("#0B0E2D", "#00E5FF", "#FFD700", "#6B7AB8", "#1B2155",
                                     ("#1F4E79", "#00A3C4", "#00E5FF", "#FFD700"), "#FF3366", "#FFD700", MONO),
    ("scifi_hud", "dark"): SnakePalette("#1C211F", "#090B0A", "#F28C28", "#A99F8A", "#221E1A",
                                        ("#5A3414", "#9A5418", "#D9761F", "#FFA040"), "#F28C28", "#6FB7C4", MONO),
    ("tcg_card", "dark"): SnakePalette("#12141C", "#F59E0B", "#F1F5F9", "#94A3B8", "#1E2230",
                                       ("#4C1D95", "#7C3AED", "#A855F7", "#F59E0B"), "#FACC15", "#F59E0B"),
    ("anime", "dark"): SnakePalette("#03060F", "#38BDF8", "#F0F9FF", "#7FA6C9", "#0B1A33",
                                    ("#0B3A66", "#1D6FB8", "#38BDF8", "#BAE6FD"), "#38BDF8", "#A855F7"),
    ("football_manager", "dark"): SnakePalette("#08110C", "#22C55E", "#FACC15", "#9FB7A8", "#123224",
                                               ("#14532D", "#15803D", "#22C55E", "#EAB308"), "#F8FAFC", "#EAB308"),
    ("fluent", "dark"): SnakePalette("#1B1A19", "#3B3A39", "#F3F2F1", "#C8C6C4", "#2D2C2B",
                                     ("#0B3A5E", "#0F5A94", "#1F7FD1", "#2899F5"), "#F3F2F1", "#2899F5"),
    ("fluent", "light"): SnakePalette("#FFFFFF", "#EDEBE9", "#323130", "#605E5C", "#EDEBE9",
                                      ("#C7E0F4", "#71AFE5", "#2B88D8", "#0078D4"), "#323130", "#0078D4"),
    ("material", "dark"): SnakePalette("#131314", "#3C4043", "#E3E3E3", "#A8ABB0", "#2D2F31",
                                       ("#1E3A5F", "#2B5797", "#4285F4", "#8AB4F8"), "#EA4335", "#FBBC05"),
    ("material", "light"): SnakePalette("#FFFFFF", "#DADCE0", "#202124", "#5F6368", "#F1F3F4",
                                        ("#D2E3FC", "#8AB4F8", "#4285F4", "#1A73E8"), "#EA4335", "#34A853"),
    ("kawaii_pink", "light"): SnakePalette("#FFF0F6", "#F5B0CD", "#7A2950", "#B05A88", "#FFE1EE",
                                           ("#FFC4DC", "#FF96C2", "#FF5FA2", "#E7337F"), "#FF4F98", "#A77BE0", CUTE),
    ("kawaii_pink", "dark"): SnakePalette("#2A0F26", "#80406F", "#FFE3F0", "#E3A8C8", "#41183A",
                                          ("#74305F", "#A93F84", "#E35A9F", "#FF8FC7"), "#FF7DB8", "#C9A2FF", CUTE),
    ("minimal", "light"): SnakePalette("#FFFFFF", "#E5E7EB", "#111827", "#6B7280", "#EEF2F6",
                                       ("#C7D2DE", "#8FA3B8", "#4B6584", "#1E293B"), "#1E293B", "#4B6584"),
    ("minimal", "dark"): SnakePalette("#0D1117", "#30363D", "#E6EDF3", "#8B949E", "#161B22",
                                      ("#21364D", "#2F5A85", "#4F86BF", "#9CC3EE"), "#E6EDF3", "#4F86BF"),
}


def palette_for(theme_id: str, mode: str) -> SnakePalette:
    return PALETTES.get((theme_id, mode)) or PALETTES.get((theme_id, "dark")) or PALETTES[("arcade", "dark")]


def _grid(stats: UserStats) -> tuple[list[tuple[int, int, int]], int]:
    """(col, row, count) per day, GitHub-style: columns are weeks, rows Sunday..Saturday."""
    days = stats.calendar
    try:
        end = date.fromisoformat(stats.calendar_end) if stats.calendar_end else date.today()
    except ValueError:
        end = date.today()
    start = end - timedelta(days=len(days) - 1)
    first_sunday = start - timedelta(days=(start.weekday() + 1) % 7)
    cells = []
    for i, count in enumerate(days):
        day = start + timedelta(days=i)
        cells.append(((day - first_sunday).days // 7, (day.weekday() + 1) % 7, count))
    columns = max((c for c, _, _ in cells), default=-1) + 1
    return cells, columns


def plan_path(targets: set[tuple[int, int]], start: tuple[int, int]) -> tuple[list[tuple[int, int, int]], dict[tuple[int, int], int]]:
    """Greedy walk (nearest target first, horizontal then vertical).

    Returns the corner waypoints as (step, col, row) and the step at which each target is eaten.
    Cells crossed on the way are eaten too.
    """
    remaining = set(targets)
    col, row = start
    t = 0
    eaten: dict[tuple[int, int], int] = {}
    points = [(0, col, row)]

    def walk(dc: int, dr: int, n: int) -> None:
        nonlocal col, row, t
        for _ in range(n):
            col, row, t = col + dc, row + dr, t + 1
            if (col, row) in remaining:
                remaining.discard((col, row))
                eaten[(col, row)] = t
        points.append((t, col, row))

    while remaining:
        tc, tr = min(remaining, key=lambda p: (abs(p[0] - col) + abs(p[1] - row), p[0], p[1]))
        if tc != col:
            walk(1 if tc > col else -1, 0, abs(tc - col))
        if tr != row:
            walk(0, 1 if tr > row else -1, abs(tr - row))
    return points, eaten


def render_snake(stats: UserStats, theme_id: str, opts: RenderOptions) -> str:
    pal = palette_for(theme_id, opts.mode)
    w = 800
    cells, columns = _grid(stats)
    # leave room on the left for the snake waiting to enter (2 cells)
    step = min(MAX_STEP, (w - 2 * MARGIN) / (max(1, columns) + 2))
    step = round(step, 2)
    gap = max(2, round(step * 0.2))
    cell = round(step - gap, 2)
    grid_w = max(1, columns) * step - gap
    x0 = (w - grid_w + 2 * step) / 2
    y0 = 66
    h = round(y0 + 7 * step - gap + 52)
    left, right = MARGIN, w - MARGIN

    level_of = {}
    active = [c for c in cells if c[2] > 0]
    peak = max((c[2] for c in active), default=1)
    for col, row, count in active:
        level_of[(col, row)] = min(3, int(4 * count / (peak + 1)))

    total = sum(c[2] for c in cells)
    tx = hud(opts.lang)
    title = opts.custom_title or tx["title"]
    header = (
        f'<text x="{left}" y="34"{fit_name(f"{fit(title.upper(), 20)} // @{stats.username}", right - left - 150, 15, bold=True)} '
        f'font-weight="700" fill="{pal.text}">'
        f'{esc(fit(title.upper(), 20))} <tspan fill="{pal.sub}" font-weight="400">// @{esc(stats.username)}</tspan></text>'
        f'<text x="{right}" y="34" text-anchor="end" font-size="12" fill="{pal.sub}">'
        f'{esc(tx["contributions"].format(n=fmt_int(total), w=len(stats.calendar) // 7))}</text>'
    )
    body = [
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="{pal.bg}" stroke="{pal.border}" stroke-width="2"/>',
        digital_rain(stats.username, 3, 3, w - 6, h - 6, opacity=.2) if theme_id == "matrix_8bit" else "",
        f'<g font-family="{esc(pal.font)}">{header}',
    ]
    style = []

    # Empty grid -------------------------------------------------------------
    body.append("".join(
        f'<rect x="{x0 + c * step:g}" y="{y0 + r * step:g}" width="{cell}" height="{cell}" rx="2" fill="{pal.empty}"/>'
        for c, r, _ in cells
    ))

    if not active:
        cy = y0 + (7 * step - gap) / 2
        unit = 8.6 if pal.font == MONO else 7.6
        tw = text_units(tx["empty"]) * unit * (1.12 if opts.lang == "hi" else 1) + 32
        body.append(f'<rect x="{w / 2 - tw / 2:g}" y="{cy - 20:g}" width="{tw:g}" height="30" rx="8" fill="{pal.bg}" '
                    f'fill-opacity=".92" stroke="{pal.border}" stroke-opacity=".6"/>'
                    f'<text x="{w / 2}" y="{cy:g}" text-anchor="middle" font-size="14" fill="{pal.sub}">'
                    f'{esc(tx["empty"])}</text></g>')
        return svg_document(w, h, "".join(body), style="", title=tx["svg_title"].format(user=stats.username))

    points, eaten = plan_path(set(level_of), (-2, 0))
    steps = points[-1][0] + SEGMENTS + 6  # leave the tail time to finish, then pause a bit
    step_time = max(0.04, min(0.11, 70 / steps))
    duration = steps * step_time

    def pct(step: int) -> float:
        return step / steps * 100

    # Cells that get eaten ------------------------------------------------------
    groups: dict[float, str] = {}
    colored = []
    for (c, r), level in level_of.items():
        p = round(pct(eaten[(c, r)]), 1)
        cls = groups.setdefault(p, f"e{len(groups)}")
        colored.append(
            f'<rect class="{cls}" x="{x0 + c * step:g}" y="{y0 + r * step:g}" width="{cell}" height="{cell}" rx="2" '
            f'fill="{pal.levels[level]}"/>'
        )
    for p, cls in groups.items():
        style.append(
            f".{cls}{{animation:{cls} {duration:.2f}s linear infinite}}"
            f"@keyframes {cls}{{0%,{p}%{{opacity:1}}{min(100, p + 0.1):.1f}%,99.9%{{opacity:0}}100%{{opacity:1}}}}"
        )
    body.append("".join(colored))

    # Snake ------------------------------------------------------------------
    frames = "".join(
        f"{pct(t):.2f}%{{transform:translate({x0 + c * step:g}px,{y0 + r * step:g}px)}}" for t, c, r in points
    )
    end_t, end_c, end_r = points[-1]
    frames += f"100%{{transform:translate({x0 + end_c * step:g}px,{y0 + end_r * step:g}px)}}"
    style.append(f"@keyframes snake{{{frames}}}")
    style.append(f".sn{{animation:snake {duration:.2f}s linear infinite both}}")
    for i in range(SEGMENTS - 1, -1, -1):
        size = cell - (1 if i else 0) - i * 0.6
        offset = (cell - size) / 2
        color = pal.head if i == 0 else pal.body
        opacity = 1 - i * 0.12
        # The transform attribute is where the snake rests when animations are off (reduced motion);
        # the CSS animation overrides it while running.
        body.append(
            f'<g class="sn" style="animation-delay:{i * step_time:.3f}s" '
            f'transform="translate({x0 - 2 * step:g},{y0 + i * step:g})">'
            f'<rect x="{offset:.1f}" y="{offset:.1f}" width="{size:.1f}" height="{size:.1f}" rx="{3 if i == 0 else 2}" '
            f'fill="{color}" fill-opacity="{opacity:.2f}"/></g>'
        )

    # Footer -----------------------------------------------------------------
    legend_x = right - 5 * 15 - 30
    fy = h - 20
    footer = f'{tx["active"].format(n=len(active))} · {tx["streak"].format(best=stats.longest_streak_days, cur=stats.streak_days)}'
    body.append(
        f'<text x="{left}" y="{fy}" font-size="11" fill="{pal.sub}">{esc(fit(footer, 92))}</text>'
        + legend(legend_x, fy, pal, tx)
        + "</g>"
    )
    return svg_document(w, h, "".join(body), style="".join(style),
                        title=tx["svg_title"].format(user=stats.username),
                        desc=tx["desc"].format(n=fmt_int(total), d=len(stats.calendar)))


def legend(x: float, y: float, pal: SnakePalette, tx: dict[str, str]) -> str:
    """'Less ■■■■■ More' scale at the bottom right; x is the first swatch."""
    return (
        f'<text x="{x - 6:g}" y="{y}" text-anchor="end" font-size="11" fill="{pal.sub}">{esc(tx["less"])}</text>'
        + "".join(
            f'<rect x="{x + k * 15:g}" y="{y - 10}" width="11" height="11" rx="2" fill="{(pal.empty, *pal.levels)[k]}"/>'
            for k in range(5)
        )
        + f'<text x="{x + 5 * 15 + 2:g}" y="{y}" font-size="11" fill="{pal.sub}">{esc(tx["more"])}</text>'
    )
