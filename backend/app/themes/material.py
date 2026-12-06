from dataclasses import dataclass
from datetime import date, timedelta

from ..models import UserStats
from .base import (
    RenderOptions, Theme, esc, fmt_compact, fmt_int, nice_ceiling, svg_document, truncate,
)

FONT = "'Google Sans','Product Sans',Roboto,'Segoe UI',Ubuntu,Arial,sans-serif"
BLUE, GREEN, YELLOW, RED = "#4285F4", "#34A853", "#FBBC05", "#EA4335"
ACCENTS = (BLUE, GREEN, YELLOW, RED)


@dataclass(frozen=True)
class Palette:
    bg: str
    card: str
    border: str
    text: str
    sub: str
    track: str
    chip: str


LIGHT = Palette("#F8F9FA", "#FFFFFF", "#DADCE0", "#202124", "#5F6368", "#E8EAED", "#F1F3F4")
DARK = Palette("#131314", "#1E1F20", "#3C4043", "#E3E3E3", "#A8ABB0", "#2D2F31", "#282A2C")


def _shape(kind: int, cx: float, cy: float, color: str) -> str:
    """Geometric 'service' icons: circle, square, triangle, diamond."""
    kind %= 4
    if kind == 0:
        return f'<circle cx="{cx}" cy="{cy}" r="7" fill="{color}"/>'
    if kind == 1:
        return f'<rect x="{cx - 6.5}" y="{cy - 6.5}" width="13" height="13" rx="3" fill="{color}"/>'
    if kind == 2:
        return f'<polygon points="{cx},{cy - 7.5} {cx + 7.5},{cy + 6} {cx - 7.5},{cy + 6}" fill="{color}"/>'
    return f'<polygon points="{cx},{cy - 8} {cx + 8},{cy} {cx},{cy + 8} {cx - 8},{cy}" fill="{color}"/>'


WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
HEAT_OPACITY = (0, ".28", ".52", ".76", "1")


def _char_em(ch: str) -> float:
    if ch in "iljtf.,:;'|!()[] ":
        return 0.3
    if ch in "mwMW@%" or ord(ch) > 0x2E80:
        return 0.92
    if ch.isupper() or ch.isdigit() or ch in "&#$?":
        return 0.66
    return 0.54


def _px(text: str, size: float, bold: bool = False) -> float:
    """Rough rendered width of `text` (used to size chips and fit columns)."""
    return sum(_char_em(ch) for ch in text) * size * (1.06 if bold else 1.0)


def _fit(text: str | None, max_px: float, size: float, bold: bool = False) -> str:
    """truncate() by estimated rendered width, so wide glyphs (W, M, CJK) never overflow a column."""
    text = " ".join((text or "").split())
    budget = max_px / (size * (1.06 if bold else 1.0))
    used = 0.0
    for i, ch in enumerate(text):
        used += _char_em(ch)
        if used > budget:
            return text[: max(1, i - 1)].rstrip() + "…"
    return text


