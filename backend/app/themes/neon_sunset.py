from ..models import UserStats
from .base import (
    SANS, RenderOptions, Theme, esc, fmt_compact, fmt_int, polar, segments, star_points, svg_document,
    truncate, wanted_level, wedge_path,
)

CYAN = "#00F5D4"
PINK = "#FF2A85"
ORANGE = "#FF8C42"
CASH = "#4ADE80"
DISPLAY = "'Arial Black','Segoe UI Black',Impact,'Helvetica Neue',sans-serif"

STYLE = (
    f".s{{font-family:{SANS}}}.d{{font-family:{DISPLAY};font-style:italic}}"
    f".c{{fill:{CYAN}}}.p{{fill:{PINK}}}.w{{fill:#FFFFFF}}.dim{{fill:rgba(255,255,255,.62)}}"
    ".pulse{transform-box:fill-box;transform-origin:center;animation:pulse 1.6s ease-in-out infinite}"
    "@keyframes pulse{0%,100%{transform:scale(1);opacity:1}50%{transform:scale(1.18);opacity:.75}}"
    ".sweep{transform-origin:120px 228px;animation:spin 4s linear infinite}"
    "@keyframes spin{to{transform:rotate(360deg)}}"
    ".blip{animation:blip 2s ease-in-out infinite}@keyframes blip{50%{opacity:.35}}"
)

DEFS = (
    "<defs>"
    '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#1A0B2E"/><stop offset=".45" stop-color="#4A154B"/>'
    f'<stop offset=".82" stop-color="{PINK}"/><stop offset="1" stop-color="{ORANGE}"/></linearGradient>'
    '<linearGradient id="sun" x1="0" y1="0" x2="0" y2="1">'
    f'<stop offset="0" stop-color="#FFE66D"/><stop offset="1" stop-color="{PINK}"/></linearGradient>'
    '<radialGradient id="sw" cx="0" cy="1" r="1">'
    f'<stop offset="0" stop-color="{CYAN}" stop-opacity=".55"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>'
    '<filter id="glow" x="-30%" y="-30%" width="160%" height="160%">'
    '<feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    '<mask id="sunmask"><rect width="800" height="600" fill="#fff"/>'
    + "".join(f'<rect x="0" y="{300 + i * 16}" width="800" height="{3 + i * 1.4:.1f}" fill="#000"/>' for i in range(8))
    + "</mask></defs>"
)

PANEL = 'fill="#0E051E" fill-opacity=".66" stroke="#00F5D4" stroke-opacity=".35" stroke-width="1.2" rx="14"'


def _backdrop(width: int, height: int) -> str:
    grid_top = height - 78
    vx = width / 2
    lines = [
        f'<line x1="0" y1="{grid_top + (i ** 1.7) * 3.2:.1f}" x2="{width}" y2="{grid_top + (i ** 1.7) * 3.2:.1f}"/>'
        for i in range(1, 9)
    ]
    lines += [
        f'<line x1="{vx}" y1="{grid_top - 30}" x2="{vx + k * 120}" y2="{height}"/>' for k in range(-7, 8)
    ]
    return (
        f'<rect width="{width}" height="{height}" rx="18" fill="url(#sky)"/>'
        f'<circle cx="{width - 160}" cy="{height - 110}" r="120" fill="url(#sun)" opacity=".38" mask="url(#sunmask)"/>'
        f'<clipPath id="floor"><rect x="0" y="{grid_top}" width="{width}" height="{height - grid_top}" rx="18"/></clipPath>'
        f'<g clip-path="url(#floor)" stroke="{PINK}" stroke-opacity=".45" stroke-width="1">{"".join(lines)}</g>'
    )


