from dataclasses import dataclass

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


class MaterialTheme(Theme):
    id = "material"
    name = "Material Console"
    group = "corporate"
    description = "Console no estilo Material: métricas com anéis de progresso, rosca de linguagens e repositórios como serviços."
    modes = ("light", "dark")

    width = 800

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

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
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

