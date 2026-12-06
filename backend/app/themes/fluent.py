from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone

from ..models import UserStats
from .base import (
    SANS, RenderOptions, Theme, esc, fmt_compact, fmt_int, fmt_month, star_points, svg_document, truncate,
)


@dataclass(frozen=True)
class Palette:
    bg: str
    card: str
    border: str
    text: str
    sub: str
    accent: str
    track: str
    shadow: str
    error: str


LIGHT = Palette("#F3F2F1", "#FFFFFF", "#EDEBE9", "#323130", "#605E5C", "#0078D4", "#EDEBE9", ".13", "#A4262C")
DARK = Palette("#1B1A19", "#252423", "#3B3A39", "#F3F2F1", "#C8C6C4", "#2899F5", "#3B3A39", ".45", "#F1707B")


def _icon(kind: str, cx: float, cy: float, color: str) -> str:
    """Small 16px line icons drawn around (cx, cy)."""
    stroke = f'fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "commits":
        return (f'<circle cx="{cx}" cy="{cy}" r="3.6" {stroke}/>'
                f'<path d="M{cx - 8},{cy} H{cx - 3.6} M{cx + 3.6},{cy} H{cx + 8}" {stroke}/>')
    if kind == "repos":
        return (f'<path d="M{cx - 6},{cy + 6} V{cy - 6} a2,2 0 0 1 2,-2 H{cx + 6} V{cy + 4} H{cx - 4} '
                f'a2,2 0 0 0 -2,2" {stroke}/>')
    if kind == "stars":
        return f'<polygon points="{star_points(cx, cy + 0.5, 7.5, 3.2)}" {stroke}/>'
    if kind == "streak":
        return f'<path d="M{cx + 1},{cy - 8} L{cx - 5},{cy + 1} H{cx} L{cx - 1},{cy + 8} L{cx + 5},{cy - 1} H{cx} Z" {stroke}/>'
    if kind == "prs":
        return (f'<circle cx="{cx - 4}" cy="{cy - 5}" r="2" {stroke}/><circle cx="{cx - 4}" cy="{cy + 5}" r="2" {stroke}/>'
                f'<circle cx="{cx + 4}" cy="{cy + 5}" r="2" {stroke}/>'
                f'<path d="M{cx - 4},{cy - 3} V{cy + 3} M{cx + 4},{cy + 3} V{cy - 2} a2,2 0 0 0 -2,-2 H{cx}" {stroke}/>')
    if kind == "code":
        return f'<path d="M{cx - 3},{cy - 6} L{cx - 9},{cy} L{cx - 3},{cy + 6} M{cx + 3},{cy - 6} L{cx + 9},{cy} L{cx + 3},{cy + 6}" {stroke}/>'
    if kind == "issues":
        return (f'<circle cx="{cx}" cy="{cy}" r="7" {stroke}/>'
                f'<circle cx="{cx}" cy="{cy}" r="1.4" fill="{color}"/>')
    if kind == "forks":
        return (f'<circle cx="{cx - 4.5}" cy="{cy - 5.5}" r="2" {stroke}/><circle cx="{cx + 4.5}" cy="{cy - 5.5}" r="2" {stroke}/>'
                f'<circle cx="{cx}" cy="{cy + 6}" r="2" {stroke}/>'
                f'<path d="M{cx - 4.5},{cy - 3.5} V{cy - 2} a2,2 0 0 0 2,2 H{cx + 2.5} a2,2 0 0 0 2,-2 V{cy - 3.5} M{cx},{cy} V{cy + 4}" {stroke}/>')
    # followers / generic
    return (f'<circle cx="{cx}" cy="{cy - 3}" r="3.4" {stroke}/>'
            f'<path d="M{cx - 6},{cy + 7} a6,5 0 0 1 12,0" {stroke}/>')


WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
HEAT_OPACITY = (0, ".25", ".5", ".75", "1")


def _fit(text: str | None, max_px: float, size: float, bold: bool = False) -> str:
    """truncate() by estimated rendered width, so wide glyphs (W, M, CJK) never overflow a column."""
    def width(ch: str) -> float:
        if ch in "iljtf.,:;'|!()[] ":
            return 0.3
        if ch in "mwMW@%" or ord(ch) > 0x2E80:
            return 0.92
        if ch.isupper() or ch.isdigit() or ch in "&#$?":
            return 0.66
        return 0.54
    text = " ".join((text or "").split())
    budget = max_px / (size * (1.06 if bold else 1.0))
    used = 0.0
    for i, ch in enumerate(text):
        used += width(ch)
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