class NeonSunsetTheme(Theme):
    id = "neon_sunset"
    name = "Neon Sunset HUD"
    group = "games"
    description = "HUD de jogo de mundo aberto ao pôr do sol: nível de procurado, saldo, radar e arsenal de linguagens."

    width = 800
    height = 440

    # -------------------------------------------------------------------- pieces

    def _wanted(self, stats: UserStats) -> str:
        level = wanted_level(stats)
        out = ['<text x="760" y="34" text-anchor="end" class="s dim" font-size="11" font-weight="700" letter-spacing="3">WANTED LEVEL</text>']
        for i in range(5):
            cx = 760 - 13 - (4 - i) * 30
            points = star_points(cx, 60, 13, 5.6)
            if i < level:
                out.append(
                    f'<polygon class="pulse" style="animation-delay:{i * 0.15:.2f}s" points="{points}" '
                    'fill="#FFFFFF" stroke="#FFD166" stroke-width="1.5" filter="url(#glow)"/>'
                )
            else:
                out.append(f'<polygon points="{points}" fill="none" stroke="#FFFFFF" stroke-opacity=".35" stroke-width="1.5"/>')
        return "".join(out)

    def _radar(self, stats: UserStats) -> str:
        cx, cy, r = 120, 228, 82
        out = [
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#06121A" fill-opacity=".88" stroke="{CYAN}" stroke-width="2"/>',
            f'<circle cx="{cx}" cy="{cy}" r="{r * .66:.1f}" fill="none" stroke="{CYAN}" stroke-opacity=".25"/>',
            f'<circle cx="{cx}" cy="{cy}" r="{r * .33:.1f}" fill="none" stroke="{CYAN}" stroke-opacity=".25"/>',
            f'<line x1="{cx - r}" y1="{cy}" x2="{cx + r}" y2="{cy}" stroke="{CYAN}" stroke-opacity=".2"/>',
            f'<line x1="{cx}" y1="{cy - r}" x2="{cx}" y2="{cy + r}" stroke="{CYAN}" stroke-opacity=".2"/>',
            f'<path class="sweep" d="{wedge_path(cx, cy, r - 2, 0, 50)}" fill="url(#sw)"/>',
        ]
        activity = stats.recent_activity
        peak = max(activity) if activity else 0
        if peak:
            for i, count in enumerate(activity):
                if not count:
                    continue
                level = count / peak
                x, y = polar(cx, cy, 12 + (r - 18) * level, i / len(activity) * 360)
                out.append(
                    f'<circle class="blip" style="animation-delay:{(i % 7) * 0.25:.2f}s" cx="{x:.1f}" cy="{y:.1f}" '
                    f'r="{2 + 2.5 * level:.1f}" fill="{PINK}"/>'
                )
        else:
            out.append(f'<text x="{cx}" y="{cy + 30}" text-anchor="middle" class="s dim" font-size="10">NO SIGNAL</text>')
        out.append(f'<polygon points="{cx},{cy - 8} {cx + 6},{cy + 6} {cx},{cy + 3} {cx - 6},{cy + 6}" fill="#FFFFFF"/>')
        out.append(
            f'<text x="{cx}" y="{cy + r + 20}" text-anchor="middle" class="s c" font-size="10" font-weight="700" '
            f'letter-spacing="2">GPS // {len(activity) or 0} DAYS</text>'
        )
        return "".join(out)

    def _bank(self, stats: UserStats, opts: RenderOptions) -> str:
        x, y, w = 228, 112, 290
        balance = (stats.total_commits * 250 + stats.total_prs * 500 + stats.total_stars * 1000
                   + stats.followers * 300 + stats.total_code_bytes // 100)
        cash = f"${fmt_int(balance)}"
        size = 30 if len(cash) <= 12 else 24 if len(cash) <= 15 else 19
        out = [
            f'<rect x="{x}" y="{y}" width="{w}" height="226" {PANEL}/>',
            f'<text x="{x + 18}" y="{y + 26}" class="s c" font-size="10" font-weight="700" letter-spacing="2">BANK BALANCE</text>',
            f'<text x="{x + 18}" y="{y + 62}" class="d" font-size="{size}" fill="{CASH}" filter="url(#glow)">{esc(cash)}</text>',
        ]
        items = [
            ("commits", "COMMITS", fmt_int(stats.total_commits)),
            ("prs", "PULL REQS", fmt_int(stats.total_prs)),
            ("issues", "ISSUES", fmt_int(stats.total_issues)),
            ("stars", "STARS", fmt_int(stats.total_stars)),
            ("followers", "FOLLOWERS", fmt_int(stats.followers)),
            ("streak", "STREAK", f"{stats.streak_days} DAYS"),
            ("repos", "REPOS", fmt_int(stats.public_repos)),
            ("forks", "FORKS", fmt_int(stats.total_forks)),
            ("age", "YEARS IN TOWN", str(stats.account_age_years)),
        ]
        items = [i for i in items if opts.show(i[0])][:6]
        for idx, (_, label, value) in enumerate(items):
            col, row = idx % 2, idx // 2
            ix, iy = x + 18 + col * 140, y + 100 + row * 44
            out.append(
                f'<text x="{ix}" y="{iy}" class="s dim" font-size="10" font-weight="700" letter-spacing="1.5">{label}</text>'
                f'<text x="{ix}" y="{iy + 22}" class="d w" font-size="18">{esc(value)}</text>'
            )
        return "".join(out)

    def _arsenal(self, stats: UserStats) -> str:
        x, y, w = 532, 112, 238
        out = [
            f'<rect x="{x}" y="{y}" width="{w}" height="226" {PANEL}/>',
            f'<text x="{x + 16}" y="{y + 26}" class="s c" font-size="10" font-weight="700" letter-spacing="2">WEAPON WHEEL // STACK</text>',
        ]
        if not stats.languages:
            out.append(f'<text x="{x + 16}" y="{y + 60}" class="s dim" font-size="12">Arsenal vazio</text>')
        bullets, bw, gap = 12, 6, 3.4
        for i, lang in enumerate(stats.languages[:5]):
            ry = y + 50 + i * 36
            filled = segments(lang.percentage, bullets)
            out.append(
                f'<rect x="{x + 16}" y="{ry - 4}" width="24" height="24" rx="5" fill="#000" fill-opacity=".35" '
                f'stroke="{esc(lang.color)}" stroke-width="2"/>'
                f'<text x="{x + 28}" y="{ry + 13}" text-anchor="middle" class="d w" font-size="12">{i + 1}</text>'
                f'<text x="{x + 50}" y="{ry + 6}" class="s w" font-size="12" font-weight="700">{esc(truncate(lang.name, 16))}</text>'
                f'<text x="{x + w - 14}" y="{ry + 6}" text-anchor="end" class="s c" font-size="11" font-weight="700">{lang.percentage:.1f}%</text>'
            )
            for b in range(bullets):
                fill = esc(lang.color) if b < filled else "#FFFFFF"
                opacity = "1" if b < filled else ".15"
                out.append(
                    f'<rect x="{x + 50 + b * (bw + gap):.1f}" y="{ry + 11}" width="{bw}" height="9" rx="2" '
                    f'fill="{fill}" fill-opacity="{opacity}"/>'
                )
        return "".join(out)

    def _missions(self, stats: UserStats) -> str:
        out = []
        for i, repo in enumerate(stats.top_repos[:3]):
            x, y, w = 30 + i * 250, 356, 240
            lang = f" · {truncate(repo.primary_language, 12)}" if repo.primary_language else ""
            out.append(
                f'<rect x="{x}" y="{y}" width="{w}" height="62" {PANEL}/>'
                f'<rect x="{x}" y="{y + 12}" width="4" height="38" rx="2" fill="{PINK}"/>'
                f'<text x="{x + 16}" y="{y + 20}" class="s c" font-size="9" font-weight="700" letter-spacing="2">MISSION 0{i + 1}</text>'
                f'<text x="{x + 16}" y="{y + 39}" class="d w" font-size="14">{esc(truncate(repo.name, 22))}</text>'
                f'<text x="{x + 16}" y="{y + 54}" class="s dim" font-size="10">'
                f'★ {esc(fmt_compact(repo.stars))}   ⑂ {esc(fmt_compact(repo.forks))}{esc(lang)}</text>'
            )
        return "".join(out)

    # -------------------------------------------------------------------- render

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        w, h = self.width, self.height
        parts = [DEFS, _backdrop(w, h)]

        name_x = 40
        if opts.show("avatar") and stats.avatar_b64:
            parts.append(
                '<clipPath id="av"><circle cx="68" cy="58" r="30"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="38" y="28" width="60" height="60" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>'
                f'<circle cx="68" cy="58" r="31" fill="none" stroke="{CYAN}" stroke-width="3" filter="url(#glow)"/>'
            )
            name_x = 114
        tag = (opts.custom_title or "NEON CITY PROFILE").upper()
        handle = " · ".join(p for p in (f"@{stats.username}", stats.location) if p)
        parts.append(
            f'<text x="{name_x}" y="36" class="s p" font-size="10" font-weight="700" letter-spacing="3">{esc(truncate(tag, 30))}</text>'
            f'<text x="{name_x}" y="66" class="d w" font-size="26" filter="url(#glow)">{esc(truncate(stats.display_name, 24))}</text>'
            f'<text x="{name_x}" y="86" class="s c" font-size="12" font-weight="600">{esc(truncate(handle, 50))}</text>'
        )
        parts.append(self._wanted(stats))
        parts.append(self._radar(stats))
        parts.append(self._bank(stats, opts))
        if opts.show("languages"):
            parts.append(self._arsenal(stats))
        if opts.show("top_repos"):
            parts.append(self._missions(stats))
        return svg_document(w, h, "".join(parts), style=STYLE, title=f"GitHub stats of @{stats.username}",
                            desc=f"{stats.display_name}: {stats.total_commits} commits, {stats.total_stars} stars")

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        w, h = self.width, 220
        body = (
            DEFS + _backdrop(w, h)
            + f'<text x="{w / 2}" y="98" text-anchor="middle" class="d w" font-size="40" filter="url(#glow)">{esc(truncate(title, 26))}</text>'
            + f'<text x="{w / 2}" y="134" text-anchor="middle" class="s c" font-size="14" font-weight="600">{esc(truncate(detail, 80))}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        w, h = 560, 64
        text = f"RADAR ATIVO // VISITANTE DE: {truncate(label, 30)}"
        body = (
            DEFS
            + f'<rect width="{w}" height="{h}" rx="14" fill="url(#sky)"/>'
            + f'<circle cx="34" cy="32" r="16" fill="#06121A" stroke="{CYAN}" stroke-width="2"/>'
            + f'<circle class="blip" cx="34" cy="32" r="5" fill="{PINK}"/>'
            + f'<text x="62" y="38" class="d w" font-size="15" filter="url(#glow)">{esc(text)}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=text)
