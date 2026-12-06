from datetime import date, timedelta

from ..models import UserStats
from .base import (
    SANS, RenderOptions, Theme, esc, fmt_compact, fmt_int, log_score, polar, segments, star_points,
    svg_document, truncate, wanted_level, wedge_path,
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

WEEKDAYS = ("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN")

FULL_HEIGHT = 880
FULL_STYLE = (
    ".rowin{animation:rowin .45s ease-out both}"
    "@keyframes rowin{from{opacity:0;transform:translateX(-14px)}to{opacity:1;transform:none}}"
    ".grow{transform-box:fill-box;transform-origin:bottom;animation:grow .6s ease-out both}"
    "@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
)
FULL_DEFS = (
    "<defs>"
    '<linearGradient id="heat" x1="0" y1="0" x2="1" y2="0">'
    f'<stop offset="0" stop-color="{PINK}"/><stop offset="1" stop-color="{ORANGE}"/></linearGradient>'
    f'<mask id="sunmaskf"><rect width="800" height="{FULL_HEIGHT}" fill="#fff"/>'
    + "".join(
        f'<rect x="0" y="{FULL_HEIGHT - 140 + i * 16}" width="800" height="{3 + i * 1.4:.1f}" fill="#000"/>' for i in range(8)
    )
    + "</mask></defs>"
)

PANEL = 'fill="#0E051E" fill-opacity=".66" stroke="#00F5D4" stroke-opacity=".35" stroke-width="1.2" rx="14"'


def _backdrop(width: int, height: int, mask: str = "sunmask") -> str:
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
        f'<circle cx="{width - 160}" cy="{height - 110}" r="120" fill="url(#sun)" opacity=".38" mask="url(#{mask})"/>'
        f'<clipPath id="floor"><rect x="0" y="{grid_top}" width="{width}" height="{height - grid_top}" rx="18"/></clipPath>'
        f'<g clip-path="url(#floor)" stroke="{PINK}" stroke-opacity=".45" stroke-width="1">{"".join(lines)}</g>'
    )


