from ..models import UserStats
from .base import (
    MONO, RenderOptions, Theme, esc, fmt_compact, fmt_int, pixel_frame, seeded_rng, segments,
    svg_document, truncate,
)

GREEN = "#00FF41"
DARK = "#003B00"
MID = "#008F11"
LIGHT = "#D1FFD6"
BG = "#050505"

STYLE = (
    f".m{{font-family:{MONO}}}"
    f".g{{fill:{GREEN}}}.mid{{fill:{MID}}}.lt{{fill:{LIGHT}}}"
    ".blink{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
    # `both` keeps elements hidden only while the animation is pending; with reduced motion
    # (animation:none) they are simply visible.
    ".seg{animation:on .2s steps(1) both}@keyframes on{from{opacity:0}to{opacity:1}}"
    ".boot{animation:on .1s steps(1) both}"
)


def _rain(seed: str, width: int, height: int) -> str:
    """Rows of 0/1 spaced into columns. The pattern repeats every `height` px and the block
    scrolls down by exactly `height`, so the loop is seamless."""
    rng = seeded_rng(seed)
    cols = width // 20 + 1
    count = height // 20
    period = count * 20
    lines = ["".join(rng.choice("01") if rng.random() > 0.35 else " " for _ in range(cols)) for _ in range(count)]
    rows = [
        f'<text x="4" y="{i * 20 + 14 - period * rep}" xml:space="preserve">{line}</text>'
        for rep in (0, 1)
        for i, line in enumerate(lines)
    ]
    return (
        f"<style>.rain{{animation:rain 24s linear infinite}}"
        f"@keyframes rain{{from{{transform:translateY(0)}}to{{transform:translateY({period}px)}}}}</style>"
        f'<g opacity="0.08" class="m g" font-size="14" letter-spacing="11.6" clip-path="url(#inner)">'
        f'<g class="rain">{"".join(rows)}</g></g>'
    )


def _frame(width: int, height: int) -> str:
    return (
        f'<rect width="{width}" height="{height}" fill="{BG}"/>'
        f'<clipPath id="inner"><rect x="18" y="18" width="{width - 36}" height="{height - 36}"/></clipPath>'
        f'<polygon points="{pixel_frame(8, 8, width - 16, height - 16, 6)}" fill="none" stroke="{GREEN}" stroke-width="3"/>'
        f'<polygon points="{pixel_frame(18, 18, width - 36, height - 36, 4)}" fill="none" stroke="{DARK}" stroke-width="2"/>'
    )


def _badge(text: str, right: int, y: int) -> str:
    text = truncate(text, 8)
    width = max(56, len(text) * 15 + 28)
    x = right - width
    return (
        f'<polygon points="{pixel_frame(x, y, width, 44, 4)}" fill="{GREEN}"/>'
        f'<text x="{x + width / 2}" y="{y + 30}" text-anchor="middle" class="m" font-size="22" '
        f'font-weight="700" fill="{BG}">{esc(text)}</text>'
    )