class FluentTheme(Theme):
    id = "fluent"
    name = "Fluent Enterprise"
    group = "corporate"
    description = "Painel executivo no estilo Fluent: cards de KPI, barra de linguagens e entregas principais. layout=full traz data grid do top 10, heatmap e dias da semana."
    modes = ("light", "dark")
    layouts = ("compact", "full")

    width = 800

    def _palette(self, opts: RenderOptions) -> Palette:
        return LIGHT if opts.mode == "light" else DARK

    def _style(self, pal: Palette) -> str:
        return (
            f".f{{font-family:{SANS}}}.t{{fill:{pal.text}}}.sb{{fill:{pal.sub}}}.a{{fill:{pal.accent}}}"
            ".in{animation:in .5s ease-out both}@keyframes in{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}"
            ".grow{transform-box:fill-box;transform-origin:left;animation:grow .9s ease-out both}"
            "@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
        )

    def _defs(self, pal: Palette) -> str:
        return (
            '<defs><filter id="sh" x="-10%" y="-10%" width="120%" height="140%">'
            f'<feDropShadow dx="0" dy="1.6" stdDeviation="1.8" flood-color="#000" flood-opacity="{pal.shadow}"/></filter></defs>'
        )

    def _card(self, pal: Palette, x: float, y: float, w: float, h: float, delay: float = 0) -> str:
        return (f'<rect class="in" style="animation-delay:{delay:.2f}s" x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="6" '
                f'fill="{pal.card}" stroke="{pal.border}" filter="url(#sh)"/>')

    def _kpis(self, stats: UserStats, opts: RenderOptions, pal: Palette, y: int) -> str:
        candidates = [
            ("commits", "Commits", fmt_int(stats.total_commits), "all time"),
            ("repos", "Repositories", fmt_int(stats.public_repos), "public"),
            ("stars", "Stars", fmt_int(stats.total_stars), "earned"),
            ("streak", "Active streak", str(stats.streak_days), "days"),
            ("prs", "Pull requests", fmt_int(stats.total_prs), "opened"),
            ("followers", "Followers", fmt_int(stats.followers), "people"),
        ]
        cards = [c for c in candidates if opts.show(c[0])][:4]
        if not cards:
            return ""
        gap, x0, total = 12, 24, self.width - 48
        cw = (total - gap * (len(cards) - 1)) / len(cards)
        out = []
        for i, (key, label, value, hint) in enumerate(cards):
            x = x0 + i * (cw + gap)
            out.append(self._card(pal, x, y, cw, 88, i * 0.08))
            out.append(
                f'<g class="in" style="animation-delay:{i * 0.08:.2f}s">'
                f'<rect x="{x + 16:.1f}" y="{y + 14}" width="28" height="28" rx="6" fill="{pal.accent}" fill-opacity=".12"/>'
                f'{_icon(key, x + 30, y + 28, pal.accent)}'
                f'<text x="{x + 54:.1f}" y="{y + 32}" class="f sb" font-size="12">{esc(label)}</text>'
                f'<text x="{x + 16:.1f}" y="{y + 72}" class="f t" font-size="26" font-weight="600">{esc(value)}</text>'
                f'<text x="{x + cw - 16:.1f}" y="{y + 72}" text-anchor="end" class="f sb" font-size="11">{hint}</text>'
                "</g>"
            )
        return "".join(out)

    def _languages(self, stats: UserStats, pal: Palette, x: float, y: int, w: float, h: int) -> str:
        out = [
            self._card(pal, x, y, w, h, 0.3),
            f'<text x="{x + 18:.1f}" y="{y + 30}" class="f t" font-size="14" font-weight="600">Languages</text>',
            f'<text x="{x + w - 18:.1f}" y="{y + 30}" text-anchor="end" class="f sb" font-size="11">by bytes · top 5</text>',
        ]
        langs = stats.languages[:5]
        if not langs:
            out.append(f'<text x="{x + 18:.1f}" y="{y + 70}" class="f sb" font-size="12">No language data yet</text>')
            return "".join(out)
        bar_w = w - 36
        total = sum(lang.percentage for lang in langs) or 1
        out.append(f'<clipPath id="lb"><rect x="{x + 18:.1f}" y="{y + 48}" width="{bar_w:.1f}" height="10" rx="5"/></clipPath>')
        out.append(f'<g clip-path="url(#lb)"><rect x="{x + 18:.1f}" y="{y + 48}" width="{bar_w:.1f}" height="10" fill="{pal.track}"/>')
        cursor = x + 18
        for lang in langs:
            seg = bar_w * lang.percentage / total
            out.append(f'<rect class="grow" x="{cursor:.1f}" y="{y + 48}" width="{seg:.1f}" height="10" fill="{esc(lang.color)}"/>')
            cursor += seg
        out.append("</g>")
        for i, lang in enumerate(langs):
            ry = y + 90 + i * 30
            track_x, track_w = x + w * 0.48, w * 0.30
            out.append(
                f'<circle cx="{x + 24:.1f}" cy="{ry - 4}" r="5" fill="{esc(lang.color)}"/>'
                f'<text x="{x + 38:.1f}" y="{ry}" class="f t" font-size="13">{esc(truncate(lang.name, 18))}</text>'
                f'<rect x="{track_x:.1f}" y="{ry - 6}" width="{track_w:.1f}" height="4" rx="2" fill="{pal.track}"/>'
                f'<rect class="grow" x="{track_x:.1f}" y="{ry - 6}" width="{max(2, track_w * lang.percentage / 100):.1f}" '
                f'height="4" rx="2" fill="{pal.accent}"/>'
                f'<text x="{x + w - 18:.1f}" y="{ry}" text-anchor="end" class="f sb" font-size="12">{lang.percentage:.1f}%</text>'
            )
        return "".join(out)

    def _deliverables(self, stats: UserStats, pal: Palette, x: float, y: int, w: float, h: int) -> str:
        out = [
            self._card(pal, x, y, w, h, 0.4),
            f'<text x="{x + 18:.1f}" y="{y + 30}" class="f t" font-size="14" font-weight="600">Key deliverables</text>',
            f'<text x="{x + w - 18:.1f}" y="{y + 30}" text-anchor="end" class="f sb" font-size="11">top repositories</text>',
        ]
        if not stats.top_repos:
            out.append(f'<text x="{x + 18:.1f}" y="{y + 70}" class="f sb" font-size="12">No public repositories yet</text>')
        desc_chars = int((w - 36) / 6.4)
        for i, repo in enumerate(stats.top_repos[:3]):
            ry = y + 62 + i * 64
            if i:
                out.append(f'<line x1="{x + 18:.1f}" y1="{ry - 17}" x2="{x + w - 18:.1f}" y2="{ry - 17}" stroke="{pal.border}"/>')
            meta_x = x + 18
            badge = ""
            if repo.primary_language:
                bw = len(truncate(repo.primary_language, 14)) * 6.6 + 22
                badge = (
                    f'<rect x="{meta_x:.1f}" y="{ry + 26}" width="{bw:.1f}" height="18" rx="9" fill="{esc(repo.language_color)}" fill-opacity=".18"/>'
                    f'<circle cx="{meta_x + 10:.1f}" cy="{ry + 35}" r="3.5" fill="{esc(repo.language_color)}"/>'
                    f'<text x="{meta_x + 18:.1f}" y="{ry + 39}" class="f t" font-size="11">{esc(truncate(repo.primary_language, 14))}</text>'
                )
                meta_x += bw + 10
            updated = fmt_month(repo.updated_at)
            out.append(
                f'<text x="{x + 18:.1f}" y="{ry}" class="f a" font-size="14" font-weight="600">{esc(truncate(repo.name, 34))}</text>'
                f'<text x="{x + 18:.1f}" y="{ry + 18}" class="f sb" font-size="12">{esc(truncate(repo.description or "No description", desc_chars))}</text>'
                f"{badge}"
                f'<text x="{meta_x:.1f}" y="{ry + 39}" class="f sb" font-size="11">★ {esc(fmt_compact(repo.stars))}'
                f'{"   · Updated " + esc(updated) if updated else ""}</text>'
            )
        return "".join(out)

    def _header(self, stats: UserStats, opts: RenderOptions, pal: Palette, full: bool = False) -> str:
        out = []
        name_x = 24
        if opts.show("avatar") and stats.avatar_b64:
            out.append(
                '<clipPath id="av"><circle cx="48" cy="48" r="24"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="24" y="24" width="48" height="48" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>'
                f'<circle cx="48" cy="48" r="24" fill="none" stroke="{pal.border}"/>'
            )
            name_x = 84
        meta = " · ".join(p for p in (f"@{stats.username}", stats.location, stats.company) if p)
        today = datetime.now(timezone.utc).strftime("%d %b %Y")
        if full:
            title = _fit(opts.custom_title or "GitHub overview", 220, 13, True)
            out.append(
                f'<text x="{name_x}" y="44" class="f t" font-size="20" font-weight="600">{esc(_fit(stats.display_name, 500 - name_x, 20, True))}</text>'
                f'<text x="{name_x}" y="66" class="f sb" font-size="12">{esc(_fit(meta, 500 - name_x, 12))}</text>'
                f'<text x="{self.width - 24}" y="44" text-anchor="end" class="f t" font-size="13" font-weight="600">{esc(title)}</text>'
                f'<text x="{self.width - 24}" y="64" text-anchor="end" class="f sb" font-size="11">Updated {today}</text>'
            )
            return "".join(out)
        out.append(
            f'<text x="{name_x}" y="44" class="f t" font-size="20" font-weight="600">{esc(truncate(stats.display_name, 34))}</text>'
            f'<text x="{name_x}" y="66" class="f sb" font-size="12">{esc(truncate(meta, 60))}</text>'
            f'<text x="{self.width - 24}" y="44" text-anchor="end" class="f t" font-size="13" font-weight="600">'
            f'{esc(truncate(opts.custom_title or "GitHub overview", 28))}</text>'
            f'<text x="{self.width - 24}" y="64" text-anchor="end" class="f sb" font-size="11">Updated {today}</text>'
        )
        return "".join(out)

    def _render_compact(self, stats: UserStats, opts: RenderOptions) -> str:
        pal = self._palette(opts)
        w = self.width
        body = [self._defs(pal), "", self._header(stats, opts, pal)]
        y = 92
        kpis = self._kpis(stats, opts, pal, y)
        if kpis:
            body.append(kpis)
            y += 88 + 16
        show_lang, show_repos = opts.show("languages"), opts.show("top_repos")
        panel_h = 246
        if show_lang and show_repos:
            body.append(self._languages(stats, pal, 24, y, 364, panel_h))
            body.append(self._deliverables(stats, pal, 400, y, 376, panel_h))
        elif show_lang:
            body.append(self._languages(stats, pal, 24, y, w - 48, panel_h))
        elif show_repos:
            body.append(self._deliverables(stats, pal, 24, y, w - 48, panel_h))
        if show_lang or show_repos:
            y += panel_h
        h = y + 24
        body[1] = f'<rect width="{w}" height="{h}" rx="8" fill="{pal.bg}"/>'
        return svg_document(w, h, "".join(body), style=self._style(pal), title=f"GitHub stats of @{stats.username}",
                            desc=f"{stats.display_name}: {stats.total_commits} commits, {stats.total_stars} stars")

    # ------------------------------------------------------------------ full layout
    full_height = 842  # with every section visible; shrinks when sections are hidden

    def _style_full(self, pal: Palette) -> str:
        return self._style(pal) + (
            ".up{transform-box:fill-box;transform-origin:bottom;animation:up .8s ease-out both}"
            "@keyframes up{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
            f".hd{{fill:{pal.sub};font-weight:600}}"
        )

    def _empty(self, pal: Palette, cx: float, cy: float, icon: str, title: str, hint: str) -> str:
        return (
            f'<g class="in" style="animation-delay:.3s">'
            f'<circle cx="{cx:.1f}" cy="{cy - 24:.1f}" r="20" fill="{pal.accent}" fill-opacity=".1"/>'
            f'{_icon(icon, cx, cy - 24, pal.accent)}'
            f'<text x="{cx:.1f}" y="{cy + 14:.1f}" text-anchor="middle" class="f t" font-size="13" font-weight="600">{esc(title)}</text>'
            f'<text x="{cx:.1f}" y="{cy + 32:.1f}" text-anchor="middle" class="f sb" font-size="11.5">{esc(hint)}</text>'
            "</g>"
        )

    def _full_kpis(self, stats: UserStats, opts: RenderOptions, pal: Palette, y: int) -> str:
        candidates = [
            ("commits", "Commits", stats.total_commits, "all time"),
            ("prs", "Pull requests", stats.total_prs, "opened"),
            ("issues", "Issues", stats.total_issues, "opened"),
            ("stars", "Stars", stats.total_stars, "earned"),
            ("forks", "Forks", stats.total_forks, "received"),
            ("followers", "Followers", stats.followers, "people"),
        ]
        tiles = [c for c in candidates if opts.show(c[0])]
        if not tiles:
            return ""
        gap, total = 12, self.width - 48
        cw = (total - gap * (len(tiles) - 1)) / len(tiles)
        out = []
        for i, (key, label, value, hint) in enumerate(tiles):
            x = 24 + i * (cw + gap)
            shown = fmt_compact(value) if value >= 100_000 else fmt_int(value)
            out.append(self._card(pal, x, y, cw, 98, i * 0.06))
            out.append(
                f'<g class="in" style="animation-delay:{i * 0.06:.2f}s">'
                f'<rect x="{x + 14:.1f}" y="{y + 14}" width="26" height="26" rx="6" fill="{pal.accent}" fill-opacity=".12"/>'
                f'{_icon(key, x + 27, y + 27, pal.accent)}'
                f'<text x="{x + cw - 14:.1f}" y="{y + 31}" text-anchor="end" class="f sb" font-size="11">{hint}</text>'
                f'<text x="{x + 14:.1f}" y="{y + 68}" class="f t" font-size="24" font-weight="600">{esc(shown)}</text>'
                f'<text x="{x + 14:.1f}" y="{y + 86}" class="f sb" font-size="12">{esc(label)}</text>'
                "</g>"
            )
        return "".join(out)

    def _repo_grid(self, stats: UserStats, pal: Palette, x: float, y: int, w: float, h: int) -> str:
        repos = stats.top_repos[:10]
        out = [
            self._card(pal, x, y, w, h, 0.2),
            f'<g class="in" style="animation-delay:.2s">'
            f'<text x="{x + 18:.1f}" y="{y + 30}" class="f t" font-size="14" font-weight="600">Top repositories</text>'
            f'<text x="{x + w - 18:.1f}" y="{y + 30}" text-anchor="end" class="f sb" font-size="11">ranked by stars · top {len(repos) or 10}</text>'
            "</g>",
        ]
        if not repos:
            out.append(self._empty(pal, x + w / 2, y + h / 2 + 10, "repos", "No public repositories yet",
                                   "Starred projects will be listed here."))
            return "".join(out)
        forks_end = x + w - 18
        stars_end = forks_end - 56
        bar_w = 120 if w > 600 else 58
        bar_x = stars_end - 44 - bar_w
        lang_x = bar_x - 104
        name_x = x + 46
        hy = y + 44
        out.append(
            f'<rect x="{x + 1:.1f}" y="{hy}" width="{w - 2:.1f}" height="28" fill="{pal.bg}"/>'
            f'<line x1="{x + 1:.1f}" y1="{hy + 28}" x2="{x + w - 1:.1f}" y2="{hy + 28}" stroke="{pal.border}"/>'
            f'<text x="{x + 32:.1f}" y="{hy + 18}" text-anchor="end" class="f hd" font-size="11.5">#</text>'
            f'<text x="{name_x:.1f}" y="{hy + 18}" class="f hd" font-size="11.5">Repository</text>'
            f'<text x="{lang_x:.1f}" y="{hy + 18}" class="f hd" font-size="11.5">Language</text>'
            f'<text x="{bar_x:.1f}" y="{hy + 18}" class="f hd" font-size="11.5">Stars</text>'
            f'<text x="{forks_end:.1f}" y="{hy + 18}" text-anchor="end" class="f hd" font-size="11.5">Forks</text>'
        )
        top = max(repo.stars for repo in repos) or 1
        for i, repo in enumerate(repos):
            ry = hy + 28 + i * 30
            mid = ry + 19
            lang = repo.primary_language
            lang_cell = (
                f'<circle cx="{lang_x + 4:.1f}" cy="{mid - 4}" r="4" fill="{esc(repo.language_color)}"/>'
                f'<text x="{lang_x + 14:.1f}" y="{mid}" class="f t" font-size="12">{esc(_fit(lang, bar_x - lang_x - 26, 12))}</text>'
                if lang else f'<text x="{lang_x:.1f}" y="{mid}" class="f sb" font-size="12">—</text>'
            )
            fill = max(2.0, bar_w * repo.stars / top) if repo.stars else 0
            out.append(
                f'<g class="in" style="animation-delay:{0.3 + i * 0.05:.2f}s">'
                + (f'<line x1="{x + 18:.1f}" y1="{ry}" x2="{x + w - 18:.1f}" y2="{ry}" stroke="{pal.border}" stroke-opacity=".7"/>' if i else "")
                + (f'<rect x="{x + 1:.1f}" y="{ry + 4}" width="3" height="22" rx="1.5" fill="{pal.accent}"/>' if i == 0 else "")
                + f'<text x="{x + 32:.1f}" y="{mid}" text-anchor="end" class="f sb" font-size="12">{i + 1}</text>'
                f'<text x="{name_x:.1f}" y="{mid}" class="f a" font-size="13" font-weight="600">{esc(_fit(repo.name, lang_x - 16 - name_x, 13, True))}</text>'
                f"{lang_cell}"
                f'<rect x="{bar_x:.1f}" y="{mid - 7}" width="{bar_w}" height="6" rx="3" fill="{pal.track}"/>'
                + (f'<rect class="grow" x="{bar_x:.1f}" y="{mid - 7}" width="{fill:.1f}" height="6" rx="3" fill="{pal.accent}"/>' if fill else "")
                + f'<text x="{stars_end:.1f}" y="{mid}" text-anchor="end" class="f t" font-size="12.5" font-weight="600">{esc(fmt_compact(repo.stars))}</text>'
                f'<text x="{forks_end:.1f}" y="{mid}" text-anchor="end" class="f sb" font-size="12.5">{esc(fmt_compact(repo.forks))}</text>'
                "</g>"
            )
        total = max(stats.public_repos, len(repos))
        out.append(
            f'<text x="{x + 18:.1f}" y="{y + h - 14}" class="f sb" font-size="11">'
            f'Showing {len(repos)} of {esc(fmt_int(total))} public repositories</text>'
        )
        return "".join(out)

    def _languages_full(self, stats: UserStats, pal: Palette, x: float, y: int, w: float, h: int) -> str:
        out = [
            self._card(pal, x, y, w, h, 0.25),
            f'<text x="{x + 18:.1f}" y="{y + 30}" class="f t" font-size="14" font-weight="600">Languages</text>',
            f'<text x="{x + w - 18:.1f}" y="{y + 30}" text-anchor="end" class="f sb" font-size="11">by bytes</text>',
        ]
        langs = stats.languages[:5]
        if not langs:
            out.append(self._empty(pal, x + w / 2, y + h / 2 + 12, "code", "No language data yet",
                                   "Push some code to see the mix."))
            return "".join(out)
        bar_w = w - 36
        total = sum(lang.percentage for lang in langs) or 1
        out.append(f'<clipPath id="lbf"><rect x="{x + 18:.1f}" y="{y + 46}" width="{bar_w:.1f}" height="8" rx="4"/></clipPath>')
        out.append(f'<g clip-path="url(#lbf)"><rect x="{x + 18:.1f}" y="{y + 46}" width="{bar_w:.1f}" height="8" fill="{pal.track}"/>')
        cursor = x + 18
        for lang in langs:
            seg = bar_w * lang.percentage / total
            out.append(f'<rect class="grow" x="{cursor:.1f}" y="{y + 46}" width="{seg:.1f}" height="8" fill="{esc(lang.color)}"/>')
            cursor += seg
        out.append("</g>")
        for i, lang in enumerate(langs):
            ry = y + 82 + i * 24
            out.append(
                f'<circle cx="{x + 23:.1f}" cy="{ry - 4}" r="4.5" fill="{esc(lang.color)}"/>'
                f'<text x="{x + 36:.1f}" y="{ry}" class="f t" font-size="12.5">{esc(_fit(lang.name, w - 112, 12.5))}</text>'
                f'<text x="{x + w - 18:.1f}" y="{ry}" text-anchor="end" class="f sb" font-size="12">{lang.percentage:.1f}%</text>'
            )
        return "".join(out)

    def _insight_rows(self, stats: UserStats, opts: RenderOptions) -> list[tuple[str, str]]:
        rows = [
            ("streak", "Current streak", f"{stats.streak_days} days"),
            ("streak", "Longest streak", f"{stats.longest_streak_days} days"),
            ("activity", "Contributions (12 mo)", fmt_int(stats.contributions_last_year)),
            ("repos", "Repositories", fmt_int(stats.public_repos)),
            ("age", "Account age", f"{stats.account_age_years} {'year' if stats.account_age_years == 1 else 'years'}"),
        ]
        return [(label, value) for key, label, value in rows if opts.show(key)]

    def _insights(self, rows: list[tuple[str, str]], pal: Palette, x: float, y: int, w: float, h: int) -> str:
        out = [
            self._card(pal, x, y, w, h, 0.3),
            f'<text x="{x + 18:.1f}" y="{y + 30}" class="f t" font-size="14" font-weight="600">Profile insights</text>',
        ]
        for i, (label, value) in enumerate(rows):
            ry = y + 62 + i * 24
            if i:
                out.append(f'<line x1="{x + 18:.1f}" y1="{ry - 16}" x2="{x + w - 18:.1f}" y2="{ry - 16}" stroke="{pal.border}" stroke-opacity=".7"/>')
            out.append(
                f'<text x="{x + 18:.1f}" y="{ry}" class="f sb" font-size="12">{esc(label)}</text>'
                f'<text x="{x + w - 18:.1f}" y="{ry}" text-anchor="end" class="f t" font-size="12.5" font-weight="600">{esc(value)}</text>'
            )
        return "".join(out)

    def _heatmap_card(self, stats: UserStats, pal: Palette, x: float, y: int, w: float, h: int) -> str:
        activity = stats.recent_activity
        active = sum(1 for d in activity if d > 0)
        out = [
            self._card(pal, x, y, w, h, 0.35),
            f'<text x="{x + 18:.1f}" y="{y + 30}" class="f t" font-size="14" font-weight="600">Activity '
            f'<tspan class="sb" font-size="11" font-weight="400">· last 12 weeks</tspan></text>',
        ]
        if not activity or not any(activity):
            out.append(self._empty(pal, x + w / 2, y + h / 2 + 12, "streak", "No recent activity",
                                   "Nothing contributed in the last 12 weeks."))
            return "".join(out)
        cells, columns = _week_cells(stats)
        cell, gap = 13, 3
        gx, gy = x + 50, y + 50
        for row, label in ((0, "Mon"), (2, "Wed"), (4, "Fri")):
            out.append(f'<text x="{x + 18:.1f}" y="{gy + row * (cell + gap) + 10:.1f}" class="f sb" font-size="10">{label}</text>')
        peak = max(activity) or 1
        out.append('<g class="in" style="animation-delay:.4s">')
        for col, row, count in cells:
            level = 0 if count == 0 else min(4, 1 + int(3 * count / peak))
            out.append(
                f'<rect x="{gx + col * (cell + gap):.1f}" y="{gy + row * (cell + gap):.1f}" width="{cell}" height="{cell}" rx="2.5" '
                + (f'fill="{pal.track}"/>' if level == 0 else f'fill="{pal.accent}" fill-opacity="{HEAT_OPACITY[level]}"/>')
            )
        out.append("</g>")
        sx = gx + columns * (cell + gap) + 14
        out.append(
            f'<text x="{sx:.1f}" y="{gy + 10}" class="f sb" font-size="11">Total</text>'
            f'<text x="{sx:.1f}" y="{gy + 30}" class="f t" font-size="17" font-weight="600">{esc(fmt_int(sum(activity)))}</text>'
            f'<text x="{sx:.1f}" y="{gy + 52}" class="f sb" font-size="11">Active days</text>'
            f'<text x="{sx:.1f}" y="{gy + 72}" class="f t" font-size="17" font-weight="600">{active}<tspan class="sb" font-size="11" font-weight="400"> / {len(activity)}</tspan></text>'
        )
        lx = x + w - 18 - 26 - 5 * 12 - 26
        out.append(f'<text x="{lx:.1f}" y="{y + 30}" class="f sb" font-size="10">Less</text>')
        for k in range(5):
            out.append(
                f'<rect x="{lx + 26 + k * 12:.1f}" y="{y + 21}" width="10" height="10" rx="2" '
                + (f'fill="{pal.track}"/>' if k == 0 else f'fill="{pal.accent}" fill-opacity="{HEAT_OPACITY[k]}"/>')
            )
        out.append(f'<text x="{x + w - 18:.1f}" y="{y + 30}" text-anchor="end" class="f sb" font-size="10">More</text>')
        out.append(
            f'<text x="{sx:.1f}" y="{gy + 94}" class="f sb" font-size="11">Busiest day</text>'
            f'<text x="{sx:.1f}" y="{gy + 112}" class="f t" font-size="17" font-weight="600">{esc(fmt_int(peak))}</text>'
        )
        return "".join(out)

    def _weekday_card(self, stats: UserStats, pal: Palette, x: float, y: int, w: float, h: int) -> str:
        totals = (list(stats.weekday_totals) + [0] * 7)[:7]
        peak_i = max(range(7), key=lambda d: totals[d])
        peak = totals[peak_i]
        out = [
            self._card(pal, x, y, w, h, 0.4),
            f'<text x="{x + 18:.1f}" y="{y + 30}" class="f t" font-size="14" font-weight="600">Contributions by weekday</text>',
        ]
        if peak:
            out.append(f'<text x="{x + w - 18:.1f}" y="{y + 30}" text-anchor="end" class="f sb" font-size="11">'
                       f'peak <tspan class="a" font-weight="600">{WEEKDAYS[peak_i]}</tspan></text>')
        base, top = y + h - 34, y + 62
        left, right = x + 18, x + w - 18
        for frac in (0.5, 1.0):
            gy = base - (base - top) * frac
            out.append(f'<line x1="{left:.1f}" y1="{gy:.1f}" x2="{right:.1f}" y2="{gy:.1f}" stroke="{pal.border}" stroke-dasharray="3 3"/>')
        out.append(f'<line x1="{left:.1f}" y1="{base}" x2="{right:.1f}" y2="{base}" stroke="{pal.border}"/>')
        slot = (right - left) / 7
        bw = min(30, slot * 0.58)
        for d, value in enumerate(totals):
            cx = left + slot * (d + 0.5)
            bh = (base - top) * value / peak if peak else 0
            is_peak = peak and d == peak_i
            if bh:
                out.append(
                    f'<rect class="up" style="animation-delay:{0.4 + d * 0.05:.2f}s" x="{cx - bw / 2:.1f}" y="{base - bh:.1f}" '
                    f'width="{bw:.1f}" height="{bh:.1f}" rx="3" fill="{pal.accent}" fill-opacity="{1 if is_peak else .38}"/>'
                    f'<text x="{cx:.1f}" y="{base - bh - 5:.1f}" text-anchor="middle" class="f {"t" if is_peak else "sb"}" font-size="10"'
                    f'{" font-weight=\"600\"" if is_peak else ""}>{esc(fmt_compact(value))}</text>'
                )
            out.append(f'<text x="{cx:.1f}" y="{base + 17}" text-anchor="middle" class="f {"a" if is_peak else "sb"}" font-size="11"'
                       f'{" font-weight=\"600\"" if is_peak else ""}>{WEEKDAYS[d]}</text>')
        if not peak:
            out.append(f'<text x="{x + w / 2:.1f}" y="{(top + base) / 2:.1f}" text-anchor="middle" class="f sb" font-size="12">No contributions recorded yet</text>')
        return "".join(out)

    def _render_full(self, stats: UserStats, opts: RenderOptions) -> str:
        pal = self._palette(opts)
        w = self.width
        body = [self._defs(pal), "", self._header(stats, opts, pal, full=True)]
        y = 92
        kpis = self._full_kpis(stats, opts, pal, y)
        if kpis:
            body.append(kpis)
            y += 98 + 16

        side = []
        if opts.show("languages"):
            side.append(("lang", 190))
        rows = self._insight_rows(stats, opts)
        if rows:
            side.append(("ins", 58 + 24 * len(rows)))
        if opts.show("top_repos"):
            side_h = sum(h for _, h in side) + 12 * (len(side) - 1)
            main_h = max(side_h, 72 + 30 * max(2, len(stats.top_repos[:10])) + 36, 240)
            if side:
                body.append(self._repo_grid(stats, pal, 24, y, 492, main_h))
                sy, free = y, main_h - sum(h for _, h in side) - 12 * (len(side) - 1)
                for k, (kind, sh) in enumerate(side):
                    sh += free if k == len(side) - 1 else 0  # last card absorbs the slack
                    if kind == "lang":
                        body.append(self._languages_full(stats, pal, 528, sy, 248, sh))
                    else:
                        body.append(self._insights(rows, pal, 528, sy, 248, sh))
                    sy += sh + 12
            else:
                body.append(self._repo_grid(stats, pal, 24, y, w - 48, main_h))
            y += main_h + 16
        elif side:
            sh = max(h for _, h in side)
            cw = (w - 48 - 12 * (len(side) - 1)) / len(side)
            for k, (kind, _) in enumerate(side):
                sx = 24 + k * (cw + 12)
                if kind == "lang":
                    body.append(self._languages_full(stats, pal, sx, y, cw, sh))
                else:
                    body.append(self._insights(rows, pal, sx, y, cw, sh))
            y += sh + 16

        if opts.show("activity"):
            cw = (w - 48 - 12) / 2
            body.append(self._heatmap_card(stats, pal, 24, y, cw, 188))
            body.append(self._weekday_card(stats, pal, 24 + cw + 12, y, cw, 188))
            y += 188 + 16
        h = max(y + 8, 100)
        body[1] = f'<rect width="{w}" height="{h}" rx="8" fill="{pal.bg}"/>'
        return svg_document(w, h, "".join(body), style=self._style_full(pal), title=f"GitHub stats of @{stats.username}",
                            desc=f"{stats.display_name}: {stats.total_commits} commits, {stats.total_stars} stars, "
                                 f"top {min(10, len(stats.top_repos))} repositories")

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        if opts.layout == "full":
            return self._render_full(stats, opts)
        return self._render_compact(stats, opts)

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        pal = self._palette(opts)
        w, h = self.width, 120
        body = (
            self._defs(pal)
            + f'<rect width="{w}" height="{h}" rx="8" fill="{pal.bg}"/>'
            + self._card(pal, 24, 24, w - 48, 72)
            + f'<rect x="24" y="24" width="4" height="72" rx="2" fill="{pal.error}"/>'
            + f'<circle cx="56" cy="60" r="11" fill="none" stroke="{pal.error}" stroke-width="2"/>'
            + f'<path d="M56,54 V61 M56,65 V66" stroke="{pal.error}" stroke-width="2.2" stroke-linecap="round"/>'
            + f'<text x="80" y="55" class="f t" font-size="15" font-weight="600">{esc(truncate(title, 60))}</text>'
            + f'<text x="80" y="76" class="f sb" font-size="12">{esc(truncate(detail, 90))}</text>'
        )
        return svg_document(w, h, body, style=self._style(pal), title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        pal = self._palette(opts)
        w, h = 520, 64
        text = f"Visitante de: {truncate(label, 34)}"
        body = (
            self._defs(pal)
            + self._card(pal, 6, 6, w - 12, h - 14)
            + f'<path d="M30,22 a8,8 0 0 1 8,8 c0,6 -8,14 -8,14 c0,0 -8,-8 -8,-14 a8,8 0 0 1 8,-8 z" fill="{pal.accent}"/>'
            + f'<circle cx="30" cy="30" r="3" fill="{pal.card}"/>'
            + f'<text x="50" y="36" class="f t" font-size="14" font-weight="600">{esc(text)}</text>'
            + f'<rect x="{w - 70}" y="20" width="48" height="20" rx="10" fill="{pal.accent}" fill-opacity=".14"/>'
            + f'<text x="{w - 46}" y="34" text-anchor="middle" class="f a" font-size="11" font-weight="600">LIVE</text>'
        )
        return svg_document(w, h, body, style=self._style(pal), title=text)
