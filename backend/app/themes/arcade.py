from ..models import UserStats
from .base import MONO, RenderOptions, Theme, esc, fmt_compact, svg_document, truncate

BG = "#0B0E2D"
YELLOW = "#FFD700"
RED = "#FF3366"
CYAN = "#00E5FF"
WHITE = "#F8FAFC"
DIM = "#6B7AB8"

STYLE = (
    f".m{{font-family:{MONO};font-weight:700}}"
    f".y{{fill:{YELLOW}}}.r{{fill:{RED}}}.c{{fill:{CYAN}}}.w{{fill:{WHITE}}}.dim{{fill:{DIM}}}"
    ".blink{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
    ".combo{transform-box:fill-box;transform-origin:center;animation:combo .9s ease-in-out infinite}"
    "@keyframes combo{50%{transform:scale(1.12)}}"
    ".coin{transform-box:fill-box;transform-origin:center;animation:spin 1.6s steps(4) infinite}"
    "@keyframes spin{25%{transform:scaleX(.6)}50%{transform:scaleX(.15)}75%{transform:scaleX(.6)}}"
    ".run{animation:run .6s ease-out both}@keyframes run{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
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


class ArcadeTheme(Theme):
    id = "arcade"
    name = "Arcade High Score"
    group = "games"
    description = "Tela de fliperama: high score, combo pelo streak, ranking dos repositórios e fases das linguagens."

    width = 800
    height = 440

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        w, h = self.width, self.height
        score = stats.total_commits * 10 + stats.total_prs * 50 + stats.total_stars * 100 + stats.followers * 20
        parts = [DEFS, _screen(w, h)]

        parts.append(f'<text x="34" y="44" class="m r blink" font-size="13" letter-spacing="2">INSERT COIN</text>')
        parts.append(_coin(36, 54, 3.5))
        parts.append(_shadow_text(w / 2, 58, (opts.custom_title or "HIGH SCORES").upper()[:16], 34, YELLOW, "middle"))
        if opts.show("streak"):
            combo_cls = "combo" if stats.streak_days else ""
            parts.append(
                f'<text x="{w - 34}" y="44" text-anchor="end" class="m {"y" if stats.streak_days else "dim"} {combo_cls}" '
                f'font-size="18">COMBO x{stats.streak_days}</text>'
            )
        parts.append(
            f'<text x="{w - 34}" y="66" text-anchor="end" class="m dim" font-size="11">CREDITS {stats.public_repos:02d}</text>'
            f'<text x="34" y="104" class="m c" font-size="15">1UP  @{esc(truncate(stats.username, 20).upper())}</text>'
            f'<text x="{w - 34}" y="104" text-anchor="end" class="m w" font-size="15">SCORE <tspan class="y">{score:09d}</tspan></text>'
            f'<line x1="34" y1="118" x2="{w - 34}" y2="118" stroke="{CYAN}" stroke-opacity=".35" stroke-dasharray="4 4"/>'
        )

        # Ranking ------------------------------------------------------------
        if opts.show("top_repos"):
            x = 34
            parts.append(
                f'<text x="{x}" y="146" class="m dim" font-size="12">RANK</text>'
                f'<text x="{x + 70}" y="146" class="m dim" font-size="12">NAME</text>'
                f'<text x="{x + 400}" y="146" text-anchor="end" class="m dim" font-size="12">SCORE</text>'
            )
            colors = (YELLOW, WHITE, "#FF9F43")
            if not stats.top_repos:
                parts.append(f'<text x="{x}" y="180" class="m dim" font-size="14">NO ENTRIES</text>')
            for i, repo in enumerate(stats.top_repos[:3]):
                ry = 180 + i * 40
                pts = repo.stars * 100 + repo.forks * 50
                parts.append(
                    f'<text x="{x}" y="{ry}" class="m" font-size="18" fill="{colors[i]}">{("1ST", "2ND", "3RD")[i]}</text>'
                    f'<text x="{x + 70}" y="{ry}" class="m" font-size="16" fill="{colors[i]}">{esc(truncate(repo.name, 22).upper())}</text>'
                    f'<text x="{x + 400}" y="{ry}" text-anchor="end" class="m" font-size="16" fill="{colors[i]}">{pts:07d}</text>'
                    f'<text x="{x + 70}" y="{ry + 16}" class="m dim" font-size="10">★{esc(fmt_compact(repo.stars))}  ⑂{esc(fmt_compact(repo.forks))}'
                    f'{"  " + esc(truncate(repo.primary_language, 14).upper()) if repo.primary_language else ""}</text>'
                )

        # Stages (languages) ---------------------------------------------------
        if opts.show("languages"):
            x0, x1 = 470, w - 34
            parts.append(f'<text x="{x0}" y="146" class="m dim" font-size="12">STAGE SELECT</text>')
            if not stats.languages:
                parts.append(f'<text x="{x0}" y="180" class="m dim" font-size="14">NO STAGES</text>')
            for i, lang in enumerate(stats.languages[:5]):
                ry = 172 + i * 34
                bar_w = (x1 - x0) * lang.percentage / 100
                parts.append(
                    f'<text x="{x0}" y="{ry}" class="m c" font-size="12">{i + 1}-{i + 1} {esc(truncate(lang.name, 16).upper())}</text>'
                    f'<text x="{x1}" y="{ry}" text-anchor="end" class="m y" font-size="12">{lang.percentage:.0f}%</text>'
                    f'<rect x="{x0}" y="{ry + 6}" width="{x1 - x0}" height="10" fill="#1B2155"/>'
                    f'<g class="run" style="transform-origin:{x0}px 0;animation-delay:{i * 0.12:.2f}s">'
                    f'<rect x="{x0}" y="{ry + 6}" width="{max(4, bar_w):.1f}" height="10" fill="{esc(lang.color)}"/>'
                    f'<rect x="{x0 + max(4, bar_w) - 4:.1f}" y="{ry + 4}" width="6" height="14" fill="{RED}"/></g>'
                )

        # Bottom stats strip ---------------------------------------------------
        strip = [("commits", "COMMITS", stats.total_commits), ("prs", "PR", stats.total_prs),
                 ("issues", "ISSUES", stats.total_issues), ("stars", "STARS", stats.total_stars),
                 ("followers", "FANS", stats.followers)]
        strip = [s for s in strip if opts.show(s[0])]
        if strip:
            seg = (w - 68) / len(strip)
            parts.append(f'<line x1="34" y1="370" x2="{w - 34}" y2="370" stroke="{CYAN}" stroke-opacity=".35" stroke-dasharray="4 4"/>')
            for i, (_, label, value) in enumerate(strip):
                cx = 34 + seg * i + seg / 2
                parts.append(
                    f'<text x="{cx:.1f}" y="394" text-anchor="middle" class="m r" font-size="11">{label}</text>'
                    f'<text x="{cx:.1f}" y="414" text-anchor="middle" class="m w" font-size="16">{esc(fmt_compact(value))}</text>'
                )
        parts.append(_overlay(w, h))
        return svg_document(w, h, "".join(parts), style=STYLE, title=f"GitHub stats of @{stats.username}",
                            desc=f"Score {score}: {stats.total_commits} commits, {stats.total_stars} stars")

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
