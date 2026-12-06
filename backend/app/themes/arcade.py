from datetime import date, timedelta

from ..models import UserStats
from .base import MONO, RenderOptions, Theme, esc, fmt_compact, fmt_int, svg_document, truncate

BG = "#0B0E2D"
YELLOW = "#FFD700"
RED = "#FF3366"
CYAN = "#00E5FF"
WHITE = "#F8FAFC"
ORANGE = "#FF9F43"
DIM = "#6B7AB8"
TRACK = "#1B2155"

RANKS = ("1ST", "2ND", "3RD", "4TH", "5TH", "6TH", "7TH", "8TH", "9TH", "10TH")
WEEKDAYS = ("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN")
HEAT = (TRACK, "#1F4E79", "#00A3C4", CYAN, YELLOW)

STYLE = (
    f".m{{font-family:{MONO};font-weight:700}}"
    f".y{{fill:{YELLOW}}}.r{{fill:{RED}}}.c{{fill:{CYAN}}}.w{{fill:{WHITE}}}.dim{{fill:{DIM}}}"
    ".blink{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
    ".combo{transform-box:fill-box;transform-origin:center;animation:combo .9s ease-in-out infinite}"
    "@keyframes combo{50%{transform:scale(1.12)}}"
    ".coin{transform-box:fill-box;transform-origin:center;animation:spin 1.6s steps(4) infinite}"
    "@keyframes spin{25%{transform:scaleX(.6)}50%{transform:scaleX(.15)}75%{transform:scaleX(.6)}}"
    ".run{animation:run .6s ease-out both}@keyframes run{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
    ".row{animation:row .25s steps(1) both}@keyframes row{from{opacity:0}to{opacity:1}}"
    ".px{image-rendering:optimizeSpeed;image-rendering:crisp-edges;image-rendering:pixelated}"
)

DEFS = (
    "<defs>"
    '<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">'
    '<rect width="4" height="2" fill="#000" fill-opacity=".22"/></pattern>'
    '<radialGradient id="crt" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient>'
    "</defs>"
)

# 8x8 pixel coin, drawn with rects (1 = gold, 2 = shade)
COIN = ["00111100", "01122110", "11211211", "11211211", "11211211", "11211211", "01122110", "00111100"]


def _coin(x: float, y: float, px: float) -> str:
    cells = []
    for row, line in enumerate(COIN):
        for col, cell in enumerate(line):
            if cell != "0":
                color = YELLOW if cell == "1" else "#B8860B"
                cells.append(f'<rect x="{x + col * px:g}" y="{y + row * px:g}" width="{px}" height="{px}" fill="{color}"/>')
    return f'<g class="coin">{"".join(cells)}</g>'


def _screen(width: int, height: int) -> str:
    return (
        f'<rect width="{width}" height="{height}" rx="16" fill="{BG}"/>'
        f'<rect x="6" y="6" width="{width - 12}" height="{height - 12}" rx="12" fill="none" stroke="{CYAN}" stroke-width="3"/>'
        f'<rect x="13" y="13" width="{width - 26}" height="{height - 26}" rx="8" fill="none" stroke="{RED}" stroke-opacity=".6"/>'
    )


def _overlay(width: int, height: int) -> str:
    return (f'<rect width="{width}" height="{height}" rx="16" fill="url(#scan)" pointer-events="none"/>'
            f'<rect width="{width}" height="{height}" rx="16" fill="url(#crt)" pointer-events="none"/>')


