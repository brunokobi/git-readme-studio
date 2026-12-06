from datetime import date, timedelta

from ..models import UserStats
from .base import (
    MONO, RenderOptions, Theme, esc, fmt_compact, fmt_int, log_score, pixel_frame, seeded_rng, segments,
    svg_document, truncate,
)

GREEN = "#00FF41"
DARK = "#003B00"
MID = "#008F11"
LIGHT = "#D1FFD6"
BG = "#050505"
WEEKDAYS = ("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN")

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

    layouts = ("compact", "full")

    width = 800
    height = 440
    full_height = 880

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        if opts.layout == "full":
            return self._render_full(stats, opts)
        return self._render_compact(stats, opts)

    def _render_compact(self, stats: UserStats, opts: RenderOptions) -> str:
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

    # ------------------------------------------------------------------ full

    def _full_header(self, stats: UserStats, opts: RenderOptions) -> str:
        w = self.width
        out = []
        text_x = 40
        if opts.show("avatar") and stats.avatar_b64:
            out.append(
                '<filter id="phos"><feColorMatrix type="matrix" values="0 0 0 0 0  0.3 0.6 0.1 0 0  '
                '0 0 0 0 0  0 0 0 1 0"/></filter>'
                '<pattern id="scan" width="3" height="3" patternUnits="userSpaceOnUse">'
                '<rect width="3" height="1" fill="#000" fill-opacity=".45"/></pattern>'
                '<clipPath id="av"><rect x="40" y="30" width="70" height="70"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="40" y="30" width="70" height="70" clip-path="url(#av)" '
                'filter="url(#phos)" preserveAspectRatio="xMidYMid slice"/>'
                '<rect x="40" y="30" width="70" height="70" fill="url(#scan)"/>'
                f'<rect x="40" y="30" width="70" height="70" fill="none" stroke="{GREEN}" stroke-width="2"/>'
            )
            text_x = 126
        header = f"> SYS.USER // @{truncate(stats.username, 28)}"
        out.append(
            f'<text x="{text_x}" y="52" class="m g" font-size="18" font-weight="700">{esc(header)}</text>'
            f'<rect class="blink" x="{text_x + len(header) * 10.8 + 4}" y="38" width="10" height="17" fill="{GREEN}"/>'
        )
        sub = " · ".join(p for p in (stats.display_name, stats.location, stats.company) if p)
        out.append(f'<text x="{text_x}" y="74" class="m lt" font-size="13">{esc(truncate(sub, 52))}</text>')
        if stats.bio:
            out.append(f'<text x="{text_x}" y="94" class="m mid" font-size="12"># {esc(truncate(stats.bio, 66))}</text>')
        out.append(_badge(opts.custom_title or "BK", w - 40, 28))
        out.append(
            f'<text x="{w - 40}" y="94" text-anchor="end" class="m mid" font-size="11">'
            f'TTY0 · {"GRAPHQL.V4" if stats.source == "graphql" else esc(stats.source.upper())}</text>'
            f'<line x1="40" y1="114" x2="{w - 40}" y2="114" stroke="{DARK}" stroke-width="2" stroke-dasharray="6 4"/>'
        )
        return "".join(out)

    def _full_telemetry(self, stats: UserStats, opts: RenderOptions, y0: float) -> str:
        best = "[BEST]" if stats.longest_streak_days else "[IDLE]"
        rows = [
            ("age", "UPTIME", f"{stats.account_age_years}y", "[ONLINE]"),
            ("commits", "COMMITS", fmt_int(stats.total_commits), "[ OK ]"),
            ("prs", "PULL_REQS", fmt_int(stats.total_prs), "[ OK ]"),
            ("issues", "ISSUES", fmt_int(stats.total_issues), "[ OK ]"),
            ("stars", "STARS", fmt_int(stats.total_stars), "[ OK ]"),
            ("forks", "FORKS", fmt_int(stats.total_forks), "[ OK ]"),
            ("repos", "REPOS", fmt_int(stats.public_repos), "[ OK ]"),
            ("followers", "FOLLOWERS", fmt_int(stats.followers), "[ OK ]"),
            ("streak", "STREAK", f"{stats.streak_days}d", "[ OK ]" if stats.streak_days else "[IDLE]"),
            ("streak", "MAX_STREAK", f"{stats.longest_streak_days}d", best),
        ]
        rows = [r for r in rows if opts.show(r[0])]
        out = [f'<text x="40" y="{y0}" class="m lt" font-size="13" font-weight="700">[ BOOT_TELEMETRY ]</text>']
        if not rows:
            out.append(f'<text x="40" y="{y0 + 26}" class="m mid" font-size="12">ALL_SENSORS_MUTED</text>')
        for i, (_, label, value, status) in enumerate(rows):
            y = y0 + 26 + i * 22
            leader_x1 = 40 + (len(label) + 2) * 7.8 + 6
            leader_x2 = 262 - len(value) * 7.8
            leader = (
                f'<line x1="{leader_x1:.1f}" y1="{y - 4}" x2="{leader_x2:.1f}" y2="{y - 4}" '
                f'stroke="{DARK}" stroke-width="2" stroke-dasharray="2 4"/>'
                if leader_x2 > leader_x1 + 8 else ""
            )
            out.append(
                f'<g class="boot" style="animation-delay:{0.15 + i * 0.1:.2f}s">'
                f'<text x="40" y="{y}" class="m g" font-size="13">▸ {label}</text>{leader}'
                f'<text x="270" y="{y}" text-anchor="end" class="m lt" font-size="13" font-weight="700">{esc(value)}</text>'
                f'<text x="282" y="{y}" class="m {"mid" if status == "[IDLE]" else "g"}" font-size="12">{status}</text>'
                "</g>"
            )
        return "".join(out)

    def _full_languages(self, stats: UserStats, x0: float, x1: float, y: float) -> str:
        out = [f'<text x="{x0}" y="{y}" class="m lt" font-size="13" font-weight="700">[ LANG_MODULES ]</text>']
        y += 26
        if not stats.languages:
            out.append(f'<text x="{x0}" y="{y}" class="m mid" font-size="12">NO_MODULES_FOUND</text>'
                       f'<text x="{x0}" y="{y + 20}" class="m mid" font-size="12">$ git push something --force-with-love</text>')
            return "".join(out)
        count, gap = 24, 3
        seg_w = (x1 - x0 - gap * (count - 1)) / count
        for li, lang in enumerate(stats.languages[:5]):
            out.append(
                f'<text x="{x0}" y="{y}" class="m g" font-size="12">{esc(truncate(lang.name, 22).upper())}</text>'
                f'<text x="{x1}" y="{y}" text-anchor="end" class="m lt" font-size="12">{lang.percentage:.1f}%</text>'
            )
            filled = segments(lang.percentage, count)
            for s in range(count):
                sx = x0 + s * (seg_w + gap)
                if s < filled:
                    out.append(
                        f'<rect class="seg" style="animation-delay:{0.3 + li * 0.15 + s * 0.04:.2f}s" '
                        f'x="{sx:.1f}" y="{y + 6}" width="{seg_w:.1f}" height="9" fill="{GREEN}"/>'
                    )
                else:
                    out.append(f'<rect x="{sx:.1f}" y="{y + 6}" width="{seg_w:.1f}" height="9" fill="{DARK}"/>')
            y += 31
        total = stats.total_code_bytes
        out.append(
            f'<text x="{x0}" y="{y + 6}" class="m mid" font-size="12">MODULES_LOADED: '
            f'<tspan class="lt">{len(stats.languages[:5])}</tspan> · SIZE: <tspan class="lt">{esc(fmt_compact(total))}B</tspan></text>'
        )
        return "".join(out)

    def _full_repos(self, stats: UserStats, y0: float) -> str:
        w = self.width
        x0, x1 = 40, w - 40
        cmd = "ls -lS ~/repos --sort=stars | head -10"
        out = [
            f'<text x="{x0}" y="{y0}" class="m g" font-size="13" font-weight="700">root@github:~$ '
            f'<tspan class="lt">{cmd}</tspan></text>',
        ]
        repos = stats.top_repos[:10]
        if not repos:
            out.append(
                f'<text x="{x0}" y="{y0 + 30}" class="m mid" font-size="13">total 0</text>'
                f'<text x="{x0}" y="{y0 + 54}" class="m g" font-size="13">'
                "&gt; no public repositories yet. run `git init` and come back soon :)</text>"
            )
            return "".join(out)
        hy = y0 + 22
        cols = (
            f'<rect x="{x0 - 4}" y="{hy - 13}" width="{x1 - x0 + 8}" height="18" fill="{DARK}"/>'
            f'<text x="{x0}" y="{hy}" class="m lt" font-size="11" font-weight="700">'
            f'<tspan x="{x0}">PID</tspan><tspan x="{x0 + 34}">PERMS</tspan></text>'
            f'<text x="{x0 + 196}" y="{hy}" text-anchor="end" class="m lt" font-size="11" font-weight="700">STARS</text>'
            f'<text x="{x0 + 246}" y="{hy}" text-anchor="end" class="m lt" font-size="11" font-weight="700">FORKS</text>'
            f'<text x="{x0 + 262}" y="{hy}" class="m lt" font-size="11" font-weight="700">LOAD</text>'
            f'<text x="{x0 + 352}" y="{hy}" class="m lt" font-size="11" font-weight="700">LANG</text>'
            f'<text x="{x0 + 446}" y="{hy}" class="m lt" font-size="11" font-weight="700">NAME</text>'
        )
        out.append(cols)
        top_score = repos[0].stars + repos[0].forks
        for i, repo in enumerate(repos):
            y = hy + 22 + i * 21
            first = i == 0
            text_cls = "" if first else "g"
            fill = f' fill="{BG}"' if first else ""
            row = []
            if first:
                row.append(f'<rect x="{x0 - 4}" y="{y - 14}" width="{x1 - x0 + 8}" height="19" fill="{GREEN}"/>')
            name = truncate(repo.name, 26)
            desc_room = 38 - len(name) - 4
            desc = truncate(repo.description, desc_room) if repo.description and desc_room >= 6 else ""
            lang = truncate(repo.primary_language, 11) if repo.primary_language else "-"
            row.append(
                f'<text x="{x0}" y="{y}" class="m {text_cls}" font-size="12"{fill}>'
                f'<tspan x="{x0}" font-weight="700">{i + 1:02d}</tspan>'
                f'<tspan x="{x0 + 34}" class="{"" if first else "mid"}">drwxr-xr-x</tspan></text>'
                f'<text x="{x0 + 196}" y="{y}" text-anchor="end" class="m {"" if first else "lt"}" font-size="12" font-weight="700"{fill}>'
                f'{esc(fmt_compact(repo.stars))}</text>'
                f'<text x="{x0 + 246}" y="{y}" text-anchor="end" class="m {text_cls}" font-size="12"{fill}>{esc(fmt_compact(repo.forks))}</text>'
            )
            # `top`-style load meter: log share of the #1 repo
            filled = max(1, round(10 * log_score(repo.stars + repo.forks, max(top_score, 1))))
            for s in range(10):
                color = (BG if s < filled else "#0A6B1E") if first else (GREEN if s < filled else DARK)
                row.append(f'<rect x="{x0 + 262 + s * 8}" y="{y - 9}" width="6" height="10" fill="{color}"/>')
            row.append(
                f'<text x="{x0 + 352}" y="{y}" class="m {"" if first else "mid"}" font-size="12"{fill}>{esc(lang)}</text>'
                f'<text x="{x0 + 446}" y="{y}" class="m {"" if first else "lt"}" font-size="12" font-weight="700"{fill}>'
                f'{esc(name)}'
                + (f'<tspan font-weight="400" class="{"" if first else "mid"}">  # {esc(desc)}</tspan>' if desc else "")
                + "</text>"
            )
            out.append(f'<g class="boot" style="animation-delay:{0.6 + i * 0.08:.2f}s">{"".join(row)}</g>')
        if len(repos) < 10:
            out.append(
                f'<text x="{x0}" y="{hy + 22 + len(repos) * 21}" class="m mid" font-size="12">'
                f'-- EOF: {len(repos)} repo{"s" if len(repos) != 1 else ""} listed --</text>'
            )
        return "".join(out)

    def _full_activity(self, stats: UserStats, opts: RenderOptions, y0: float) -> str:
        w = self.width
        out = [
            f'<line x1="40" y1="{y0 - 24}" x2="{w - 40}" y2="{y0 - 24}" stroke="{DARK}" stroke-width="2" stroke-dasharray="6 4"/>',
            f'<text x="40" y="{y0}" class="m lt" font-size="13" font-weight="700">[ ACTIVITY_MAP // 12W ]</text>',
        ]
        # heatmap ------------------------------------------------------------------
        gx, gy, cell, gap = 62, y0 + 14, 12, 3
        for d, label in ((0, "M"), (2, "W"), (4, "F"), (6, "S")):
            out.append(f'<text x="40" y="{gy + d * (cell + gap) + 10}" class="m mid" font-size="10">{label}</text>')
        activity = stats.recent_activity
        heat = ("#0B1F0B", DARK, MID, "#00C832", GREEN)
        if not any(activity):
            for col in range(12):
                for row in range(7):
                    out.append(f'<rect x="{gx + col * (cell + gap)}" y="{gy + row * (cell + gap)}" width="{cell}" height="{cell}" fill="{heat[0]}"/>')
            out.append(f'<rect x="{gx + 50}" y="{gy + 44}" width="80" height="20" fill="{BG}" stroke="{DARK}"/>'
                       f'<text x="{gx + 90}" y="{gy + 58}" text-anchor="middle" class="m g" font-size="11">NO_SIGNAL</text>')
        else:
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
                level = 0 if count == 0 else min(4, 1 + int(3 * count / peak))
                out.append(
                    f'<rect x="{gx + col * (cell + gap)}" y="{gy + day.weekday() * (cell + gap)}" '
                    f'width="{cell}" height="{cell}" fill="{heat[level]}"/>'
                )

        # key stats ----------------------------------------------------------------
        sx = 286
        active = sum(1 for d in activity if d > 0)
        days = len(activity)
        totals = stats.weekday_totals if len(stats.weekday_totals) == 7 else [0] * 7
        peak_day = WEEKDAYS[max(range(7), key=lambda d: totals[d])] if any(totals) else "---"
        facts = [
            ("CONTRIB_1Y", fmt_int(stats.contributions_last_year)),
            ("ACTIVE_DAYS", f"{active}/{days}" if days else "0"),
            ("AVG_PER_DAY", f"{sum(activity) / days:.1f}" if days else "0.0"),
            ("PEAK_DAY", peak_day),
        ]
        for i, (label, value) in enumerate(facts):
            y = y0 + 26 + i * 24
            out.append(
                f'<text x="{sx}" y="{y}" class="m g" font-size="12">{label}</text>'
                f'<text x="{sx + 150}" y="{y}" text-anchor="end" class="m lt" font-size="13" font-weight="700">{esc(value)}</text>'
            )
        ly = y0 + 26 + 4 * 24
        out.append(f'<text x="{sx}" y="{ly}" class="m mid" font-size="10">LESS</text>')
        out.extend(f'<rect x="{sx + 36 + k * 15}" y="{ly - 9}" width="11" height="11" fill="{heat[k]}"/>' for k in range(5))
        out.append(f'<text x="{sx + 150}" y="{ly}" text-anchor="end" class="m mid" font-size="10">MORE</text>')

        # weekday histogram ----------------------------------------------------------
        hx, x1 = 480, w - 40
        out.append(f'<text x="{hx}" y="{y0}" class="m lt" font-size="13" font-weight="700">[ CRON // WEEKDAYS ]</text>')
        top = max(totals) if any(totals) else 0
        col_w = (x1 - hx) / 7
        seg_h, seg_gap, count = 7, 3, 8
        base_y = y0 + 16 + count * (seg_h + seg_gap)
        for d in range(7):
            bx = hx + d * col_w + 6
            bw = col_w - 12
            filled = segments(100 * totals[d] / top, count) if top else 0
            is_peak = top and totals[d] == top
            for s in range(count):
                sy = base_y - (s + 1) * (seg_h + seg_gap) + seg_gap
                color = (LIGHT if is_peak else GREEN) if s < filled else DARK
                cls = f' class="seg" style="animation-delay:{0.9 + d * 0.06 + s * 0.05:.2f}s"' if s < filled else ""
                out.append(f'<rect{cls} x="{bx:.1f}" y="{sy}" width="{bw:.1f}" height="{seg_h}" fill="{color}"/>')
            out.append(
                f'<text x="{bx + bw / 2:.1f}" y="{base_y + 16}" text-anchor="middle" class="m {"lt" if is_peak else "mid"}" '
                f'font-size="11" font-weight="{"700" if is_peak else "400"}">{WEEKDAYS[d][:2]}</text>'
            )
        return "".join(out)

    def _render_full(self, stats: UserStats, opts: RenderOptions) -> str:
        w, h = self.width, self.full_height
        parts = [_frame(w, h), _rain(stats.username, w, h), self._full_header(stats, opts)]
        parts.append(self._full_telemetry(stats, opts, 142))
        if opts.show("languages"):
            parts.append(self._full_languages(stats, 400, w - 40, 142))
        if opts.show("top_repos"):
            parts.append(f'<line x1="40" y1="388" x2="{w - 40}" y2="388" stroke="{DARK}" stroke-width="2" stroke-dasharray="6 4"/>')
            parts.append(self._full_repos(stats, 416))
        if opts.show("activity"):
            parts.append(self._full_activity(stats, opts, 690))

        footer = f"root@github:~$ ./render --user=@{truncate(stats.username, 20)} --theme={self.id} --full"
        parts.append(
            f'<text x="40" y="{h - 34}" class="m mid" font-size="11">{esc(footer)}</text>'
            f'<rect class="blink" x="{40 + len(footer) * 6.6 + 4}" y="{h - 43}" width="7" height="11" fill="{MID}"/>'
            f'<text x="{w - 40}" y="{h - 34}" text-anchor="end" class="m mid" font-size="11">'
            f'TOP {min(10, len(stats.top_repos))} · EXIT 0</text>'
        )
        return svg_document(w, h, "".join(parts), style=STYLE, title=f"GitHub stats of @{stats.username}",
                            desc=f"{stats.display_name}: {stats.total_commits} commits, {stats.total_stars} stars, "
                                 f"top {min(10, len(stats.top_repos))} repositories")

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