def _week_cells(stats: UserStats) -> tuple[list[tuple[int, int, int]], int]:
    """(column, weekday row, count) for every day of recent_activity, one column per week."""
    activity = stats.recent_activity
    try:
        end = date.fromisoformat(stats.recent_activity_end) if stats.recent_activity_end else date.today()
    except ValueError:
        end = date.today()
    start = end - timedelta(days=len(activity) - 1)
    first_monday = start - timedelta(days=start.weekday())
    cells = []
    for i, count in enumerate(activity):
        day = start + timedelta(days=i)
        cells.append(((day - first_monday).days // 7, day.weekday(), count))
    columns = max((c[0] for c in cells), default=0) + 1
    return cells, columns


class MaterialTheme(Theme):
    id = "material"
    name = "Material Console"
    group = "corporate"
    description = "Console no estilo Material: métricas com anéis de progresso, rosca de linguagens e repositórios como serviços. layout=full traz tabela do top 10, heatmap e dias da semana."
    modes = ("light", "dark")
    layouts = ("compact", "full")

    width = 800
    full_height = 864  # with every section visible; shrinks when sections are hidden

    def _pal(self, opts: RenderOptions) -> Palette:
        return LIGHT if opts.mode == "light" else DARK

    def _style(self, pal: Palette) -> str:
        return (
            f".g{{font-family:{FONT}}}.t{{fill:{pal.text}}}.sb{{fill:{pal.sub}}}"
            ".ring{animation:ring 1.2s cubic-bezier(.2,0,0,1) both}@keyframes ring{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}"
            ".pop{animation:pop .5s cubic-bezier(.2,0,0,1) both}@keyframes pop{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}"
        )

    def _card(self, pal: Palette, x: float, y: float, w: float, h: float, delay: float = 0) -> str:
        return (f'<rect class="pop" style="animation-delay:{delay:.2f}s" x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" '
                f'rx="16" fill="{pal.card}" stroke="{pal.border}"/>')

    def _ring(self, pal: Palette, cx: float, cy: float, r: float, pct: float, color: str, width: float, delay: float) -> str:
        """Progress ring from 12 o'clock. pathLength=100 makes the dash a plain percentage; the 200 gap
        keeps the dash hidden at dashoffset 100, so one shared keyframe grows any value."""
        pct = max(0.0, min(1.0, pct)) * 100
        common = f'cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke-width="{width}" pathLength="100" transform="rotate(-90 {cx} {cy})"'
        return (
            f'<circle {common} stroke="{pal.track}"/>'
            f'<circle class="ring" style="animation-delay:{delay:.2f}s" {common} stroke="{color}" stroke-linecap="round" '
            f'stroke-dasharray="{pct:.2f} 200"/>'
        )

    def _kpis(self, stats: UserStats, opts: RenderOptions, pal: Palette, y: int) -> str:
        candidates = [
            ("commits", "Commits", stats.total_commits),
            ("repos", "Repositories", stats.public_repos),
            ("stars", "Stars", stats.total_stars),
            ("streak", "Day streak", stats.streak_days),
            ("prs", "Pull requests", stats.total_prs),
            ("followers", "Followers", stats.followers),
        ]
        cards = [c for c in candidates if opts.show(c[0])][:4]
        if not cards:
            return ""
        gap, total = 12, self.width - 48
        cw = (total - gap * (len(cards) - 1)) / len(cards)
        out = []
        for i, (_, label, value) in enumerate(cards):
            x = 24 + i * (cw + gap)
            goal = nice_ceiling(value)
            color = ACCENTS[i % 4]
            out.append(self._card(pal, x, y, cw, 96, i * 0.07))
            out.append(
                f'<g class="pop" style="animation-delay:{i * 0.07:.2f}s">'
                f'{self._ring(pal, x + 46, y + 48, 24, value / goal, color, 6, 0.2 + i * 0.1)}'
                f'<text x="{x + 46}" y="{y + 52}" text-anchor="middle" class="g sb" font-size="10" font-weight="500">{round(value / goal * 100)}%</text>'
                f'<text x="{x + 84}" y="{y + 42}" class="g sb" font-size="12">{esc(label)}</text>'
                f'<text x="{x + 84}" y="{y + 68}" class="g t" font-size="24" font-weight="500">{esc(fmt_compact(value) if value >= 100_000 else fmt_int(value))}</text>'
                f'<text x="{x + 84}" y="{y + 84}" class="g sb" font-size="10">goal {esc(fmt_compact(goal))}</text>'
                "</g>"
            )
        return "".join(out)

    def _donut(self, stats: UserStats, pal: Palette, x: float, y: int, w: float, h: int) -> str:
        out = [
            self._card(pal, x, y, w, h, 0.25),
            f'<text x="{x + 20:.1f}" y="{y + 32}" class="g t" font-size="15" font-weight="500">Languages</text>',
        ]
        langs = stats.languages[:5]
        if not langs:
            out.append(f'<text x="{x + 20:.1f}" y="{y + 70}" class="g sb" font-size="12">No language data yet</text>')
            return "".join(out)
        cx, cy, r = x + 92, y + 136, 62
        total = sum(lang.percentage for lang in langs) or 1
        offset = 0.0
        circ_common = f'cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke-width="18" pathLength="100"'
        out.append(f'<circle {circ_common} stroke="{pal.track}"/>')
        gap = 0.8 if len(langs) > 1 else 0
        for lang in langs:
            share = lang.percentage / total * 100
            dash = max(0.1, share - gap)
            # each segment is rotated to its start angle, so the dash always begins at 0
            out.append(
                f'<circle class="ring" {circ_common} stroke="{esc(lang.color)}" stroke-dasharray="{dash:.2f} 200" '
                f'transform="rotate({offset * 3.6 - 90:.2f} {cx} {cy})"/>'
            )
            offset += share
        top = langs[0]
        out.append(
            f'<text x="{cx}" y="{cy + 2}" text-anchor="middle" class="g t" font-size="20" font-weight="500">{top.percentage:.0f}%</text>'
            f'<text x="{cx}" y="{cy + 20}" text-anchor="middle" class="g sb" font-size="11">{esc(truncate(top.name, 12))}</text>'
        )
        for i, lang in enumerate(langs):
            ly = y + 82 + i * 26
            lx = x + 184
            out.append(
                f'<rect x="{lx}" y="{ly - 10}" width="12" height="12" rx="3" fill="{esc(lang.color)}"/>'
                f'<text x="{lx + 20}" y="{ly}" class="g t" font-size="13">{esc(truncate(lang.name, 14))}</text>'
                f'<text x="{x + w - 20:.1f}" y="{ly}" text-anchor="end" class="g sb" font-size="12">{lang.percentage:.1f}%</text>'
            )
        return "".join(out)

    def _services(self, stats: UserStats, pal: Palette, x: float, y: int, w: float, h: int) -> str:
        out = [
            self._card(pal, x, y, w, h, 0.35),
            f'<text x="{x + 20:.1f}" y="{y + 32}" class="g t" font-size="15" font-weight="500">Pinned services</text>',
        ]
        if not stats.top_repos:
            out.append(f'<text x="{x + 20:.1f}" y="{y + 70}" class="g sb" font-size="12">No public repositories yet</text>')
        desc_chars = int((w - 76) / 6.3)
        for i, repo in enumerate(stats.top_repos[:3]):
            ry = y + 52 + i * 64
            color = ACCENTS[i % 4]
            out.append(
                f'<rect x="{x + 14:.1f}" y="{ry}" width="{w - 28:.1f}" height="56" rx="12" fill="{pal.chip}"/>'
                f'<circle cx="{x + 38:.1f}" cy="{ry + 28}" r="15" fill="{color}" fill-opacity=".16"/>'
                f'{_shape(i, x + 38, ry + 28, color)}'
                f'<text x="{x + 64:.1f}" y="{ry + 23}" class="g t" font-size="13.5" font-weight="500">{esc(truncate(repo.name, 30))}</text>'
                f'<text x="{x + 64:.1f}" y="{ry + 42}" class="g sb" font-size="11.5">{esc(truncate(repo.description or "No description", desc_chars))}</text>'
                f'<text x="{x + w - 26:.1f}" y="{ry + 23}" text-anchor="end" class="g sb" font-size="11.5">★ {esc(fmt_compact(repo.stars))}</text>'
            )
        return "".join(out)

    def _render_compact(self, stats: UserStats, opts: RenderOptions) -> str:
        pal = self._pal(opts)
        w = self.width
        body = ["", ""]
        name_x = 24
        if opts.show("avatar") and stats.avatar_b64:
            body.append(
                '<clipPath id="av"><circle cx="50" cy="48" r="26"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="24" y="22" width="52" height="52" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>'
            )
            name_x = 90
        meta = " · ".join(p for p in (f"@{stats.username}", stats.location, stats.company) if p)
        chip = truncate(opts.custom_title or "Developer overview", 26)
        chip_w = len(chip) * 7.2 + 44
        body.append(
            f'<text x="{name_x}" y="44" class="g t" font-size="21" font-weight="500">{esc(truncate(stats.display_name, 34))}</text>'
            f'<text x="{name_x}" y="66" class="g sb" font-size="12.5">{esc(truncate(meta, 58))}</text>'
            f'<rect x="{w - 24 - chip_w:.1f}" y="30" width="{chip_w:.1f}" height="30" rx="15" fill="{pal.chip}" stroke="{pal.border}"/>'
            + "".join(f'<circle cx="{w - 24 - chip_w + 16 + k * 6:.1f}" cy="45" r="2.6" fill="{c}"/>' for k, c in enumerate(ACCENTS))
            + f'<text x="{w - 24 - chip_w + 46:.1f}" y="49.5" class="g t" font-size="12" font-weight="500">{esc(chip)}</text>'
        )
        y = 94
        kpis = self._kpis(stats, opts, pal, y)
        if kpis:
            body.append(kpis)
            y += 96 + 14
        show_lang, show_repos = opts.show("languages"), opts.show("top_repos")
        panel_h = 252
        if show_lang and show_repos:
            body.append(self._donut(stats, pal, 24, y, 370, panel_h))
            body.append(self._services(stats, pal, 406, y, 370, panel_h))
        elif show_lang:
            body.append(self._donut(stats, pal, 24, y, w - 48, panel_h))
        elif show_repos:
            body.append(self._services(stats, pal, 24, y, w - 48, panel_h))
        if show_lang or show_repos:
            y += panel_h
        h = y + 24
        body[0] = f'<rect width="{w}" height="{h}" rx="20" fill="{pal.bg}"/>'
        return svg_document(w, h, "".join(body), style=self._style(pal), title=f"GitHub stats of @{stats.username}",
                            desc=f"{stats.display_name}: {stats.total_commits} commits, {stats.total_stars} stars")

    # ------------------------------------------------------------------ full layout

    def _style_full(self, pal: Palette) -> str:
        return self._style(pal) + (
            ".grow{transform-box:fill-box;transform-origin:left;animation:grow .9s cubic-bezier(.2,0,0,1) both}"
            "@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
            ".up{transform-box:fill-box;transform-origin:bottom;animation:up .8s cubic-bezier(.2,0,0,1) both}"
            "@keyframes up{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
            f".hd{{fill:{pal.sub};font-weight:500}}"
        )

    def _header_full(self, stats: UserStats, opts: RenderOptions, pal: Palette) -> str:
        w = self.width
        out = []
        name_x = 24
        if opts.show("avatar") and stats.avatar_b64:
            out.append(
                '<clipPath id="av"><circle cx="50" cy="48" r="26"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="24" y="22" width="52" height="52" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>'
                f'<circle cx="50" cy="48" r="26" fill="none" stroke="{pal.border}"/>'
            )
            name_x = 90
        parts = [f"@{stats.username}", stats.location, stats.company]
        if opts.show("age") and stats.account_age_years:
            parts.append(f"{stats.account_age_years} {'year' if stats.account_age_years == 1 else 'years'} on GitHub")
        meta = " · ".join(p for p in parts if p)
        chip = _fit(opts.custom_title or "Developer overview", 200, 12, True)
        chip_w = min(250, _px(chip, 12, True) + 58)
        out.append(
            f'<text x="{name_x}" y="44" class="g t" font-size="21" font-weight="500">{esc(_fit(stats.display_name, w - 70 - chip_w - name_x, 21, True))}</text>'
            f'<text x="{name_x}" y="66" class="g sb" font-size="12.5">{esc(_fit(meta, w - 40 - chip_w - name_x, 12.5))}</text>'
            f'<rect x="{w - 24 - chip_w:.1f}" y="30" width="{chip_w:.1f}" height="30" rx="15" fill="{pal.chip}" stroke="{pal.border}"/>'
            + "".join(f'<circle cx="{w - 24 - chip_w + 16 + k * 6:.1f}" cy="45" r="2.6" fill="{c}"/>' for k, c in enumerate(ACCENTS))
            + f'<text x="{w - 24 - chip_w + 46:.1f}" y="49.5" class="g t" font-size="12" font-weight="500">{esc(chip)}</text>'
        )
        return "".join(out)

    def _empty(self, pal: Palette, cx: float, cy: float, kind: int, title: str, hint: str) -> str:
        color = ACCENTS[kind % 4]
        return (
            f'<g class="pop" style="animation-delay:.3s">'
            f'<circle cx="{cx:.1f}" cy="{cy - 26:.1f}" r="22" fill="{color}" fill-opacity=".14"/>'
            f'{_shape(kind, cx, cy - 26, color)}'
            f'<text x="{cx:.1f}" y="{cy + 14:.1f}" text-anchor="middle" class="g t" font-size="13.5" font-weight="500">{esc(title)}</text>'
            f'<text x="{cx:.1f}" y="{cy + 33:.1f}" text-anchor="middle" class="g sb" font-size="11.5">{esc(hint)}</text>'
            "</g>"
        )

    def _repo_table(self, stats: UserStats, pal: Palette, x: float, y: int, w: float, h: int) -> str:
        repos = stats.top_repos[:10]
        sort_chip = "Sorted by stars"
        cw = _px(sort_chip, 11, True) + 34
        out = [
            self._card(pal, x, y, w, h, 0.2),
            f'<g class="pop" style="animation-delay:.2s">'
            f'<text x="{x + 20:.1f}" y="{y + 32}" class="g t" font-size="15" font-weight="500">Top repositories</text>'
            f'<rect x="{x + w - 16 - cw:.1f}" y="{y + 15}" width="{cw:.1f}" height="24" rx="8" fill="none" stroke="{pal.border}"/>'
            f'<polygon points="{x + w - 16 - cw + 12:.1f},{y + 24} {x + w - 16 - cw + 20:.1f},{y + 24} {x + w - 16 - cw + 16:.1f},{y + 30}" fill="{pal.sub}"/>'
            f'<text x="{x + w - 16 - cw + 26:.1f}" y="{y + 31}" class="g t" font-size="11" font-weight="500">{sort_chip}</text>'
            "</g>",
        ]
        if not repos:
            out.append(self._empty(pal, x + w / 2, y + h / 2 + 10, 1, "No public repositories yet",
                                   "Starred projects will be ranked here."))
            return "".join(out)
        forks_end = x + w - 20
        stars_end = forks_end - 52
        bar_w = 110 if w > 600 else 54
        bar_x = stars_end - 40 - bar_w
        lang_x = bar_x - 112
        name_x = x + 52
        hy = y + 52
        out.append(
            f'<line x1="{x + 1:.1f}" y1="{hy}" x2="{x + w - 1:.1f}" y2="{hy}" stroke="{pal.border}"/>'
            f'<text x="{x + 30:.1f}" y="{hy + 20}" text-anchor="middle" class="g hd" font-size="11.5">#</text>'
            f'<text x="{name_x:.1f}" y="{hy + 20}" class="g hd" font-size="11.5">Repository</text>'
            f'<text x="{lang_x:.1f}" y="{hy + 20}" class="g hd" font-size="11.5">Language</text>'
            f'<text x="{bar_x:.1f}" y="{hy + 20}" class="g hd" font-size="11.5">Stars</text>'
            f'<text x="{forks_end:.1f}" y="{hy + 20}" text-anchor="end" class="g hd" font-size="11.5">Forks</text>'
            f'<line x1="{x + 1:.1f}" y1="{hy + 30}" x2="{x + w - 1:.1f}" y2="{hy + 30}" stroke="{pal.border}"/>'
        )
        top = max(repo.stars for repo in repos) or 1
        for i, repo in enumerate(repos):
            ry = hy + 30 + i * 30
            mid = ry + 15
            podium = i < 3
            color = ACCENTS[i] if podium else pal.sub
            lang = repo.primary_language
            if lang:
                label = _fit(lang, bar_x - lang_x - 40, 11)
                pw = _px(label, 11) + 26
                lang_cell = (
                    f'<rect x="{lang_x:.1f}" y="{mid - 10}" width="{pw:.1f}" height="20" rx="6" fill="{esc(repo.language_color)}" fill-opacity=".16"/>'
                    f'<circle cx="{lang_x + 10:.1f}" cy="{mid}" r="3.5" fill="{esc(repo.language_color)}"/>'
                    f'<text x="{lang_x + 18:.1f}" y="{mid + 4}" class="g t" font-size="11">{esc(label)}</text>'
                )
            else:
                lang_cell = f'<text x="{lang_x + 6:.1f}" y="{mid + 4}" class="g sb" font-size="12">—</text>'
            fill = max(4.0, bar_w * repo.stars / top) if repo.stars else 0
            out.append(
                f'<g class="pop" style="animation-delay:{0.3 + i * 0.05:.2f}s">'
                + (f'<line x1="{x + 16:.1f}" y1="{ry}" x2="{x + w - 16:.1f}" y2="{ry}" stroke="{pal.border}" stroke-opacity=".6"/>' if i else "")
                + f'<circle cx="{x + 30:.1f}" cy="{mid}" r="10.5" fill="{color if podium else pal.chip}" fill-opacity="{".18" if podium else "1"}"/>'
                f'<text x="{x + 30:.1f}" y="{mid + 4}" text-anchor="middle" class="g" font-size="11" font-weight="500" '
                f'fill="{color if podium else pal.sub}">{i + 1}</text>'
                f'<text x="{name_x:.1f}" y="{mid + 4.5}" class="g t" font-size="13" font-weight="500">{esc(_fit(repo.name, lang_x - 14 - name_x, 13, True))}</text>'
                f"{lang_cell}"
                f'<rect x="{bar_x:.1f}" y="{mid - 2}" width="{bar_w}" height="4" rx="2" fill="{pal.track}"/>'
                + (f'<rect class="grow" x="{bar_x:.1f}" y="{mid - 2}" width="{fill:.1f}" height="4" rx="2" fill="{BLUE}"/>' if fill else "")
                + f'<text x="{stars_end:.1f}" y="{mid + 4}" text-anchor="end" class="g t" font-size="12.5" font-weight="500">{esc(fmt_compact(repo.stars))}</text>'
                f'<text x="{forks_end:.1f}" y="{mid + 4}" text-anchor="end" class="g sb" font-size="12.5">{esc(fmt_compact(repo.forks))}</text>'
                "</g>"
            )
        total = max(stats.public_repos, len(repos))
        fy = y + h - 16
        out.append(
            f'<line x1="{x + 1:.1f}" y1="{fy - 20}" x2="{x + w - 1:.1f}" y2="{fy - 20}" stroke="{pal.border}"/>'
            f'<text x="{x + w - 64:.1f}" y="{fy}" text-anchor="end" class="g sb" font-size="11.5">1–{len(repos)} of {esc(fmt_int(total))}</text>'
            f'<path d="M{x + w - 46:.1f},{fy - 9} l-4,4 4,4 M{x + w - 26:.1f},{fy - 9} l4,4 -4,4" fill="none" stroke="{pal.sub}" '
            'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" stroke-opacity=".6"/>'
        )
        return "".join(out)

    def _donut_full(self, stats: UserStats, pal: Palette, x: float, y: int, w: float, h: int) -> str:
        out = [
            self._card(pal, x, y, w, h, 0.25),
            f'<text x="{x + 20:.1f}" y="{y + 32}" class="g t" font-size="15" font-weight="500">Languages</text>',
        ]
        langs = stats.languages[:5]
        if not langs:
            out.append(self._empty(pal, x + w / 2, y + h / 2 + 14, 3, "No language data yet", "Push some code to see the mix."))
            return "".join(out)
        r = 40
        cx, cy = x + 20 + r + 7, y + 52 + (h - 52) / 2 - 6
        total = sum(lang.percentage for lang in langs) or 1
        common = f'cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="none" stroke-width="14" pathLength="100"'
        out.append(f'<circle {common} stroke="{pal.track}"/>')
        gap = 0.8 if len(langs) > 1 else 0
        offset = 0.0
        for lang in langs:
            share = lang.percentage / total * 100
            out.append(
                f'<circle class="ring" {common} stroke="{esc(lang.color)}" stroke-dasharray="{max(0.1, share - gap):.2f} 200" '
                f'transform="rotate({offset * 3.6 - 90:.2f} {cx:.1f} {cy:.1f})"/>'
            )
            offset += share
        out.append(
            f'<text x="{cx:.1f}" y="{cy + 3:.1f}" text-anchor="middle" class="g t" font-size="16" font-weight="500">{langs[0].percentage:.0f}%</text>'
            f'<text x="{cx:.1f}" y="{cy + 17:.1f}" text-anchor="middle" class="g sb" font-size="9.5">{esc(_fit(langs[0].name, 50, 9.5))}</text>'
        )
        lx = cx + r + 22
        top_y = cy - (len(langs) - 1) * 12
        for i, lang in enumerate(langs):
            ly = top_y + i * 24
            out.append(
                f'<rect x="{lx:.1f}" y="{ly - 9:.1f}" width="10" height="10" rx="3" fill="{esc(lang.color)}"/>'
                f'<text x="{lx + 17:.1f}" y="{ly:.1f}" class="g t" font-size="12">{esc(_fit(lang.name, x + w - 72 - lx, 12))}</text>'
                f'<text x="{x + w - 18:.1f}" y="{ly:.1f}" text-anchor="end" class="g sb" font-size="11.5">{lang.percentage:.1f}%</text>'
            )
        return "".join(out)

    def _highlight_items(self, stats: UserStats, opts: RenderOptions) -> list[tuple[str, str]]:
        items = [
            ("streak", "Best streak", f"{stats.longest_streak_days} days"),
            ("activity", "Last 12 months", fmt_int(stats.contributions_last_year)),
            ("prs", "Pull requests", fmt_int(stats.total_prs)),
            ("issues", "Issues", fmt_int(stats.total_issues)),
            ("forks", "Forks", fmt_int(stats.total_forks)),
            ("followers", "Followers", fmt_int(stats.followers)),
        ]
        return [(label, value) for key, label, value in items if opts.show(key)]

    def _highlights(self, items: list[tuple[str, str]], pal: Palette, x: float, y: int, w: float, h: int) -> str:
        out = [
            self._card(pal, x, y, w, h, 0.3),
            f'<text x="{x + 20:.1f}" y="{y + 32}" class="g t" font-size="15" font-weight="500">Highlights</text>',
        ]
        tw = (w - 36 - 10) / 2
        for i, (label, value) in enumerate(items):
            tx = x + 18 + (i % 2) * (tw + 10)
            ty = y + 48 + (i // 2) * 52
            color = ACCENTS[i % 4]
            out.append(
                f'<g class="pop" style="animation-delay:{0.35 + i * 0.05:.2f}s">'
                f'<rect x="{tx:.1f}" y="{ty}" width="{tw:.1f}" height="44" rx="12" fill="{pal.chip}"/>'
                f'<rect x="{tx + 10:.1f}" y="{ty + 13}" width="4" height="18" rx="2" fill="{color}"/>'
                f'<text x="{tx + 22:.1f}" y="{ty + 18}" class="g sb" font-size="10.5">{esc(label)}</text>'
                f'<text x="{tx + 22:.1f}" y="{ty + 36}" class="g t" font-size="15" font-weight="500">{esc(_fit(value, tw - 30, 15, True))}</text>'
                "</g>"
            )
        return "".join(out)

    def _activity(self, stats: UserStats, pal: Palette, x: float, y: int, w: float, h: int) -> str:
        activity = stats.recent_activity
        out = [
            self._card(pal, x, y, w, h, 0.4),
            f'<text x="{x + 20:.1f}" y="{y + 32}" class="g t" font-size="15" font-weight="500">Activity '
            f'<tspan class="sb" font-size="12" font-weight="400">· last 12 weeks</tspan></text>',
        ]
        split = x + 440
        # ---- heatmap + summary
        if activity and any(activity):
            cells, columns = _week_cells(stats)
            cell, gap = 14, 4
            gx, gy = x + 54, y + 52
            for row, label in ((0, "Mon"), (2, "Wed"), (4, "Fri")):
                out.append(f'<text x="{x + 20:.1f}" y="{gy + row * (cell + gap) + 11:.1f}" class="g sb" font-size="10.5">{label}</text>')
            peak = max(activity)
            out.append('<g class="pop" style="animation-delay:.45s">')
            for col, row, count in cells:
                level = 0 if count == 0 else min(4, 1 + int(3 * count / peak))
                out.append(
                    f'<rect x="{gx + col * (cell + gap):.1f}" y="{gy + row * (cell + gap):.1f}" width="{cell}" height="{cell}" rx="4" '
                    + (f'fill="{pal.track}"/>' if level == 0 else f'fill="{BLUE}" fill-opacity="{HEAT_OPACITY[level]}"/>')
                )
            out.append("</g>")
            sx = gx + columns * (cell + gap) + 16
            active = sum(1 for d in activity if d > 0)
            for k, (label, value, color) in enumerate((
                ("Total", fmt_int(sum(activity)), BLUE),
                ("Active days", f"{active}/{len(activity)}", GREEN),
                ("Busiest day", fmt_int(peak), YELLOW),
            )):
                ty = gy + k * 42
                out.append(
                    f'<circle cx="{sx + 4:.1f}" cy="{ty + 6}" r="4" fill="{color}"/>'
                    f'<text x="{sx + 14:.1f}" y="{ty + 10}" class="g sb" font-size="11">{label}</text>'
                    f'<text x="{sx + 14:.1f}" y="{ty + 30}" class="g t" font-size="17" font-weight="500">{esc(value)}</text>'
                )
            lx = split - 20 - 26 - 5 * 14 - 28
            out.append(f'<text x="{lx:.1f}" y="{y + 31}" class="g sb" font-size="10">Less</text>')
            for k in range(5):
                out.append(
                    f'<rect x="{lx + 26 + k * 14:.1f}" y="{y + 22}" width="11" height="11" rx="3" '
                    + (f'fill="{pal.track}"/>' if k == 0 else f'fill="{BLUE}" fill-opacity="{HEAT_OPACITY[k]}"/>')
                )
            out.append(f'<text x="{split - 20:.1f}" y="{y + 31}" text-anchor="end" class="g sb" font-size="10">More</text>')
        else:
            out.append(self._empty(pal, (x + split) / 2, y + h / 2 + 10, 0, "No recent activity",
                                   "Nothing contributed in the last 12 weeks."))
        out.append(f'<line x1="{split:.1f}" y1="{y + 20}" x2="{split:.1f}" y2="{y + h - 20}" stroke="{pal.border}"/>')
        # ---- weekday bars
        totals = (list(stats.weekday_totals) + [0] * 7)[:7]
        peak_i = max(range(7), key=lambda d: totals[d])
        peak = totals[peak_i]
        left, right = split + 22, x + w - 20
        out.append(f'<text x="{left:.1f}" y="{y + 32}" class="g t" font-size="13" font-weight="500">By weekday</text>')
        if peak:
            chip = f"Peak · {WEEKDAYS[peak_i]}"
            pw = _px(chip, 11, True) + 20
            out.append(
                f'<rect x="{right - pw:.1f}" y="{y + 17}" width="{pw:.1f}" height="22" rx="11" fill="{BLUE}" fill-opacity=".16"/>'
                f'<text x="{right - pw / 2:.1f}" y="{y + 32}" text-anchor="middle" class="g" fill="{BLUE}" font-size="11" font-weight="500">{chip}</text>'
            )
        base, top = y + h - 36, y + 66
        slot = (right - left) / 7
        bw = min(22, slot * 0.55)
        out.append(f'<line x1="{left:.1f}" y1="{base}" x2="{right:.1f}" y2="{base}" stroke="{pal.border}"/>')
        for d, value in enumerate(totals):
            cx = left + slot * (d + 0.5)
            is_peak = bool(peak) and d == peak_i
            bh = max(bw, (base - top) * value / peak) if peak and value else 0
            if peak:
                out.append(f'<rect x="{cx - bw / 2:.1f}" y="{top}" width="{bw:.1f}" height="{base - top - 1}" rx="{bw / 2:.1f}" fill="{pal.track}" fill-opacity=".55"/>')
            if bh:
                out.append(
                    f'<rect class="up" style="animation-delay:{0.45 + d * 0.05:.2f}s" x="{cx - bw / 2:.1f}" y="{base - 1 - bh:.1f}" '
                    f'width="{bw:.1f}" height="{bh:.1f}" rx="{bw / 2:.1f}" fill="{BLUE}" fill-opacity="{1 if is_peak else .42}"/>'
                )
            out.append(
                f'<text x="{cx:.1f}" y="{base + 17}" text-anchor="middle" class="g {"t" if is_peak else "sb"}" font-size="11"'
                f'{" font-weight=\"500\"" if is_peak else ""}>{WEEKDAYS[d][0]}</text>'
            )
        if peak:
            cx = left + slot * (peak_i + 0.5)
            out.append(f'<text x="{cx:.1f}" y="{top - 6}" text-anchor="middle" class="g t" font-size="10.5" font-weight="500">{esc(fmt_compact(peak))}</text>')
        else:
            out.append(f'<text x="{(left + right) / 2:.1f}" y="{(top + base) / 2 + 4:.1f}" text-anchor="middle" class="g sb" font-size="12">No contributions yet</text>')
        return "".join(out)

    def _render_full(self, stats: UserStats, opts: RenderOptions) -> str:
        pal = self._pal(opts)
        w = self.width
        body = ["", self._header_full(stats, opts, pal)]
        y = 94
        kpis = self._kpis(stats, opts, pal, y)
        if kpis:
            body.append(kpis)
            y += 96 + 14

        side = []
        if opts.show("languages"):
            side.append(("lang", 184))
        items = self._highlight_items(stats, opts)
        if items:
            side.append(("hl", 60 + 52 * ((len(items) + 1) // 2)))
        if opts.show("top_repos"):
            side_h = sum(h for _, h in side) + 12 * (len(side) - 1)
            main_h = max(side_h, 52 + 30 + 30 * max(3, len(stats.top_repos[:10])) + 44, 250)
            if side:
                body.append(self._repo_table(stats, pal, 24, y, 476, main_h))
                sy, free = y, main_h - side_h
                for k, (kind, sh) in enumerate(side):
                    sh += free if k == len(side) - 1 else 0  # last card absorbs the slack
                    if kind == "lang":
                        body.append(self._donut_full(stats, pal, 512, sy, 264, sh))
                    else:
                        body.append(self._highlights(items, pal, 512, sy, 264, sh))
                    sy += sh + 12
            else:
                body.append(self._repo_table(stats, pal, 24, y, w - 48, main_h))
            y += main_h + 14
        elif side:
            sh = max(h for _, h in side)
            cw = (w - 48 - 12 * (len(side) - 1)) / len(side)
            for k, (kind, _) in enumerate(side):
                sx = 24 + k * (cw + 12)
                if kind == "lang":
                    body.append(self._donut_full(stats, pal, sx, y, cw, sh))
                else:
                    body.append(self._highlights(items, pal, sx, y, cw, sh))
            y += sh + 14

        if opts.show("activity"):
            body.append(self._activity(stats, pal, 24, y, w - 48, 196))
            y += 196 + 14
        h = max(y + 10, 100)
        body[0] = f'<rect width="{w}" height="{h}" rx="20" fill="{pal.bg}"/>'
        return svg_document(w, h, "".join(body), style=self._style_full(pal), title=f"GitHub stats of @{stats.username}",
                            desc=f"{stats.display_name}: {stats.total_commits} commits, {stats.total_stars} stars, "
                                 f"top {min(10, len(stats.top_repos))} repositories")

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        if opts.layout == "full":
            return self._render_full(stats, opts)
        return self._render_compact(stats, opts)

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        pal = self._pal(opts)
        w, h = self.width, 128
        body = (
            f'<rect width="{w}" height="{h}" rx="20" fill="{pal.bg}"/>'
            + self._card(pal, 24, 24, w - 48, 80)
            + f'<circle cx="64" cy="64" r="18" fill="{RED}" fill-opacity=".14"/>'
            + f'<path d="M64,55 V66 M64,72 V73" stroke="{RED}" stroke-width="3" stroke-linecap="round"/>'
            + f'<text x="96" y="58" class="g t" font-size="16" font-weight="500">{esc(truncate(title, 60))}</text>'
            + f'<text x="96" y="80" class="g sb" font-size="12.5">{esc(truncate(detail, 90))}</text>'
        )
        return svg_document(w, h, body, style=self._style(pal), title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        pal = self._pal(opts)
        w, h = 520, 60
        text = f"Visitante de {truncate(label, 34)}"
        body = (
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="29" fill="{pal.card}" stroke="{pal.border}"/>'
            + "".join(f'<circle cx="{26 + k * 9}" cy="30" r="3.6" fill="{c}"/>' for k, c in enumerate(ACCENTS))
            + f'<text x="72" y="35" class="g t" font-size="14" font-weight="500">{esc(text)}</text>'
        )
        return svg_document(w, h, body, style=self._style(pal), title=text)