def _shadow_text(x: float, y: float, text: str, size: int, color: str, anchor: str = "start") -> str:
    return (f'<text x="{x + 3}" y="{y + 3}" text-anchor="{anchor}" class="m r" font-size="{size}">{esc(text)}</text>'
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="m" font-size="{size}" fill="{color}">{esc(text)}</text>')


def _portrait(stats: UserStats, x: float, y: float, size: float, label: str = "P1") -> str:
    """Pixel-art portrait: the 32px avatar scaled up without smoothing, in a player-select frame."""
    src = stats.avatar_small_b64 or stats.avatar_b64
    if not src:
        return ""
    return (
        f'<rect x="{x - 4}" y="{y - 4}" width="{size + 8}" height="{size + 8}" fill="{BG}" stroke="{CYAN}" stroke-width="3"/>'
        f'<image class="px" href="{esc(src)}" x="{x}" y="{y}" width="{size}" height="{size}" preserveAspectRatio="xMidYMid slice"/>'
        f'<rect x="{x}" y="{y}" width="{size}" height="{size}" fill="url(#scan)"/>'
        f'<rect x="{x - 4}" y="{y + size - 10}" width="24" height="14" fill="{RED}"/>'
        f'<text x="{x + 8}" y="{y + size + 1}" text-anchor="middle" class="m w" font-size="10">{label}</text>'
    )


def score_of(stats: UserStats) -> int:
    return stats.total_commits * 10 + stats.total_prs * 50 + stats.total_stars * 100 + stats.followers * 20


def _heatmap(stats: UserStats, x: float, y: float, cell: float = 12, gap: float = 3) -> tuple[str, float]:
    """12-week grid, one column per week (Mon..Sun rows). Returns (svg, width)."""
    activity = stats.recent_activity
    if not activity:
        return f'<text x="{x}" y="{y + 20}" class="m dim" font-size="11">NO MAP DATA</text>', 120
    try:
        end = date.fromisoformat(stats.recent_activity_end) if stats.recent_activity_end else date.today()
    except ValueError:
        end = date.today()
    start = end - timedelta(days=len(activity) - 1)
    first_monday = start - timedelta(days=start.weekday())
    peak = max(activity) or 1
    cells = []
    columns = 0
    for i, count in enumerate(activity):
        day = start + timedelta(days=i)
        col = (day - first_monday).days // 7
        columns = max(columns, col + 1)
        level = 0 if count == 0 else min(4, 1 + int(3 * count / peak))
        cells.append(
            f'<rect x="{x + col * (cell + gap):g}" y="{y + day.weekday() * (cell + gap):g}" '
            f'width="{cell}" height="{cell}" fill="{HEAT[level]}"/>'
        )
    return "".join(cells), columns * (cell + gap) - gap


class ArcadeTheme(Theme):
    id = "arcade"
    name = "Arcade High Score"
    group = "games"
    description = "Tela de fliperama: retrato pixelado, high score, combo pelo streak e ranking dos repositórios. layout=full mostra o top 10."
    layouts = ("compact", "full")

    width = 800
    height = 440
    full_height = 640

    # ------------------------------------------------------------------ shared pieces

    def _top_bar(self, stats: UserStats, opts: RenderOptions) -> str:
        w = self.width
        out = [
            f'<text x="34" y="44" class="m r blink" font-size="13" letter-spacing="2">INSERT COIN</text>',
            _coin(160, 31, 2.2),
            _shadow_text(w / 2, 58, (opts.custom_title or "HIGH SCORES").upper()[:16], 34, YELLOW, "middle"),
            f'<text x="{w - 34}" y="66" text-anchor="end" class="m dim" font-size="11">CREDITS {stats.public_repos:02d}</text>',
        ]
        if opts.show("streak"):
            combo_cls = "combo" if stats.streak_days else ""
            out.append(
                f'<text x="{w - 34}" y="44" text-anchor="end" class="m {"y" if stats.streak_days else "dim"} {combo_cls}" '
                f'font-size="18">COMBO x{stats.streak_days}</text>'
            )
        return "".join(out)

    def _player_line(self, stats: UserStats, opts: RenderOptions, y: float, x: float) -> str:
        w = self.width
        return (
            f'<text x="{x}" y="{y}" class="m c" font-size="15">1UP  @{esc(truncate(stats.username, 20).upper())}</text>'
            f'<text x="{w - 34}" y="{y}" text-anchor="end" class="m w" font-size="15">SCORE <tspan class="y">{score_of(stats):09d}</tspan></text>'
        )

    def _stages(self, stats: UserStats, x0: float, x1: float, y: float, step: float, count: int) -> str:
        out = [f'<text x="{x0}" y="{y - 26}" class="m dim" font-size="12">STAGE SELECT</text>']
        if not stats.languages:
            out.append(f'<text x="{x0}" y="{y + 8}" class="m dim" font-size="14">NO STAGES</text>')
        for i, lang in enumerate(stats.languages[:count]):
            ry = y + i * step
            bar_w = (x1 - x0) * lang.percentage / 100
            out.append(
                f'<text x="{x0}" y="{ry}" class="m c" font-size="12">{i + 1}-{i + 1} {esc(truncate(lang.name, 16).upper())}</text>'
                f'<text x="{x1}" y="{ry}" text-anchor="end" class="m y" font-size="12">{lang.percentage:.0f}%</text>'
                f'<rect x="{x0}" y="{ry + 6}" width="{x1 - x0}" height="10" fill="{TRACK}"/>'
                f'<g class="run" style="transform-origin:{x0}px 0;animation-delay:{i * 0.12:.2f}s">'
                f'<rect x="{x0}" y="{ry + 6}" width="{max(4, bar_w):.1f}" height="10" fill="{esc(lang.color)}"/>'
                f'<rect x="{x0 + max(4, bar_w) - 4:.1f}" y="{ry + 4}" width="6" height="14" fill="{RED}"/></g>'
            )
        return "".join(out)

    # ------------------------------------------------------------------ compact

    def _render_compact(self, stats: UserStats, opts: RenderOptions) -> str:
        w, h = self.width, self.height
        parts = [DEFS, _screen(w, h), self._top_bar(stats, opts)]
        player_x = 34
        if opts.show("avatar") and (stats.avatar_small_b64 or stats.avatar_b64):
            parts.append(_portrait(stats, 38, 62, 40))
            player_x = 96
        parts.append(self._player_line(stats, opts, 104, player_x))
        parts.append(f'<line x1="34" y1="118" x2="{w - 34}" y2="118" stroke="{CYAN}" stroke-opacity=".35" stroke-dasharray="4 4"/>')

        if opts.show("top_repos"):
            x = 34
            parts.append(
                f'<text x="{x}" y="146" class="m dim" font-size="12">RANK</text>'
                f'<text x="{x + 70}" y="146" class="m dim" font-size="12">NAME</text>'
                f'<text x="{x + 400}" y="146" text-anchor="end" class="m dim" font-size="12">SCORE</text>'
            )
            colors = (YELLOW, WHITE, ORANGE)
            if not stats.top_repos:
                parts.append(f'<text x="{x}" y="180" class="m dim" font-size="14">NO ENTRIES</text>')
            for i, repo in enumerate(stats.top_repos[:3]):
                ry = 180 + i * 40
                pts = repo.stars * 100 + repo.forks * 50
                parts.append(
                    f'<text x="{x}" y="{ry}" class="m" font-size="18" fill="{colors[i]}">{RANKS[i]}</text>'
                    f'<text x="{x + 70}" y="{ry}" class="m" font-size="16" fill="{colors[i]}">{esc(truncate(repo.name, 22).upper())}</text>'
                    f'<text x="{x + 400}" y="{ry}" text-anchor="end" class="m" font-size="16" fill="{colors[i]}">{pts:07d}</text>'
                    f'<text x="{x + 70}" y="{ry + 16}" class="m dim" font-size="10">★{esc(fmt_compact(repo.stars))}  ⑂{esc(fmt_compact(repo.forks))}'
                    f'{"  " + esc(truncate(repo.primary_language, 14).upper()) if repo.primary_language else ""}</text>'
                )
        if opts.show("languages"):
            parts.append(self._stages(stats, 470, w - 34, 172, 34, 5))

        strip = [("commits", "COMMITS", stats.total_commits), ("prs", "PR", stats.total_prs),
                 ("issues", "ISSUES", stats.total_issues), ("stars", "STARS", stats.total_stars),
                 ("followers", "FANS", stats.followers)]
        parts.append(self._strip([s for s in strip if opts.show(s[0])], 370))
        parts.append(_overlay(w, h))
        return svg_document(w, h, "".join(parts), style=STYLE, title=f"GitHub stats of @{stats.username}",
                            desc=f"Score {score_of(stats)}: {stats.total_commits} commits, {stats.total_stars} stars")

    def _strip(self, items: list[tuple[str, str, int | str]], y: float, label_size: int = 11, value_size: int = 16) -> str:
        if not items:
            return ""
        w = self.width
        seg = (w - 68) / len(items)
        out = [f'<line x1="34" y1="{y}" x2="{w - 34}" y2="{y}" stroke="{CYAN}" stroke-opacity=".35" stroke-dasharray="4 4"/>']
        for i, (_, label, value) in enumerate(items):
            cx = 34 + seg * i + seg / 2
            text = fmt_compact(value) if isinstance(value, int) else value
            out.append(
                f'<text x="{cx:.1f}" y="{y + 24}" text-anchor="middle" class="m r" font-size="{label_size}">{label}</text>'
                f'<text x="{cx:.1f}" y="{y + 26 + value_size + 2}" text-anchor="middle" class="m w" font-size="{value_size}">{esc(text)}</text>'
            )
        return "".join(out)

    # ------------------------------------------------------------------ full

    def _render_full(self, stats: UserStats, opts: RenderOptions) -> str:
        w, h = self.width, self.full_height
        parts = [DEFS, _screen(w, h), self._top_bar(stats, opts)]

        player_x = 34
        if opts.show("avatar") and (stats.avatar_small_b64 or stats.avatar_b64):
            parts.append(_portrait(stats, 38, 82, 64))
            player_x = 122
        parts.append(self._player_line(stats, opts, 104, player_x))
        peak_day = WEEKDAYS[max(range(7), key=lambda d: stats.weekday_totals[d])] if any(stats.weekday_totals) else "---"
        parts.append(
            f'<text x="{player_x}" y="130" class="m dim" font-size="11">'
            f'<tspan class="r">BEST COMBO</tspan> x{stats.longest_streak_days}   '
            f'<tspan class="r">PEAK</tspan> {peak_day}   '
            f'<tspan class="r">YEAR</tspan> {fmt_int(stats.contributions_last_year)} PTS   '
            f'<tspan class="r">LV</tspan> {stats.account_age_years}</text>'
        )
        parts.append(f'<line x1="34" y1="156" x2="{w - 34}" y2="156" stroke="{CYAN}" stroke-opacity=".35" stroke-dasharray="4 4"/>')

        # Top 10 high-score table ---------------------------------------------------
        if opts.show("top_repos"):
            x = 34
            parts.append(
                f'<text x="{x}" y="182" class="m dim" font-size="12">RANK</text>'
                f'<text x="{x + 64}" y="182" class="m dim" font-size="12">NAME</text>'
                f'<text x="{x + 318}" y="182" text-anchor="end" class="m dim" font-size="12">★</text>'
                f'<text x="{x + 412}" y="182" text-anchor="end" class="m dim" font-size="12">SCORE</text>'
            )
            if not stats.top_repos:
                parts.append(f'<text x="{x}" y="214" class="m dim" font-size="14">NO ENTRIES · BE THE FIRST!</text>')
            podium = (YELLOW, WHITE, ORANGE)
            for i, repo in enumerate(stats.top_repos[:10]):
                ry = 210 + i * 26
                color = podium[i] if i < 3 else (CYAN if i % 2 else "#9FB4FF")
                size = 15 if i < 3 else 13
                pts = repo.stars * 100 + repo.forks * 50
                parts.append(
                    f'<g class="row" style="animation-delay:{0.1 + i * 0.08:.2f}s">'
                    f'<text x="{x}" y="{ry}" class="m" font-size="{size}" fill="{color}">{RANKS[i]}</text>'
                    f'<text x="{x + 64}" y="{ry}" class="m" font-size="{size}" fill="{color}">{esc(truncate(repo.name, 20).upper())}</text>'
                    f'<text x="{x + 318}" y="{ry}" text-anchor="end" class="m" font-size="{size - 1}" fill="{color}">{esc(fmt_compact(repo.stars))}</text>'
                    f'<text x="{x + 412}" y="{ry}" text-anchor="end" class="m" font-size="{size}" fill="{color}">{pts:07d}</text>'
                    "</g>"
                )

        # Right column: stages + 12-week map ---------------------------------------
        x0, x1 = 486, w - 34
        if opts.show("languages"):
            parts.append(self._stages(stats, x0, x1, 208, 30, 5))
        if opts.show("activity"):
            map_y = 382
            grid, grid_w = _heatmap(stats, x0, map_y)
            active = sum(1 for d in stats.recent_activity if d > 0)
            parts.append(
                f'<text x="{x0}" y="{map_y - 12}" class="m dim" font-size="12">STAGE MAP // {len(stats.recent_activity) // 7} WEEKS</text>'
                + grid
                + f'<text x="{x0 + grid_w + 14:.0f}" y="{map_y + 12}" class="m c" font-size="11">CLEARED</text>'
                + f'<text x="{x0 + grid_w + 14:.0f}" y="{map_y + 30}" class="m w" font-size="16">{active}/{len(stats.recent_activity)}</text>'
                + f'<text x="{x0 + grid_w + 14:.0f}" y="{map_y + 54}" class="m c" font-size="11">DAYS</text>'
                + "".join(
                    f'<rect x="{x0 + grid_w + 14 + k * 13:.0f}" y="{map_y + 80}" width="10" height="10" fill="{HEAT[k]}"/>'
                    for k in range(5)
                )
            )

        strip = [("commits", "COMMITS", stats.total_commits), ("prs", "PULL REQS", stats.total_prs),
                 ("issues", "ISSUES", stats.total_issues), ("stars", "STARS", stats.total_stars),
                 ("forks", "FORKS", stats.total_forks), ("followers", "FANS", stats.followers)]
        parts.append(self._strip([s for s in strip if opts.show(s[0])], 512, 11, 18))
        parts.append(f'<text x="{w / 2}" y="{h - 34}" text-anchor="middle" class="m y blink" font-size="13" letter-spacing="3">PRESS START</text>')
        parts.append(_overlay(w, h))
        return svg_document(w, h, "".join(parts), style=STYLE, title=f"GitHub stats of @{stats.username}",
                            desc=f"Score {score_of(stats)}: top {min(10, len(stats.top_repos))} repositories, {stats.total_stars} stars")

    # ------------------------------------------------------------------ API

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        if opts.layout == "full":
            return self._render_full(stats, opts)
        return self._render_compact(stats, opts)

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        w, h = self.width, 200
        body = (
            DEFS + _screen(w, h)
            + _shadow_text(w / 2, 86, "GAME OVER", 38, YELLOW, "middle")
            + f'<text x="{w / 2}" y="120" text-anchor="middle" class="m c" font-size="15">{esc(truncate(title, 40))}</text>'
            + f'<text x="{w / 2}" y="144" text-anchor="middle" class="m dim" font-size="12">{esc(truncate(detail, 70))}</text>'
            + f'<text x="{w / 2}" y="172" text-anchor="middle" class="m r blink" font-size="12">CONTINUE? 9</text>'
            + _overlay(w, h)
        )
        return svg_document(w, h, body, style=STYLE, title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        w, h = 560, 64
        text = f"PLAYER 2 FROM {truncate(label, 30)}"
        body = (
            DEFS + f'<rect width="{w}" height="{h}" rx="12" fill="{BG}" stroke="{CYAN}" stroke-width="3"/>'
            + _coin(20, 18, 3.5)
            + f'<text x="60" y="38" class="m y" font-size="15">{esc(text)}</text>'
            + f'<text x="{w - 20}" y="38" text-anchor="end" class="m r blink" font-size="11">JOINED!</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=text)
