"""Contribution mini-games: one per theme, all drawn over the contribution calendar.

Every game is pure SVG + CSS keyframes (safe inside a README image) and loops forever:

- matrix_8bit / arcade -> Snake (see snake.py)
- neon_sunset          -> Night Drive: a neon car cruises lane by lane, picking up every day
- rpg                  -> Treasure Hunt: a hero walks the dungeon collecting gold and gems
- scifi_hud            -> Space Defense: a fighter sweeps the columns, lasering active days
- tcg_card             -> Memory Duel: face-down cards flip in a wave, revealing the year
- football_manager     -> Dribble: a ball runs through every active day, then GOAL!
- fluent               -> Minesweeper: a click reveals the board in a flood
- material             -> Breakout: paddle and ball clear the board column by column

With prefers-reduced-motion every game rests on a readable, fully revealed board.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..models import UserStats
from .base import RenderOptions, esc, fmt_int, svg_document, truncate
from .snake import SnakePalette, _grid, palette_for, plan_path, render_snake

W = 800
MARGIN = 34
MAX_STEP = 26
FADE = ".fx{transform-box:fill-box;transform-origin:center}"


@dataclass
class Board:
    stats: UserStats
    pal: SnakePalette
    cells: list[tuple[int, int, int]]
    columns: int
    step: float
    gap: float
    cell: float
    x0: float
    y0: float
    grid_h: float
    level_of: dict[tuple[int, int], int]
    total: int

    def x(self, col: float) -> float:
        return round(self.x0 + col * self.step, 2)

    def y(self, row: float) -> float:
        return round(self.y0 + row * self.step, 2)

    @property
    def active(self) -> list[tuple[int, int]]:
        return list(self.level_of)

    def color(self, key: tuple[int, int]) -> str:
        level = self.level_of.get(key)
        return self.pal.empty if level is None else self.pal.levels[level]


def _board(stats: UserStats, theme_id: str, opts: RenderOptions, lead_cells: float = 2) -> Board:
    pal = palette_for(theme_id, opts.mode)
    cells, columns = _grid(stats)
    step = round(min(MAX_STEP, (W - 2 * MARGIN) / (max(1, columns) + lead_cells)), 2)
    gap = max(2, round(step * 0.2))
    cell = round(step - gap, 2)
    grid_w = max(1, columns) * step - gap
    x0 = (W - grid_w + lead_cells * step) / 2
    active = [c for c in cells if c[2] > 0]
    peak = max((c[2] for c in active), default=1)
    level_of = {(c, r): min(3, int(4 * n / (peak + 1))) for c, r, n in active}
    return Board(stats, pal, cells, columns, step, gap, cell, x0, 66, 7 * step - gap, level_of,
                 sum(n for _, _, n in cells))


def _frame(b: Board, h: float, title: str, right: str, footer: str, legend: bool = True, extra_bg: str = "") -> list[str]:
    pal = b.pal
    out = [
        f'<rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="14" fill="{pal.bg}" stroke="{pal.border}" stroke-width="2"/>',
        extra_bg,
        f'<g font-family="{esc(pal.font)}">',
        f'<text x="{MARGIN}" y="34" font-size="15" font-weight="700" fill="{pal.text}">{esc(truncate(title.upper(), 22))} '
        f'<tspan fill="{pal.sub}" font-weight="400">// @{esc(truncate(b.stats.username, 24))}</tspan></text>'
        f'<text x="{W - MARGIN}" y="34" text-anchor="end" font-size="12" fill="{pal.sub}">{esc(right)}</text>',
    ]
    fy = h - 20
    out.append(f'<text x="{MARGIN}" y="{fy}" font-size="11" fill="{pal.sub}">{esc(footer)}</text>')
    if legend:
        lx = W - MARGIN - 5 * 15 - 30
        out.append(
            f'<text x="{lx - 6}" y="{fy}" text-anchor="end" font-size="11" fill="{pal.sub}">Less</text>'
            + "".join(f'<rect x="{lx + k * 15}" y="{fy - 10}" width="11" height="11" rx="2" fill="{(pal.empty, *pal.levels)[k]}"/>'
                      for k in range(5))
            + f'<text x="{lx + 77}" y="{fy}" font-size="11" fill="{pal.sub}">More</text>'
        )
    out.append("</g>")
    return out


def _empty(b: Board, h: float, parts: list[str], message: str) -> str:
    tw = len(message) * 7.4 + 32
    parts.append(f'<rect x="{W / 2 - tw / 2:g}" y="{b.y0 + b.grid_h / 2 - 20:g}" width="{tw:g}" height="30" rx="8" '
                 f'fill="{b.pal.bg}" fill-opacity=".92" stroke="{b.pal.border}" stroke-opacity=".6"/>')
    parts.append(f'<text x="{W / 2}" y="{b.y0 + b.grid_h / 2}" text-anchor="middle" font-family="{esc(b.pal.font)}" '
                 f'font-size="14" fill="{b.pal.sub}">{esc(message)}</text>')
    return svg_document(W, round(h), "".join(parts), style="", title=f"Contribution game of @{b.stats.username}")


def _vanish(times: dict[tuple[int, int], float], prefix: str, duration: float) -> tuple[dict[tuple[int, int], str], str]:
    """Group cells by the % of the loop at which they disappear; one keyframe per group."""
    groups: dict[float, str] = {}
    cls_of = {}
    for key, pct in times.items():
        p = round(min(99.0, pct), 1)
        cls_of[key] = groups.setdefault(p, f"{prefix}{len(groups)}")
    css = "".join(
        f".{cls}{{animation:{cls} {duration:.2f}s linear infinite}}"
        f"@keyframes {cls}{{0%,{p}%{{opacity:1}}{p + 0.4:.1f}%,99.6%{{opacity:0}}100%{{opacity:1}}}}"
        for p, cls in groups.items()
    )
    return cls_of, css


def _appear(times: dict[tuple[int, int], float], prefix: str, duration: float) -> tuple[dict[tuple[int, int], str], str]:
    """Inverse of _vanish for covers that start hidden (opacity 0 attribute) and show until `pct`."""
    groups: dict[float, str] = {}
    cls_of = {}
    for key, pct in times.items():
        p = round(min(99.0, pct), 1)
        cls_of[key] = groups.setdefault(p, f"{prefix}{len(groups)}")
    css = "".join(
        f".{cls}{{animation:{cls} {duration:.2f}s linear infinite both}}"
        f"@keyframes {cls}{{0%,{p}%{{opacity:1}}{p + 0.6:.1f}%,99.6%{{opacity:0}}100%{{opacity:1}}}}"
        for p, cls in groups.items()
    )
    return cls_of, css


def _cells(b: Board, cls_of: dict[tuple[int, int], str] | None = None, shape: str = "rect") -> str:
    out = []
    for c, r, _ in b.cells:
        key = (c, r)
        cls = f' class="{cls_of[key]}"' if cls_of and key in cls_of else ""
        if shape == "coin" and key in b.level_of:
            continue
        out.append(f'<rect{cls} x="{b.x(c)}" y="{b.y(r)}" width="{b.cell}" height="{b.cell}" rx="2" fill="{b.color(key)}"/>')
    return "".join(out)


def _sprite_frames(b: Board, points: list[tuple[int, float, float]], steps: int, name: str, dx: float = 0, dy: float = 0,
                   extra: dict[int, str] | None = None) -> str:
    frames = []
    for t, c, r in points:
        tr = f"translate({b.x(c) + dx:g}px,{b.y(r) + dy:g}px)"
        if extra and t in extra:
            tr += " " + extra[t]
        frames.append(f"{t / steps * 100:.2f}%{{transform:{tr}}}")
    _, c, r = points[-1]
    last = f"translate({b.x(c) + dx:g}px,{b.y(r) + dy:g}px)"
    if extra and points[-1][0] in extra:
        last += " " + extra[points[-1][0]]
    frames.append(f"100%{{transform:{last}}}")
    return f"@keyframes {name}{{{''.join(frames)}}}"


# --------------------------------------------------------------------------- Night Drive (neon_sunset)


def _night_drive(stats: UserStats, opts: RenderOptions) -> str:
    b = _board(stats, "neon_sunset", opts)
    h = b.y0 + b.grid_h + 54
    pal = b.pal
    horizon = (
        '<defs><linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF8C42"/>'
        '<stop offset="1" stop-color="#FF2A85"/></linearGradient></defs>'
        f'<circle cx="{W / 2}" cy="{h - 4}" r="64" fill="url(#sun)" opacity=".13"/>'
        + "".join(f'<line x1="16" y1="{h - 8 - i * 9}" x2="{W - 16}" y2="{h - 8 - i * 9}" stroke="#FF2A85" stroke-opacity=".08"/>'
                  for i in range(4))
    )
    parts = _frame(b, h, opts.custom_title or "NIGHT DRIVE", f"{fmt_int(b.total)} contributions · {len(stats.calendar) // 7} weeks",
                   f"{len(b.active)} pickups · best streak {stats.longest_streak_days}d · current {stats.streak_days}d", extra_bg=horizon)
    if not b.active:
        return _empty(b, h, parts, "Empty streets tonight. Push some commits!")
    # Serpentine through the rows that have something to pick up.
    rows = sorted({r for _, r in b.active})
    points: list[tuple[int, float, float]] = [(0, -2, rows[0])]
    flips: dict[int, str] = {0: "scaleX(1)"}
    t, col, eaten = 0, -2, {}
    for i, row in enumerate(rows):
        target = b.columns if i % 2 == 0 else -1
        if points[-1][2] != row:
            t += abs(points[-1][2] - row)
            points.append((t, col, row))
            flips[t] = "scaleX(1)" if i % 2 == 0 else "scaleX(-1)"
        direction = 1 if target > col else -1
        for c in range(col + direction, target + direction, direction):
            t += 1
            if (c, row) in b.level_of:
                eaten[(c, row)] = t
        col = target
        points.append((t, col, row))
        flips[t] = "scaleX(1)" if i % 2 == 0 else "scaleX(-1)"
    steps = t + 6
    step_time = max(0.03, min(0.09, 60 / steps))
    duration = steps * step_time
    cls_of, css = _vanish({k: v / steps * 100 for k, v in eaten.items()}, "d", duration)
    parts.append(_cells(b, cls_of))
    half = b.cell / 2
    car = (
        f'<g class="car" transform="translate({b.x(-2) + half:g},{b.y(rows[0]) + half:g})">'
        f'<rect x="{-b.cell * 0.9:.1f}" y="{-b.cell * 0.42:.1f}" width="{b.cell * 1.8:.1f}" height="{b.cell * 0.84:.1f}" rx="{b.cell * 0.3:.1f}" fill="{pal.head}"/>'
        f'<rect x="{-b.cell * 0.15:.1f}" y="{-b.cell * 0.3:.1f}" width="{b.cell * 0.5:.1f}" height="{b.cell * 0.6:.1f}" rx="2" fill="#1A0B2E" opacity=".75"/>'
        f'<rect x="{b.cell * 0.7:.1f}" y="{-b.cell * 0.36:.1f}" width="{b.cell * 0.2:.1f}" height="{b.cell * 0.22:.1f}" fill="#FFF7AE"/>'
        f'<rect x="{b.cell * 0.7:.1f}" y="{b.cell * 0.14:.1f}" width="{b.cell * 0.2:.1f}" height="{b.cell * 0.22:.1f}" fill="#FFF7AE"/>'
        f'<rect x="{-b.cell * 3.2:.1f}" y="{-b.cell * 0.12:.1f}" width="{b.cell * 2.3:.1f}" height="{b.cell * 0.24:.1f}" fill="#FF2A85" opacity=".55"/></g>'
    )
    parts.append(car)
    css += _sprite_frames(b, points, steps, "drive", half, half, flips)
    css += f".car{{animation:drive {duration:.2f}s linear infinite both}}"
    return svg_document(W, round(h), "".join(parts), style=css, title=f"Night Drive with @{stats.username}'s contributions",
                        desc=f"A neon car picks up {b.total} contributions")


# --------------------------------------------------------------------------- Treasure Hunt (rpg)


def _treasure_hunt(stats: UserStats, opts: RenderOptions) -> str:
    b = _board(stats, "rpg", opts)
    h = b.y0 + b.grid_h + 54
    gold_total = sum(n for _, _, n in b.cells)
    parts = _frame(b, h, opts.custom_title or "TREASURE HUNT", f"{fmt_int(gold_total)} gold · {len(stats.calendar) // 7} weeks",
                   f"{len(b.active)} chests · best streak {stats.longest_streak_days}d · current {stats.streak_days}d", legend=False)
    # stone floor
    parts.append("".join(
        f'<rect x="{b.x(c)}" y="{b.y(r)}" width="{b.cell}" height="{b.cell}" rx="1" fill="{b.pal.empty}" stroke="#000" stroke-opacity=".35"/>'
        for c, r, _ in b.cells
    ))
    if not b.active:
        return _empty(b, h, parts, "The dungeon is empty. Go on a quest (push commits)!")
    points, eaten = plan_path(set(b.level_of), (-2, 0))
    steps = points[-1][0] + 6
    step_time = max(0.04, min(0.11, 70 / steps))
    duration = steps * step_time
    cls_of, css = _vanish({k: v / steps * 100 for k, v in eaten.items()}, "g", duration)
    loot = ("#B87333", "#C0C0C0", "#D4AF37", "#EF4444")  # copper, silver, gold, ruby
    half = b.cell / 2
    items = []
    for (c, r), level in b.level_of.items():
        cx, cy = b.x(c) + half, b.y(r) + half
        if level == 3:  # gem
            s = b.cell * 0.45
            items.append(f'<polygon class="{cls_of[(c, r)]}" points="{cx:g},{cy - s:g} {cx + s:g},{cy:g} {cx:g},{cy + s:g} {cx - s:g},{cy:g}" '
                         f'fill="{loot[3]}" stroke="#FCA5A5" stroke-width="1"/>')
        else:
            items.append(f'<circle class="{cls_of[(c, r)]}" cx="{cx:g}" cy="{cy:g}" r="{b.cell * (0.28 + 0.06 * level):.1f}" '
                         f'fill="{loot[level]}" stroke="#000" stroke-opacity=".4"/>')
    parts.append("".join(items))
    s = b.cell
    hero = (
        f'<g class="hero" transform="translate({b.x(-2):g},{b.y(0):g})">'
        f'<rect x="{s * 0.2:.1f}" y="{s * 0.45:.1f}" width="{s * 0.6:.1f}" height="{s * 0.5:.1f}" rx="1" fill="#3B82F6"/>'
        f'<circle cx="{s * 0.5:.1f}" cy="{s * 0.3:.1f}" r="{s * 0.24:.1f}" fill="#E8DCC0"/>'
        f'<rect x="{s * 0.24:.1f}" y="{s * 0.04:.1f}" width="{s * 0.52:.1f}" height="{s * 0.16:.1f}" fill="#A8A29E"/>'
        f'<rect x="{s * 0.86:.1f}" y="{s * 0.05:.1f}" width="{s * 0.1:.1f}" height="{s * 0.7:.1f}" fill="#E5E7EB"/>'
        f'<rect x="{s * 0.76:.1f}" y="{s * 0.6:.1f}" width="{s * 0.3:.1f}" height="{s * 0.08:.1f}" fill="#D4AF37"/></g>'
    )
    parts.append(hero)
    css += _sprite_frames(b, points, steps, "walk")
    css += f".hero{{animation:walk {duration:.2f}s linear infinite both}}"
    return svg_document(W, round(h), "".join(parts), style=css, title=f"Treasure hunt in @{stats.username}'s contributions",
                        desc=f"A hero collects {b.total} contributions as gold")


# --------------------------------------------------------------------------- Space Defense (scifi_hud)


def _space_defense(stats: UserStats, opts: RenderOptions) -> str:
    b = _board(stats, "scifi_hud", opts, lead_cells=0.5)
    ship_y = b.y0 + b.grid_h + 14
    h = ship_y + b.step + 50
    parts = _frame(b, h, opts.custom_title or "SPACE DEFENSE", f"{fmt_int(b.total)} contacts · {len(stats.calendar) // 7} weeks",
                   f"{len(b.active)} targets down · best streak {stats.longest_streak_days}d · current {stats.streak_days}d")
    if not b.active:
        parts.append(_cells(b))
        return _empty(b, h, parts, "Sector clear. No contacts on radar.")
    cols = sorted({c for c, _ in b.active})
    per_col = 3  # beats spent per column: move + fire
    steps = len(cols) * per_col + 6
    duration = max(8.0, min(24.0, steps * 0.12))
    kill = {}
    ship_frames = []
    for i, c in enumerate(cols):
        t_arrive = i * per_col + 1
        t_fire = t_arrive + 1
        for key in b.active:
            if key[0] == c:
                kill[key] = t_fire / steps * 100
        x = b.x(c) + b.cell / 2
        ship_frames.append(f"{t_arrive / steps * 100:.2f}%,{t_fire / steps * 100:.2f}%{{transform:translateX({x:g}px)}}")
    first_x = b.x(cols[0]) + b.cell / 2
    last_x = b.x(cols[-1]) + b.cell / 2
    cls_of, css = _vanish(kill, "k", duration)
    parts.append(_cells(b, cls_of))
    css += (f"@keyframes ship{{0%{{transform:translateX({first_x - 40:g}px)}}{''.join(ship_frames)}"
            f"100%{{transform:translateX({last_x:g}px)}}}}"
            f".ship{{animation:ship {duration:.2f}s linear infinite both}}"
            ".laser{animation:laser .36s steps(2) infinite both}@keyframes laser{0%{opacity:.9}100%{opacity:0}}")
    s = b.step
    parts.append(
        f'<g class="ship" transform="translate({last_x:g},0)">'
        f'<rect class="laser" opacity="0" x="-1.5" y="{b.y0:g}" width="3" height="{ship_y - b.y0:g}" fill="#FB923C"/>'
        f'<polygon points="0,{ship_y:g} {s * 0.7:.1f},{ship_y + s:.1f} 0,{ship_y + s * 0.75:.1f} {-s * 0.7:.1f},{ship_y + s:.1f}" fill="#38BDF8"/>'
        f'<rect x="-2" y="{ship_y + s * 0.8:.1f}" width="4" height="{s * 0.45:.1f}" fill="#FB923C"/></g>'
        f'<line x1="{MARGIN}" y1="{ship_y + s + 6:.1f}" x2="{W - MARGIN}" y2="{ship_y + s + 6:.1f}" stroke="#38BDF8" stroke-opacity=".25" stroke-dasharray="2 6"/>'
    )
    return svg_document(W, round(h), "".join(parts), style=css, title=f"Space defense over @{stats.username}'s contributions",
                        desc=f"A fighter clears {len(b.active)} active days")


# --------------------------------------------------------------------------- Memory Duel (tcg_card)


def _memory_duel(stats: UserStats, opts: RenderOptions) -> str:
    b = _board(stats, "tcg_card", opts, lead_cells=0)
    h = b.y0 + b.grid_h + 54
    parts = _frame(b, h, opts.custom_title or "MEMORY DUEL", f"{fmt_int(b.total)} contributions · {len(stats.calendar) // 7} weeks",
                   f"{len(b.active)} cards revealed · best streak {stats.longest_streak_days}d · current {stats.streak_days}d")
    if not b.cells:
        return _empty(b, h, parts, "No cards in the deck yet.")
    waves = b.columns + 7
    duration = max(8.0, min(16.0, waves * 0.18))
    css = [FADE]
    for wave in range(waves):
        p = 4 + wave / waves * 56  # flip between 4% and 60%, hold, flip back at the end
        css.append(
            f".b{wave}{{animation:b{wave} {duration:.2f}s ease-in-out infinite both}}"
            f"@keyframes b{wave}{{0%,{p:.1f}%{{opacity:1;transform:scaleX(1)}}{p + 1.5:.1f}%,96%{{opacity:1;transform:scaleX(0)}}"
            f"96.1%,97%{{opacity:0}}100%{{opacity:1;transform:scaleX(1)}}}}"
            f".f{wave}{{animation:f{wave} {duration:.2f}s ease-in-out infinite both}}"
            f"@keyframes f{wave}{{0%,{p + 1.5:.1f}%{{transform:scaleX(0)}}{p + 3:.1f}%,94%{{transform:scaleX(1)}}96%,100%{{transform:scaleX(0)}}}}"
        )
    faces, backs = [], []
    for c, r, _ in b.cells:
        wave = c + r
        x, y = b.x(c), b.y(r)
        faces.append(f'<rect class="fx f{wave}" x="{x}" y="{y}" width="{b.cell}" height="{b.cell}" rx="2" fill="{b.color((c, r))}"/>')
        backs.append(f'<rect class="fx b{wave}" opacity="0" x="{x}" y="{y}" width="{b.cell}" height="{b.cell}" rx="2" '
                     f'fill="#4C1D95" stroke="#F59E0B" stroke-width="1"/>')
    parts.append("".join(faces) + "".join(backs))
    return svg_document(W, round(h), "".join(parts), style="".join(css), title=f"Memory duel with @{stats.username}'s contributions",
                        desc=f"Cards flip to reveal {b.total} contributions")


# --------------------------------------------------------------------------- Dribble (football_manager)


def _dribble(stats: UserStats, opts: RenderOptions) -> str:
    b = _board(stats, "football_manager", opts)
    h = b.y0 + b.grid_h + 54
    lines = (
        f'<g fill="none" stroke="#fff" stroke-opacity=".08"><line x1="{W / 2}" y1="52" x2="{W / 2}" y2="{h - 40}"/>'
        f'<circle cx="{W / 2}" cy="{b.y0 + b.grid_h / 2:g}" r="{b.grid_h / 2 + 6:g}"/></g>'
    )
    parts = _frame(b, h, opts.custom_title or "DRIBBLE", f"{fmt_int(b.total)} touches · {len(stats.calendar) // 7} weeks",
                   f"{len(b.active)} active days · best streak {stats.longest_streak_days}d · current {stats.streak_days}d", extra_bg=lines)
    if not b.active:
        parts.append(_cells(b))
        return _empty(b, h, parts, "Kick-off pending. Push some commits!")
    points, eaten = plan_path(set(b.level_of), (-2, 3))
    steps = points[-1][0] + 14
    step_time = max(0.04, min(0.1, 70 / steps))
    duration = steps * step_time
    cls_of, css = _vanish({k: v / steps * 100 for k, v in eaten.items()}, "t", duration)
    parts.append(_cells(b, cls_of))
    half = b.cell / 2
    r = b.cell * 0.55
    parts.append(
        f'<g class="ball" transform="translate({b.x(-2) + half:g},{b.y(3) + half:g})"><g class="spin">'
        f'<circle r="{r:.1f}" fill="#F8FAFC" stroke="#0B1F14" stroke-width="1"/>'
        f'<polygon points="0,{-r * 0.45:.1f} {r * 0.43:.1f},{-r * 0.14:.1f} {r * 0.27:.1f},{r * 0.36:.1f} {-r * 0.27:.1f},{r * 0.36:.1f} {-r * 0.43:.1f},{-r * 0.14:.1f}" fill="#0B1F14"/>'
        "</g></g>"
    )
    goal_at = points[-1][0] / steps * 100
    parts.append(
        f'<text class="goal" opacity="0" x="{W / 2}" y="{b.y0 + b.grid_h / 2 + 12:g}" text-anchor="middle" font-family="{esc(b.pal.font)}" '
        f'font-size="40" font-weight="900" fill="#EAB308" stroke="#0B1F14" stroke-width="2">GOAL!</text>'
    )
    css += _sprite_frames(b, points, steps, "roll", half, half)
    css += (f".ball{{animation:roll {duration:.2f}s linear infinite both}}"
            ".spin{animation:spin .6s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}"
            f".goal{{animation:goal {duration:.2f}s linear infinite both}}"
            f"@keyframes goal{{0%,{goal_at:.1f}%{{opacity:0}}{min(99, goal_at + 1):.1f}%,99%{{opacity:1}}100%{{opacity:0}}}}")
    return svg_document(W, round(h), "".join(parts), style=css, title=f"Dribble through @{stats.username}'s contributions",
                        desc=f"A ball dribbles through {len(b.active)} active days")


# --------------------------------------------------------------------------- Minesweeper (fluent)


NUM_COLORS = ("#0078D4", "#107C10", "#D13438", "#5C2E91", "#8E562E", "#038387", "#323130", "#605E5C")


def _minesweeper(stats: UserStats, opts: RenderOptions) -> str:
    b = _board(stats, "fluent", opts, lead_cells=0)
    h = b.y0 + b.grid_h + 54
    light = opts.mode == "light"
    parts = _frame(b, h, opts.custom_title or "MINESWEEPER", f"{fmt_int(b.total)} contributions · {len(stats.calendar) // 7} weeks",
                   f"{len(b.active)} active days · best streak {stats.longest_streak_days}d · current {stats.streak_days}d")
    if not b.cells:
        return _empty(b, h, parts, "Nothing to sweep yet.")
    click = max(b.level_of, key=lambda k: (b.level_of[k], -k[0])) if b.level_of else (b.columns // 2, 3)
    dist = {(c, r): max(abs(c - click[0]), abs(r - click[1])) for c, r, _ in b.cells}
    far = max(dist.values()) or 1
    duration = max(7.0, min(14.0, far * 0.2 + 4))
    times = {k: 8 + d / far * 55 for k, d in dist.items()}
    cls_of, css = _appear(times, "m", duration)
    parts.append(_cells(b))
    # neighbour counts on empty cells, like the classic game
    nums = []
    font = max(7, round(b.cell * 0.75))
    for c, r, _ in b.cells:
        if (c, r) in b.level_of:
            continue
        n = sum((c + dc, r + dr) in b.level_of for dc in (-1, 0, 1) for dr in (-1, 0, 1) if dc or dr)
        if n and b.cell >= 14:
            nums.append(f'<text x="{b.x(c) + b.cell / 2:g}" y="{b.y(r) + b.cell * 0.8:g}" text-anchor="middle" '
                        f'font-size="{font}" font-weight="700" fill="{NUM_COLORS[n - 1]}">{n}</text>')
    parts.append(f'<g font-family="{esc(b.pal.font)}">{"".join(nums)}</g>')
    cover, hi, lo = ("#E1DFDD", "#FFFFFF", "#A19F9D") if light else ("#3B3A39", "#605E5C", "#201F1E")
    covers = []
    for c, r, _ in b.cells:
        x, y = b.x(c), b.y(r)
        covers.append(
            f'<g class="{cls_of[(c, r)]}" opacity="0"><rect x="{x}" y="{y}" width="{b.cell}" height="{b.cell}" fill="{cover}"/>'
            f'<path d="M{x},{y + b.cell}V{y}H{x + b.cell}" fill="none" stroke="{hi}"/>'
            f'<path d="M{x + b.cell},{y}V{y + b.cell}H{x}" fill="none" stroke="{lo}"/></g>'
        )
    parts.append("".join(covers))
    cx, cy = b.x(click[0]) + b.cell / 2, b.y(click[1]) + b.cell / 2
    s = max(10, b.cell)
    parts.append(
        f'<circle class="ping" cx="{cx:g}" cy="{cy:g}" r="{s * 0.6:.1f}" fill="none" stroke="#0078D4" stroke-width="2" opacity="0"/>'
        f'<path d="M{cx:g},{cy:g}l0,{s * 1.2:.1f}l{s * 0.32:.1f},-{s * 0.3:.1f}l{s * 0.24:.1f},{s * 0.5:.1f}l{s * 0.18:.1f},-{s * 0.08:.1f}'
        f'l-{s * 0.24:.1f},-{s * 0.5:.1f}l{s * 0.42:.1f},0z" fill="#FFFFFF" stroke="#000" stroke-width="1"/>'
    )
    css += (FADE + f".ping{{transform-box:fill-box;transform-origin:center;animation:ping {duration:.2f}s ease-out infinite both}}"
            "@keyframes ping{0%,6%{opacity:0;transform:scale(.4)}7%{opacity:1;transform:scale(.4)}14%,100%{opacity:0;transform:scale(2.4)}}")
    return svg_document(W, round(h), "".join(parts), style=css, title=f"Minesweeper over @{stats.username}'s contributions",
                        desc=f"A click reveals {b.total} contributions")


# --------------------------------------------------------------------------- Breakout (material)


def _breakout(stats: UserStats, opts: RenderOptions) -> str:
    b = _board(stats, "material", opts, lead_cells=0)
    paddle_y = b.y0 + b.grid_h + 30
    h = paddle_y + 56
    parts = _frame(b, h, opts.custom_title or "BREAKOUT", f"{fmt_int(b.total)} contributions · {len(stats.calendar) // 7} weeks",
                   f"{len(b.active)} bricks · best streak {stats.longest_streak_days}d · current {stats.streak_days}d")
    if not b.active:
        parts.append(_cells(b))
        return _empty(b, h, parts, "No bricks to break yet.")
    cols = sorted({c for c, _ in b.active})
    # Alternate direction so the ball zig-zags across the board instead of only going right.
    order = cols[::2] + cols[1::2][::-1]
    legs = len(order) * 2
    steps = legs + 4
    duration = max(8.0, min(26.0, legs * 0.2))
    ball_frames, paddle_frames, hits = [], [], {}
    half = b.cell / 2
    radius = max(3.0, b.cell * 0.38)
    for i, c in enumerate(order):
        t_paddle, t_hit = 2 * i, 2 * i + 1
        x = b.x(c) + half
        low = max(r for cc, r in b.active if cc == c)
        ball_frames.append(f"{t_paddle / steps * 100:.2f}%{{transform:translate({x:g}px,{paddle_y - radius:g}px)}}")
        ball_frames.append(f"{t_hit / steps * 100:.2f}%{{transform:translate({x:g}px,{b.y(low) + b.cell + radius:g}px)}}")
        paddle_frames.append(f"{t_paddle / steps * 100:.2f}%{{transform:translateX({x:g}px)}}")
        for key in b.active:
            if key[0] == c:
                hits[key] = t_hit / steps * 100
    end_x = b.x(order[-1]) + half
    ball_frames.append(f"100%{{transform:translate({end_x:g}px,{paddle_y - radius:g}px)}}")
    paddle_frames.append(f"100%{{transform:translateX({end_x:g}px)}}")
    cls_of, css = _vanish(hits, "x", duration)
    parts.append(_cells(b, cls_of))
    pal = b.pal
    parts.append(
        f'<g class="pad" transform="translate({end_x:g},0)"><rect x="-26" y="{paddle_y:g}" width="52" height="8" rx="4" fill="{pal.body}"/></g>'
        f'<g class="ball" transform="translate({end_x:g},{paddle_y - radius:g})"><circle r="{radius:.1f}" fill="{pal.head}"/></g>'
    )
    css += (f"@keyframes ball{{{''.join(ball_frames)}}}@keyframes pad{{{''.join(paddle_frames)}}}"
            f".ball{{animation:ball {duration:.2f}s linear infinite both}}.pad{{animation:pad {duration:.2f}s linear infinite both}}")
    return svg_document(W, round(h), "".join(parts), style=css, title=f"Breakout over @{stats.username}'s contributions",
                        desc=f"Paddle and ball clear {len(b.active)} active days")


# --------------------------------------------------------------------------- dispatch

GAMES = {
    "neon_sunset": ("Night Drive", _night_drive),
    "rpg": ("Treasure Hunt", _treasure_hunt),
    "scifi_hud": ("Space Defense", _space_defense),
    "tcg_card": ("Memory Duel", _memory_duel),
    "football_manager": ("Dribble", _dribble),
    "fluent": ("Minesweeper", _minesweeper),
    "material": ("Breakout", _breakout),
}


def game_name(theme_id: str) -> str:
    return GAMES.get(theme_id, ("Snake", None))[0]


def render_game(stats: UserStats, theme_id: str, opts: RenderOptions) -> str:
    entry = GAMES.get(theme_id)
    if entry is None:
        return render_snake(stats, theme_id, opts)
    return entry[1](stats, opts)
