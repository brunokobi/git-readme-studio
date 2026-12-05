from dataclasses import dataclass
from datetime import datetime, timezone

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
    # followers / generic
    return (f'<circle cx="{cx}" cy="{cy - 3}" r="3.4" {stroke}/>'
            f'<path d="M{cx - 6},{cy + 7} a6,5 0 0 1 12,0" {stroke}/>')


class FluentTheme(Theme):
    id = "fluent"
    name = "Fluent Enterprise"
    group = "corporate"
    description = "Painel executivo no estilo Fluent: cards de KPI, barra de linguagens e entregas principais."
    modes = ("light", "dark")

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

    def _header(self, stats: UserStats, opts: RenderOptions, pal: Palette) -> str:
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
        out.append(
            f'<text x="{name_x}" y="44" class="f t" font-size="20" font-weight="600">{esc(truncate(stats.display_name, 34))}</text>'
            f'<text x="{name_x}" y="66" class="f sb" font-size="12">{esc(truncate(meta, 60))}</text>'
            f'<text x="{self.width - 24}" y="44" text-anchor="end" class="f t" font-size="13" font-weight="600">'
            f'{esc(truncate(opts.custom_title or "GitHub overview", 28))}</text>'
            f'<text x="{self.width - 24}" y="64" text-anchor="end" class="f sb" font-size="11">Updated {today}</text>'
        )
        return "".join(out)

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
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