class Matrix8BitTheme(Theme):
    id = "matrix_8bit"
    name = "Matrix 8-Bit"
    group = "games"
    description = "Terminal retro verde com chuva de 0/1, moldura pixelada e assinatura BK."

    width = 800
    height = 440

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        w, h = self.width, self.height
        parts = [_frame(w, h), _rain(stats.username, w, h)]

        # Header -------------------------------------------------------------
        text_x = 40
        if opts.show("avatar") and stats.avatar_b64:
            parts.append(
                '<filter id="phos"><feColorMatrix type="matrix" values="0 0 0 0 0  0.3 0.6 0.1 0 0  '
                '0 0 0 0 0  0 0 0 1 0"/></filter>'
                '<clipPath id="av"><rect x="40" y="30" width="52" height="52"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="40" y="30" width="52" height="52" clip-path="url(#av)" '
                'filter="url(#phos)" preserveAspectRatio="xMidYMid slice"/>'
                f'<rect x="40" y="30" width="52" height="52" fill="none" stroke="{GREEN}" stroke-width="2"/>'
            )
            text_x = 108
        header = f"> SYS.USER // @{truncate(stats.username, 28)}"
        parts.append(
            f'<text x="{text_x}" y="54" class="m g" font-size="18" font-weight="700">{esc(header)}</text>'
            f'<rect class="blink" x="{text_x + len(header) * 10.8 + 4}" y="40" width="10" height="17" fill="{GREEN}"/>'
        )
        sub = " · ".join(p for p in (stats.display_name, stats.location, stats.company) if p)
        parts.append(f'<text x="{text_x}" y="76" class="m mid" font-size="13">{esc(truncate(sub, 52))}</text>')
        parts.append(_badge(opts.custom_title or "BK", w - 40, 28))
        parts.append(f'<line x1="40" y1="96" x2="{w - 40}" y2="96" stroke="{DARK}" stroke-width="2" stroke-dasharray="6 4"/>')

        # Left column: boot telemetry ------------------------------------------
        rows = [
            ("age", "UPTIME", f"{stats.account_age_years}y", "[ONLINE]"),
            ("commits", "COMMITS", fmt_int(stats.total_commits), "[ OK ]"),
            ("prs", "PULL_REQS", fmt_int(stats.total_prs), "[ OK ]"),
            ("issues", "ISSUES", fmt_int(stats.total_issues), "[ OK ]"),
            ("stars", "STARS", fmt_int(stats.total_stars), "[ OK ]"),
            ("repos", "REPOS", fmt_int(stats.public_repos), "[ OK ]"),
            ("followers", "FOLLOWERS", fmt_int(stats.followers), "[ OK ]"),
            ("streak", "STREAK", f"{stats.streak_days}d", "[ OK ]" if stats.streak_days else "[IDLE]"),
        ]
        rows = [r for r in rows if opts.show(r[0])]
        parts.append('<text x="40" y="124" class="m lt" font-size="13" font-weight="700">[ BOOT_TELEMETRY ]</text>')
        for i, (_, label, value, status) in enumerate(rows):
            y = 150 + i * 26
            delay = f'style="animation-delay:{0.15 + i * 0.12:.2f}s"'
            leader_x1 = 40 + (len(label) + 2) * 7.8 + 6
            leader_x2 = 262 - len(value) * 7.8
            leader = (
                f'<line x1="{leader_x1:.1f}" y1="{y - 4}" x2="{leader_x2:.1f}" y2="{y - 4}" '
                f'stroke="{DARK}" stroke-width="2" stroke-dasharray="2 4"/>'
                if leader_x2 > leader_x1 + 8 else ""
            )
            parts.append(
                f'<g class="boot" {delay}>'
                f'<text x="40" y="{y}" class="m g" font-size="13">▸ {label}</text>{leader}'
                f'<text x="270" y="{y}" text-anchor="end" class="m lt" font-size="13" font-weight="700">{esc(value)}</text>'
                f'<text x="282" y="{y}" class="m {"mid" if status == "[IDLE]" else "g"}" font-size="12">{status}</text>'
                "</g>"
            )

        # Right column: language modules + top repos ---------------------------
        x0, x1 = 400, w - 40
        y = 124
        if opts.show("languages"):
            parts.append(f'<text x="{x0}" y="{y}" class="m lt" font-size="13" font-weight="700">[ LANG_MODULES ]</text>')
            y += 26
            if not stats.languages:
                parts.append(f'<text x="{x0}" y="{y}" class="m mid" font-size="12">NO_MODULES_FOUND</text>')
                y += 26
            count, gap = 22, 3
            seg_w = (x1 - x0 - gap * (count - 1)) / count
            for li, lang in enumerate(stats.languages[:5]):
                parts.append(
                    f'<text x="{x0}" y="{y}" class="m g" font-size="12">{esc(truncate(lang.name, 22).upper())}</text>'
                    f'<text x="{x1}" y="{y}" text-anchor="end" class="m lt" font-size="12">{lang.percentage:.1f}%</text>'
                )
                filled = segments(lang.percentage, count)
                for s in range(count):
                    sx = x0 + s * (seg_w + gap)
                    if s < filled:
                        parts.append(
                            f'<rect class="seg" style="animation-delay:{0.3 + li * 0.15 + s * 0.04:.2f}s" '
                            f'x="{sx:.1f}" y="{y + 6}" width="{seg_w:.1f}" height="9" fill="{GREEN}"/>'
                        )
                    else:
                        parts.append(f'<rect x="{sx:.1f}" y="{y + 6}" width="{seg_w:.1f}" height="9" fill="{DARK}"/>')
                y += 31
            y += 8
        if opts.show("top_repos") and stats.top_repos:
            parts.append(f'<text x="{x0}" y="{y}" class="m lt" font-size="13" font-weight="700">[ TOP_REPOS ]</text>')
            for i, repo in enumerate(stats.top_repos[:3]):
                ry = y + 22 + i * 20
                parts.append(
                    f'<text x="{x0}" y="{ry}" class="m g" font-size="12">'
                    f'<tspan class="lt">★{esc(fmt_compact(repo.stars)).rjust(5)}</tspan>  {esc(truncate(repo.name, 30))}</text>'
                )

        # Footer -------------------------------------------------------------
        footer = f"root@github:~$ ./render --user=@{truncate(stats.username, 20)} --theme={self.id}"
        parts.append(
            f'<text x="40" y="{h - 34}" class="m mid" font-size="11">{esc(footer)}</text>'
            f'<rect class="blink" x="{40 + len(footer) * 6.6 + 4}" y="{h - 43}" width="7" height="11" fill="{MID}"/>'
            f'<text x="{w - 40}" y="{h - 34}" text-anchor="end" class="m mid" font-size="11">'
            f'SRC:{"GRAPHQL.V4" if stats.source == "graphql" else stats.source.upper()}</text>'
        )
        return svg_document(w, h, "".join(parts), style=STYLE, title=f"GitHub stats of @{stats.username}",
                            desc=f"{stats.display_name}: {stats.total_commits} commits, {stats.total_stars} stars")

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        w, h = self.width, 200
        body = (
            _frame(w, h)
            + _rain(title, w, h)
            + f'<text x="40" y="80" class="m g" font-size="26" font-weight="700">{esc(truncate(title, 40))}</text>'
            + f'<text x="40" y="118" class="m lt" font-size="14">&gt; ERR: {esc(truncate(detail, 70))}</text>'
            + f'<rect class="blink" x="40" y="138" width="10" height="17" fill="{GREEN}"/>'
            + _badge(opts.custom_title or "BK", w - 40, 28)
        )
        return svg_document(w, h, body, style=STYLE, title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        w, h = 560, 64
        text = f"RADAR ATIVO // VISITANTE DE: {truncate(label, 32)}"
        body = (
            f'<rect width="{w}" height="{h}" fill="{BG}"/>'
            f'<polygon points="{pixel_frame(4, 4, w - 8, h - 8, 4)}" fill="none" stroke="{GREEN}" stroke-width="2"/>'
            f'<rect class="blink" x="22" y="26" width="12" height="12" fill="{GREEN}"/>'
            f'<text x="46" y="37" class="m g" font-size="14" font-weight="700">{esc(text)}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=text)