class NeonSunsetTheme(Theme):
    id = "neon_sunset"
    name = "Neon Sunset HUD"
    group = "games"
    description = "HUD de jogo de mundo aberto ao pôr do sol: nível de procurado, saldo, radar e arsenal de linguagens."

    layouts = ("compact", "full")

    width = 800
    height = 440
    full_height = FULL_HEIGHT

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
        if opts.layout == "full":
            return self._render_full(stats, opts)
        return self._render_compact(stats, opts)

    def _render_compact(self, stats: UserStats, opts: RenderOptions) -> str:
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

    # -------------------------------------------------------------------- full

    def _bank_full(self, stats: UserStats, opts: RenderOptions, y: float, h: float) -> str:
        x, w = 228, 290
        balance = (stats.total_commits * 250 + stats.total_prs * 500 + stats.total_stars * 1000
                   + stats.followers * 300 + stats.total_code_bytes // 100)
        cash = f"${fmt_int(balance)}"
        size = 30 if len(cash) <= 12 else 24 if len(cash) <= 15 else 19
        out = [
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {PANEL}/>',
            f'<text x="{x + 18}" y="{y + 26}" class="s c" font-size="10" font-weight="700" letter-spacing="2">BANK BALANCE</text>',
            f'<text x="{x + 18}" y="{y + 62}" class="d" font-size="{size}" fill="{CASH}" filter="url(#glow)">{esc(cash)}</text>',
        ]
        items = [
            ("commits", "COMMITS", fmt_compact(stats.total_commits)),
            ("prs", "PULL REQS", fmt_compact(stats.total_prs)),
            ("issues", "ISSUES", fmt_compact(stats.total_issues)),
            ("stars", "STARS", fmt_compact(stats.total_stars)),
            ("forks", "FORKS", fmt_compact(stats.total_forks)),
            ("repos", "REPOS", fmt_compact(stats.public_repos)),
            ("followers", "CREW", fmt_compact(stats.followers)),
            ("streak", "STREAK", f"{stats.streak_days}D"),
            ("age", "IN TOWN", f"{stats.account_age_years}Y"),
        ]
        items = [i for i in items if opts.show(i[0])]
        if not items:
            out.append(f'<text x="{x + 18}" y="{y + 110}" class="s dim" font-size="12">Ficha limpa · stats ocultos</text>')
        for idx, (_, label, value) in enumerate(items):
            col, row = idx % 3, idx // 3
            ix, iy = x + 18 + col * 92, y + 100 + row * 44
            out.append(
                f'<text x="{ix}" y="{iy}" class="s dim" font-size="10" font-weight="700" letter-spacing="1.5">{label}</text>'
                f'<text x="{ix}" y="{iy + 22}" class="d w" font-size="18">{esc(value)}</text>'
            )
        return "".join(out)

    def _arsenal_full(self, stats: UserStats, y: float, h: float) -> str:
        x, w = 532, 238
        out = [
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {PANEL}/>',
            f'<text x="{x + 16}" y="{y + 26}" class="s c" font-size="10" font-weight="700" letter-spacing="2">WEAPON WHEEL // STACK</text>',
        ]
        if not stats.languages:
            out.append(f'<text x="{x + 16}" y="{y + 60}" class="s dim" font-size="12">Arsenal vazio</text>'
                       f'<text x="{x + 16}" y="{y + 80}" class="s dim" font-size="11">Nenhuma linguagem detectada</text>')
        bullets, bw, gap = 14, 7, 4.1
        for i, lang in enumerate(stats.languages[:5]):
            ry = y + 50 + i * 37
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

    def _board(self, stats: UserStats, y: float, h: float) -> str:
        x, w = 30, 740
        repos = stats.top_repos[:10]
        out = [
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {PANEL}/>',
            f'<rect x="{x}" y="{y + 14}" width="4" height="22" rx="2" fill="{PINK}"/>',
            f'<text x="{x + 18}" y="{y + 30}" class="d w" font-size="17" filter="url(#glow)">MOST WANTED</text>',
            f'<text x="{x + 150}" y="{y + 30}" class="s c" font-size="10" font-weight="700" letter-spacing="2">'
            f'// TOP {len(repos) or 10} MISSIONS</text>',
            f'<text x="{x + w - 18}" y="{y + 30}" text-anchor="end" class="s dim" font-size="10" font-weight="700" '
            f'letter-spacing="2">BOUNTY = ★ STARS + ⑂ FORKS</text>',
        ]
        if not repos:
            out.append(
                f'<text x="{x + w / 2}" y="{y + h / 2}" text-anchor="middle" class="d w" font-size="20">NO ACTIVE MISSIONS</text>'
                f'<text x="{x + w / 2}" y="{y + h / 2 + 26}" text-anchor="middle" class="s c" font-size="12" font-weight="600">'
                "A cidade está tranquila. Publique um repositório para entrar no quadro.</text>"
            )
            return "".join(out)
        hy = y + 56
        cols = ((x + 18, "start", "RANK"), (x + 70, "start", "TARGET"), (x + 330, "start", "TURF"),
                (x + 446, "start", "HEAT"), (x + 650, "end", "★"), (x + w - 18, "end", "⑂"))
        out.extend(
            f'<text x="{cx}" y="{hy}" text-anchor="{anchor}" class="s dim" font-size="9" font-weight="700" letter-spacing="2">{label}</text>'
            for cx, anchor, label in cols
        )
        out.append(f'<line x1="{x + 16}" y1="{hy + 7}" x2="{x + w - 16}" y2="{hy + 7}" stroke="{CYAN}" stroke-opacity=".25"/>')
        top = repos[0].stars + repos[0].forks
        bar_x, bar_w = x + 446, 140
        for i, repo in enumerate(repos):
            ry = hy + 28 + i * 21
            podium = i < 3
            heat = log_score(repo.stars + repo.forks, max(top, 1))
            badge = (
                f'<polygon points="{x + 22},{ry - 13} {x + 54},{ry - 13} {x + 50},{ry + 4} {x + 18},{ry + 4}" '
                + (f'fill="{PINK}"/>' if podium else f'fill="none" stroke="{CYAN}" stroke-opacity=".6"/>')
            )
            lang = (
                f'<circle cx="{x + 334}" cy="{ry - 4}" r="4" fill="{esc(repo.language_color)}"/>'
                f'<text x="{x + 344}" y="{ry}" class="s dim" font-size="11">{esc(truncate(repo.primary_language, 12))}</text>'
                if repo.primary_language else
                f'<text x="{x + 330}" y="{ry}" class="s dim" font-size="11">—</text>'
            )
            out.append(
                f'<g class="rowin" style="animation-delay:{0.2 + i * 0.07:.2f}s">'
                + (f'<rect x="{x + 10}" y="{ry - 16}" width="{w - 20}" height="20" rx="4" fill="{PINK}" fill-opacity=".14"/>' if i == 0 else "")
                + badge
                + f'<text x="{x + 36}" y="{ry}" text-anchor="middle" class="d w" font-size="11">{i + 1:02d}</text>'
                f'<text x="{x + 70}" y="{ry}" class="d {"w" if podium else "c"}" font-size="{14 if podium else 13}">'
                f'{esc(truncate(repo.name, 24))}</text>'
                + lang
                + f'<rect x="{bar_x}" y="{ry - 9}" width="{bar_w}" height="7" rx="3.5" fill="#FFFFFF" fill-opacity=".1"/>'
                f'<rect x="{bar_x}" y="{ry - 9}" width="{max(7, bar_w * heat):.1f}" height="7" rx="3.5" fill="url(#heat)"/>'
                f'<text x="{x + 650}" y="{ry}" text-anchor="end" class="d w" font-size="13">{esc(fmt_compact(repo.stars))}</text>'
                f'<text x="{x + w - 18}" y="{ry}" text-anchor="end" class="s c" font-size="12" font-weight="700">{esc(fmt_compact(repo.forks))}</text>'
                "</g>"
            )
        for i in range(len(repos), 10):
            ry = hy + 28 + i * 21
            out.append(
                f'<g opacity=".35"><polygon points="{x + 22},{ry - 13} {x + 54},{ry - 13} {x + 50},{ry + 4} {x + 18},{ry + 4}" '
                f'fill="none" stroke="#FFFFFF" stroke-dasharray="3 3"/>'
                f'<text x="{x + 36}" y="{ry}" text-anchor="middle" class="d w" font-size="11">{i + 1:02d}</text>'
                f'<text x="{x + 70}" y="{ry}" class="s w" font-size="11" font-weight="700" letter-spacing="2">??? · LOCKED MISSION</text>'
                f'<rect x="{bar_x}" y="{ry - 9}" width="{bar_w}" height="7" rx="3.5" fill="#FFFFFF" fill-opacity=".25"/></g>'
            )
        return "".join(out)

    def _heat_panel(self, stats: UserStats, y: float, h: float) -> str:
        x, w = 30, 262
        out = [
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {PANEL}/>',
            f'<text x="{x + 16}" y="{y + 24}" class="s c" font-size="10" font-weight="700" letter-spacing="2">HEAT MAP // 12 WEEKS</text>',
        ]
        gx, gy, cell, gap = x + 36, y + 36, 12, 3
        for d, label in ((0, "M"), (2, "W"), (4, "F"), (6, "S")):
            out.append(f'<text x="{x + 16}" y="{gy + d * (cell + gap) + 10}" class="s dim" font-size="9" font-weight="700">{label}</text>')
        activity = stats.recent_activity
        heat = (("#FFFFFF", ".08"), ("#7B2A8C", "1"), ("#C2257A", "1"), (PINK, "1"), (CYAN, "1"))
        if not any(activity):
            out.extend(
                f'<rect x="{gx + c * (cell + gap)}" y="{gy + r * (cell + gap)}" width="{cell}" height="{cell}" rx="2" '
                f'fill="#FFFFFF" fill-opacity=".08"/>'
                for c in range(13) for r in range(7)
            )
            out.append(
                f'<rect x="{gx + 48}" y="{gy + 41}" width="100" height="22" rx="11" fill="#0E051E" stroke="{PINK}"/>'
                f'<text x="{gx + 98}" y="{gy + 56}" text-anchor="middle" class="s p" font-size="10" font-weight="700" letter-spacing="2">NO SIGNAL</text>'
            )
            return "".join(out)
        try:
            end = date.fromisoformat(stats.recent_activity_end) if stats.recent_activity_end else date.today()
        except ValueError:
            end = date.today()
        start = end - timedelta(days=len(activity) - 1)
        first_monday = start - timedelta(days=start.weekday())
        peak = max(activity)
        for i, count in enumerate(activity):
            day = start + timedelta(days=i)
            col = (day - first_monday).days // 7
            if col > 12:
                continue
            fill, opacity = heat[0 if count == 0 else min(4, 1 + int(3 * count / peak))]
            out.append(
                f'<rect x="{gx + col * (cell + gap)}" y="{gy + day.weekday() * (cell + gap)}" width="{cell}" '
                f'height="{cell}" rx="2" fill="{fill}" fill-opacity="{opacity}"/>'
            )
        return "".join(out)

    def _patrol_panel(self, stats: UserStats, y: float, h: float) -> str:
        x, w = 306, 222
        totals = stats.weekday_totals if len(stats.weekday_totals) == 7 else [0] * 7
        top = max(totals)
        out = [
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {PANEL}/>',
            f'<text x="{x + 16}" y="{y + 24}" class="s c" font-size="10" font-weight="700" letter-spacing="2">PATROL // WEEKDAYS</text>',
        ]
        base, max_h = y + h - 30, h - 74
        step = (w - 32) / 7
        for d in range(7):
            bx = x + 16 + d * step + 5
            bw = step - 10
            ratio = totals[d] / top if top else 0
            bh = max(3, max_h * ratio)
            is_peak = bool(top) and totals[d] == top
            out.append(
                f'<rect x="{bx:.1f}" y="{base - max_h}" width="{bw:.1f}" height="{max_h}" rx="3" fill="#FFFFFF" fill-opacity=".06"/>'
                f'<rect class="grow" style="animation-delay:{0.4 + d * 0.06:.2f}s" x="{bx:.1f}" y="{base - bh:.1f}" '
                f'width="{bw:.1f}" height="{bh:.1f}" rx="3" fill="{"url(#heat)" if is_peak else CYAN}" '
                f'fill-opacity="{1 if is_peak else .55}"{" filter=\"url(#glow)\"" if is_peak else ""}/>'
                f'<text x="{bx + bw / 2:.1f}" y="{base + 16}" text-anchor="middle" class="s {"p" if is_peak else "dim"}" '
                f'font-size="10" font-weight="700">{WEEKDAYS[d][0]}</text>'
            )
        return "".join(out)

    def _rap_sheet(self, stats: UserStats, opts: RenderOptions, y: float, h: float) -> str:
        x, w = 542, 228
        totals = stats.weekday_totals if len(stats.weekday_totals) == 7 else [0] * 7
        peak_day = WEEKDAYS[max(range(7), key=lambda d: totals[d])] if any(totals) else "—"
        active = sum(1 for d in stats.recent_activity if d > 0)
        items = [
            ("streak", "BEST STREAK", f"{stats.longest_streak_days} DAYS"),
            ("activity", "CRIMES / 1Y", fmt_int(stats.contributions_last_year)),
            ("activity", "FAVORITE DAY", peak_day),
            ("activity", "ACTIVE DAYS", f"{active}/{len(stats.recent_activity)}" if stats.recent_activity else "0"),
        ]
        items = [i for i in items if opts.show(i[0])]
        if not items:
            return ""
        out = [
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {PANEL}/>',
            f'<text x="{x + 16}" y="{y + 24}" class="s c" font-size="10" font-weight="700" letter-spacing="2">RAP SHEET</text>',
        ]
        for i, (_, label, value) in enumerate(items):
            iy = y + 52 + i * 26
            out.append(
                f'<text x="{x + 16}" y="{iy}" class="s dim" font-size="10" font-weight="700" letter-spacing="1.5">{label}</text>'
                f'<text x="{x + w - 16}" y="{iy}" text-anchor="end" class="d w" font-size="15">{esc(value)}</text>'
            )
        return "".join(out)

    def _render_full(self, stats: UserStats, opts: RenderOptions) -> str:
        w, h = self.width, self.full_height
        parts = [DEFS, FULL_DEFS, _backdrop(w, h, "sunmaskf")]
        name_x = 40
        if opts.show("avatar") and stats.avatar_b64:
            parts.append(
                '<clipPath id="av"><circle cx="68" cy="58" r="30"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="38" y="28" width="60" height="60" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>'
                f'<circle cx="68" cy="58" r="31" fill="none" stroke="{CYAN}" stroke-width="3" filter="url(#glow)"/>'
            )
            name_x = 114
        tag = (opts.custom_title or "NEON CITY PROFILE").upper()
        handle = " · ".join(p for p in (f"@{stats.username}", stats.location, stats.company) if p)
        parts.append(
            f'<text x="{name_x}" y="36" class="s p" font-size="10" font-weight="700" letter-spacing="3">{esc(truncate(tag, 30))}</text>'
            f'<text x="{name_x}" y="66" class="d w" font-size="26" filter="url(#glow)">{esc(truncate(stats.display_name, 24))}</text>'
            f'<text x="{name_x}" y="86" class="s c" font-size="12" font-weight="600">{esc(truncate(handle, 56))}</text>'
        )
        parts.append(self._wanted(stats))
        parts.append(self._radar(stats))
        parts.append(self._bank_full(stats, opts, 112, 236))
        if opts.show("languages"):
            parts.append(self._arsenal_full(stats, 112, 236))
        if opts.show("top_repos"):
            parts.append(self._board(stats, 364, 282))
        if opts.show("activity"):
            parts.append(self._heat_panel(stats, 662, 152))
            parts.append(self._patrol_panel(stats, 662, 152))
        parts.append(self._rap_sheet(stats, opts, 662, 152))
        return svg_document(w, h, "".join(parts), style=STYLE + FULL_STYLE, title=f"GitHub stats of @{stats.username}",
                            desc=f"{stats.display_name}: {stats.total_commits} commits, {stats.total_stars} stars, "
                                 f"top {min(10, len(stats.top_repos))} repositories")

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
