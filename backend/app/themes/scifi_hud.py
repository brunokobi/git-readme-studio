from datetime import date, datetime, timedelta, timezone

from ..models import UserStats
from .base import (
    MONO, SANS, RenderOptions, Theme, chamfer_points, esc, fmt_compact, fmt_int, log_score, segments, svg_document,
    truncate,
)

BG = "#09111E"
CYAN = "#38BDF8"
ORANGE = "#FB923C"
TEXT = "#E2E8F0"
DIM = "#64748B"

STYLE = (
    f".m{{font-family:{MONO}}}.s{{font-family:{SANS}}}"
    f".c{{fill:{CYAN}}}.o{{fill:{ORANGE}}}.t{{fill:{TEXT}}}.dim{{fill:{DIM}}}"
    ".scan{animation:scan 5s linear infinite}@keyframes scan{from{transform:translateY(0)}to{transform:translateY(400px)}}"
    ".gauge{animation:gauge 1.4s ease-out both}@keyframes gauge{from{stroke-dashoffset:75}to{stroke-dashoffset:0}}"
    ".charge{animation:charge .25s steps(1) both}@keyframes charge{from{opacity:0}to{opacity:1}}"
    ".ping{animation:ping 2.4s ease-in-out infinite}@keyframes ping{50%{opacity:.3}}"
    ".scanf{animation:scanf 8s linear infinite}@keyframes scanf{from{transform:translateY(0)}to{transform:translateY(900px)}}"
    ".rise{transform-box:fill-box;transform-origin:bottom;animation:rise .8s ease-out both}"
    "@keyframes rise{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
)

HEAT = ("#13233A", "#0E4A6E", "#1F7FB0", CYAN, ORANGE)
WEEKDAYS = ("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN")


def fit(text: str, max_px: float, size: float, mono: bool = True) -> str:
    """Truncate `text` so its approximate rendered width stays under `max_px`."""
    text = " ".join((text or "").split())

    def width(chars: str) -> float:
        if mono:
            return len(chars) * size * 0.62
        return sum(size * (0.95 if c in "WMmw@%" else 0.7 if c.isupper() or c.isdigit() else 0.3 if c in "il.,:;|!'" else 0.56)
                   for c in chars)

    if width(text) <= max_px:
        return text
    while text and width(text + "…") > max_px:
        text = text[:-1]
    return text.rstrip() + "…"

DEFS = (
    "<defs>"
    '<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">'
    f'<path d="M24,0 H0 V24" fill="none" stroke="{CYAN}" stroke-opacity=".06"/></pattern>'
    '<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1">'
    f'<stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset="1" stop-color="{CYAN}" stop-opacity=".18"/></linearGradient>'
    '<filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.6" result="b"/>'
    '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    "</defs>"
)


def _visor(width: int, height: int, scan: str = "scan") -> str:
    return (
        f'<polygon points="{chamfer_points(2, 2, width - 4, height - 4, 26)}" fill="{BG}" stroke="{CYAN}" stroke-width="2"/>'
        f'<polygon points="{chamfer_points(2, 2, width - 4, height - 4, 26)}" fill="url(#grid)"/>'
        f'<polygon points="{chamfer_points(12, 12, width - 24, height - 24, 20)}" fill="none" stroke="{CYAN}" stroke-opacity=".25"/>'
        f'<clipPath id="vz"><polygon points="{chamfer_points(2, 2, width - 4, height - 4, 26)}"/></clipPath>'
        f'<g clip-path="url(#vz)"><rect class="{scan}" x="0" y="-40" width="{width}" height="40" fill="url(#beam)"/></g>'
    )


def _panel(x: float, y: float, w: float, h: float, title: str) -> str:
    return (
        f'<polygon points="{chamfer_points(x, y, w, h, 10)}" fill="{CYAN}" fill-opacity=".04" stroke="{CYAN}" stroke-opacity=".45"/>'
        f'<rect x="{x + 14}" y="{y - 7}" width="{len(title) * 7 + 12}" height="14" fill="{BG}"/>'
        f'<text x="{x + 20}" y="{y + 4}" class="m c" font-size="10" font-weight="700" letter-spacing="1.5">{title}</text>'
    )


def _gauge(cx: float, cy: float, r: float, pct: float, color: str, label: str, value: str, delay: float,
           sub: str = "INTEGRITY") -> str:
    """270-degree gauge. With pathLength=100 and a 200 gap, dashoffset 75 hides any dash <= 75,
    so one shared keyframe grows every value."""
    filled = 75 * max(0.0, min(1.0, pct))
    common = f'cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke-width="7" pathLength="100" transform="rotate(135 {cx} {cy})"'
    return (
        f'<circle {common} stroke="{DIM}" stroke-opacity=".35" stroke-dasharray="75 100"/>'
        f'<circle class="gauge" style="animation-delay:{delay:.2f}s" {common} stroke="{color}" '
        f'stroke-dasharray="{filled:.2f} 200" filter="url(#glow)"/>'
        f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" class="m t" font-size="20" font-weight="700">{value}</text>'
        f'<text x="{cx}" y="{cy + 20}" text-anchor="middle" class="m dim" font-size="9">{sub}</text>'
        f'<text x="{cx}" y="{cy + r + 14}" text-anchor="middle" class="m" font-size="10" font-weight="700" letter-spacing="1.5" fill="{color}">{label}</text>'
    )


class SciFiHudTheme(Theme):
    id = "scifi_hud"
    name = "Sci-Fi Tactical HUD"
    group = "games"
    description = ("Visor tático de cockpit: escudo e casco em gauges, arsenal de linguagens, telemetria e alvos prioritários. "
                   "layout=full mostra a aquisição de alvos com o top 10 e o radar de atividade.")
    layouts = ("compact", "full")

    width = 800
    height = 440
    full_height = 840
    targets_height = 336  # vertical space the target list takes in the full layout

    def _header(self, stats: UserStats, opts: RenderOptions, full: bool = False) -> list[str]:
        w = self.width
        parts = []
        stardate = datetime.now(timezone.utc)
        stardate_text = f"STARDATE {stardate.year}.{stardate.timetuple().tm_yday:03d}"

        name_x = 40
        if opts.show("avatar") and stats.avatar_b64:
            parts.append(
                f'<clipPath id="av"><polygon points="{chamfer_points(36, 30, 52, 52, 10)}"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="36" y="30" width="52" height="52" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>'
                f'<polygon points="{chamfer_points(36, 30, 52, 52, 10)}" fill="none" stroke="{CYAN}" stroke-width="1.5"/>'
            )
            name_x = 102
        parts.append(
            f'<text x="{name_x}" y="44" class="m c" font-size="11" font-weight="700" letter-spacing="2">'
            f'{esc((opts.custom_title or "TACTICAL VISOR").upper()[:24])} // PILOT @{esc(truncate(stats.username, 20).upper())}</text>'
            f'<text x="{name_x}" y="72" class="s t" font-size="24" font-weight="600" letter-spacing=".5">'
            f'{esc(fit(stats.display_name, w - 290 - name_x, 24, mono=False) if full else truncate(stats.display_name, 30))}</text>'
            f'<text x="{w - 40}" y="44" text-anchor="end" class="m o" font-size="11" font-weight="700">{stardate_text}</text>'
            f'<text x="{w - 40}" y="64" text-anchor="end" class="m dim" font-size="11">SECTOR: {esc(truncate(stats.location or "UNKNOWN", 24).upper())}</text>'
            f'<circle class="ping" cx="{w - 40}" cy="78" r="4" fill="{ORANGE}"/>'
        )
        return parts

    def _render_compact(self, stats: UserStats, opts: RenderOptions) -> str:
        w, h = self.width, self.height
        parts = [DEFS, _visor(w, h)]
        parts += self._header(stats, opts)

        # Gauges ---------------------------------------------------------------
        prs, issues = stats.total_prs, stats.total_issues
        shield = prs / (prs + issues) if prs + issues else 0.0
        active = sum(1 for d in stats.recent_activity if d > 0)
        hull = active / len(stats.recent_activity) if stats.recent_activity else 0.0
        parts.append(_panel(30, 108, 200, 296, "DEFENSE"))
        parts.append(_gauge(130, 182, 46, shield, CYAN, "SHIELD · PR RATIO", f"{shield * 100:.0f}%", 0.1))
        parts.append(_gauge(130, 322, 46, hull, ORANGE, "HULL · CONSISTENCY", f"{hull * 100:.0f}%", 0.3))

        # Arsenal --------------------------------------------------------------
        if opts.show("languages"):
            x, y = 248, 108
            parts.append(_panel(x, y, 274, 196, "ARSENAL // STACK"))
            if not stats.languages:
                parts.append(f'<text x="{x + 20}" y="{y + 44}" class="m dim" font-size="12">NO WEAPONS ONLINE</text>')
            cells = 16
            for i, lang in enumerate(stats.languages[:5]):
                ry = y + 34 + i * 33
                filled = segments(lang.percentage, cells)
                parts.append(
                    f'<polygon points="{chamfer_points(x + 16, ry - 12, 10, 16, 3)}" fill="{esc(lang.color)}"/>'
                    f'<text x="{x + 34}" y="{ry}" class="m t" font-size="12" font-weight="700">{esc(truncate(lang.name, 18).upper())}</text>'
                    f'<text x="{x + 258}" y="{ry}" text-anchor="end" class="m c" font-size="11">{lang.percentage:.1f}%</text>'
                )
                for cell in range(cells):
                    cell_x = x + 34 + cell * 14
                    if cell < filled:
                        delay = 0.2 + i * 0.1 + cell * 0.03
                        parts.append(f'<rect class="charge" style="animation-delay:{delay:.2f}s" x="{cell_x}" '
                                     f'y="{ry + 6}" width="11" height="5" fill="{CYAN}"/>')
                    else:
                        parts.append(f'<rect x="{cell_x}" y="{ry + 6}" width="11" height="5" fill="{DIM}" fill-opacity=".3"/>')

        # Telemetry ------------------------------------------------------------
        x, y = 540, 108
        parts.append(_panel(x, y, 230, 196, "TELEMETRY"))
        readouts = [("commits", "COMMITS", fmt_int(stats.total_commits)), ("stars", "STARS", fmt_int(stats.total_stars)),
                    ("prs", "PULL REQS", fmt_int(stats.total_prs)), ("followers", "CREW", fmt_int(stats.followers)),
                    ("streak", "STREAK", f"{stats.streak_days} D"), ("repos", "FLEET", fmt_int(stats.public_repos)),
                    ("age", "SERVICE", f"{stats.account_age_years} Y")]
        readouts = [r for r in readouts if opts.show(r[0])][:6]
        for i, (_, label, value) in enumerate(readouts):
            ry = y + 36 + i * 27
            parts.append(
                f'<text x="{x + 18}" y="{ry}" class="m dim" font-size="11">[{label}]</text>'
                f'<line x1="{x + 18 + (len(label) + 2) * 6.6 + 6:.1f}" y1="{ry - 4}" x2="{x + 150}" y2="{ry - 4}" stroke="{CYAN}" stroke-opacity=".2"/>'
                f'<text x="{x + 212}" y="{ry}" text-anchor="end" class="m t" font-size="13" font-weight="700">{esc(value)}</text>'
            )

        # Targets --------------------------------------------------------------
        if opts.show("top_repos"):
            parts.append(_panel(248, 320, 522, 84, "PRIORITY TARGETS"))
            for i, repo in enumerate(stats.top_repos[:3]):
                tx = 262 + i * 170
                parts.append(
                    f'<polygon points="{chamfer_points(tx, 336, 160, 56, 8)}" fill="{ORANGE}" fill-opacity=".06" stroke="{ORANGE}" stroke-opacity=".6"/>'
                    f'<text x="{tx + 12}" y="360" class="m t" font-size="12" font-weight="700">{esc(truncate(repo.name, 19))}</text>'
                    f'<text x="{tx + 12}" y="380" class="m o" font-size="10">★ {esc(fmt_compact(repo.stars))}  ⑂ {esc(fmt_compact(repo.forks))}'
                    f'{"  " + esc(truncate(repo.primary_language, 10).upper()) if repo.primary_language else ""}</text>'
                )
            if not stats.top_repos:
                parts.append(f'<text x="268" y="366" class="m dim" font-size="12">NO TARGETS ACQUIRED</text>')
        return svg_document(w, h, "".join(parts), style=STYLE, title=f"GitHub stats of @{stats.username}",
                            desc=f"{stats.display_name}: {stats.total_commits} commits, {stats.total_stars} stars")

    # ------------------------------------------------------------------ full

    def _defense(self, stats: UserStats, opts: RenderOptions, x: float, y: float, w: float, h: float) -> str:
        prs, issues = stats.total_prs, stats.total_issues
        active = sum(1 for d in stats.recent_activity if d > 0)
        gauges = []
        if opts.show("prs"):
            shield = prs / (prs + issues) if prs + issues else 0.0
            gauges.append((shield, CYAN, "SHIELD", f"{shield * 100:.0f}%", "PR RATIO"))
        if opts.show("activity"):
            hull = active / len(stats.recent_activity) if stats.recent_activity else 0.0
            reactor = log_score(stats.contributions_last_year, 2000)
            gauges.append((hull, ORANGE, "HULL", f"{hull * 100:.0f}%", "CONSIST."))
            gauges.append((reactor, "#A78BFA", "REACTOR", f"{reactor * 100:.0f}%", "OUTPUT"))
        out = [_panel(x, y, w, h, "DEFENSE GRID")]
        if not gauges:
            out.append(f'<text x="{x + 20}" y="{y + 44}" class="m dim" font-size="12">SYSTEMS OFFLINE</text>')
        slot = w / 3
        for i, (pct, color, label, value, sub) in enumerate(gauges):
            out.append(_gauge(x + slot * (i + 0.5), y + 66, 36, pct, color, label, value, 0.1 + i * 0.2, sub))
        return "".join(out)

    def _telemetry(self, stats: UserStats, opts: RenderOptions, x: float, y: float, w: float, h: float) -> str:
        readouts = [("commits", "COMMITS", fmt_int(stats.total_commits)), ("stars", "STARS", fmt_int(stats.total_stars)),
                    ("prs", "PULL REQS", fmt_int(stats.total_prs)), ("issues", "ISSUES", fmt_int(stats.total_issues)),
                    ("forks", "FORKS", fmt_int(stats.total_forks)), ("followers", "CREW", fmt_int(stats.followers)),
                    ("repos", "FLEET", fmt_int(stats.public_repos)), ("age", "SERVICE", f"{stats.account_age_years} Y")]
        readouts = [r for r in readouts if opts.show(r[0])]
        out = [_panel(x, y, w, h, "TELEMETRY")]
        if not readouts:
            out.append(f'<text x="{x + 20}" y="{y + 44}" class="m dim" font-size="12">NO TELEMETRY LINK</text>')
        col_w = (w - 20) / 2
        for i, (_, label, value) in enumerate(readouts):
            cx, ry = x + 10 + (i // 4) * col_w, y + 36 + (i % 4) * 28
            value_text = fit(value, 64, 13)
            out.append(
                f'<text x="{cx + 8}" y="{ry}" class="m dim" font-size="11">[{label}]</text>'
                f'<line x1="{cx + 8 + (len(label) + 2) * 6.6 + 4:.1f}" y1="{ry - 4}" x2="{cx + col_w - 18 - len(value_text) * 8:.1f}" '
                f'y2="{ry - 4}" stroke="{CYAN}" stroke-opacity=".2"/>'
                f'<text x="{cx + col_w - 10}" y="{ry}" text-anchor="end" class="m t" font-size="13" font-weight="700">{esc(value_text)}</text>'
            )
        return "".join(out)

    def _targets(self, stats: UserStats, x: float, y: float, w: float, h: float) -> str:
        repos = stats.top_repos[:10]
        out = [_panel(x, y, w, h, "TARGET ACQUISITION // TOP 10")]
        out.append(f'<text x="{x + w - 18}" y="{y + 4}" text-anchor="end" class="m o ping" font-size="10" font-weight="700">'
                   f'{len(repos)} CONTACT{"S" if len(repos) != 1 else ""} LOCKED</text>')
        if not repos:
            cx, cy = x + w / 2, y + h / 2 + 4
            out.append(
                f'<circle cx="{cx}" cy="{cy}" r="70" fill="none" stroke="{CYAN}" stroke-opacity=".2"/>'
                f'<circle cx="{cx}" cy="{cy}" r="44" fill="none" stroke="{CYAN}" stroke-opacity=".2" stroke-dasharray="3 5"/>'
                f'<line x1="{cx - 80}" y1="{cy}" x2="{cx + 80}" y2="{cy}" stroke="{CYAN}" stroke-opacity=".15"/>'
                f'<line x1="{cx}" y1="{cy - 80}" x2="{cx}" y2="{cy + 80}" stroke="{CYAN}" stroke-opacity=".15"/>'
                f'<rect x="{cx - 160}" y="{cy - 26}" width="320" height="46" fill="{BG}"/>'
                f'<text x="{cx}" y="{cy - 6}" text-anchor="middle" class="m o" font-size="14" font-weight="700" letter-spacing="2">NO TARGETS ACQUIRED</text>'
                f'<text x="{cx}" y="{cy + 12}" text-anchor="middle" class="m dim" font-size="11">SECTOR CLEAR // AWAITING FIRST REPOSITORY</text>'
            )
            return "".join(out)
        cols = {"id": x + 22, "ret": x + 76, "name": x + 92, "bar": x + 300, "stars": x + 548, "forks": x + 618, "cls": x + 634}
        hy = y + 30
        out.append(
            f'<text x="{cols["id"]}" y="{hy}" class="m dim" font-size="9.5" letter-spacing="1">ID</text>'
            f'<text x="{cols["name"]}" y="{hy}" class="m dim" font-size="9.5" letter-spacing="1">DESIGNATION</text>'
            f'<text x="{cols["bar"]}" y="{hy}" class="m dim" font-size="9.5" letter-spacing="1">THREAT LEVEL</text>'
            f'<text x="{cols["stars"]}" y="{hy}" text-anchor="end" class="m dim" font-size="9.5" letter-spacing="1">★ STARS</text>'
            f'<text x="{cols["forks"]}" y="{hy}" text-anchor="end" class="m dim" font-size="9.5" letter-spacing="1">⑂ FORKS</text>'
            f'<text x="{cols["cls"]}" y="{hy}" class="m dim" font-size="9.5" letter-spacing="1">CLASS</text>'
            f'<line x1="{x + 14}" y1="{hy + 7}" x2="{x + w - 14}" y2="{hy + 7}" stroke="{CYAN}" stroke-opacity=".3"/>'
        )
        top = max(1, repos[0].stars)
        cells = 16
        for i in range(10):
            ry = y + 58 + i * 26
            stripe = (f'<rect x="{x + 14}" y="{ry - 16}" width="{w - 28}" height="22" fill="{CYAN}" fill-opacity=".035"/>'
                      if i % 2 == 0 else "")
            if i >= len(repos):
                out.append(
                    stripe
                    + f'<text x="{cols["id"]}" y="{ry}" class="m dim" font-size="11" opacity=".6">T-{i + 1:02d}</text>'
                    + f'<text x="{cols["name"]}" y="{ry}" class="m dim" font-size="11" opacity=".6">-- NO CONTACT --</text>'
                    + "".join(f'<rect x="{cols["bar"] + c * 13}" y="{ry - 8}" width="10" height="6" fill="{DIM}" fill-opacity=".15"/>'
                              for c in range(cells))
                )
                continue
            repo = repos[i]
            hot = i < 3
            color = ORANGE if hot else CYAN
            filled = segments(100 * log_score(repo.stars, top) if repo.stars else 0, cells)
            rx, rcy = cols["ret"], ry - 4
            lang = repo.primary_language
            out.append(
                f'<g class="charge" style="animation-delay:{0.15 + i * 0.07:.2f}s">{stripe}'
                f'<text x="{cols["id"]}" y="{ry}" class="m" font-size="11" font-weight="700" fill="{color}">T-{i + 1:02d}</text>'
                f'<g{" class=\"ping\"" if i == 0 else ""}>'
                f'<circle cx="{rx}" cy="{rcy}" r="6.5" fill="none" stroke="{color}" stroke-width="1.2"/>'
                f'<path d="M{rx - 10},{rcy}h5M{rx + 5},{rcy}h5M{rx},{rcy - 10}v5M{rx},{rcy + 5}v5" stroke="{color}" stroke-width="1.2"/>'
                f'<circle cx="{rx}" cy="{rcy}" r="2.6" fill="{esc(repo.language_color)}"/></g>'
                f'<text x="{cols["name"]}" y="{ry}" class="m t" font-size="12.5" font-weight="700">{esc(fit(repo.name, 196, 12.5))}</text>'
                + "".join(
                    f'<rect x="{cols["bar"] + c * 13}" y="{ry - 8}" width="10" height="6" '
                    + (f'fill="{color}"/>' if c < filled else f'fill="{DIM}" fill-opacity=".3"/>')
                    for c in range(cells)
                )
                + f'<text x="{cols["stars"]}" y="{ry}" text-anchor="end" class="m t" font-size="12" font-weight="700">'
                f'{esc(fmt_compact(repo.stars))}</text>'
                f'<text x="{cols["forks"]}" y="{ry}" text-anchor="end" class="m dim" font-size="12">{esc(fmt_compact(repo.forks))}</text>'
                f'<text x="{cols["cls"]}" y="{ry}" class="m" font-size="10.5" fill="{"#94A3B8" if lang else DIM}">'
                f'{esc(fit(lang.upper(), x + w - 20 - cols["cls"], 10.5)) if lang else "UNKNOWN"}</text></g>'
            )
        return "".join(out)

    def _arsenal(self, stats: UserStats, x: float, y: float, w: float, h: float) -> str:
        out = [_panel(x, y, w, h, "ARSENAL // STACK")]
        if not stats.languages:
            out.append(f'<text x="{x + 20}" y="{y + 44}" class="m dim" font-size="12">NO WEAPONS ONLINE</text>')
        cells = int((w - 92) / 14)
        for i, lang in enumerate(stats.languages[:5]):
            ry = y + 36 + i * 31
            filled = segments(lang.percentage, cells)
            out.append(
                f'<polygon points="{chamfer_points(x + 16, ry - 12, 10, 16, 3)}" fill="{esc(lang.color)}"/>'
                f'<text x="{x + 34}" y="{ry}" class="m t" font-size="12" font-weight="700">{esc(fit(lang.name.upper(), 190, 12))}</text>'
                f'<text x="{x + w - 16}" y="{ry}" text-anchor="end" class="m c" font-size="11">{lang.percentage:.1f}%</text>'
            )
            for cell in range(cells):
                cell_x = x + 34 + cell * 14
                if cell < filled:
                    out.append(f'<rect class="charge" style="animation-delay:{0.2 + i * 0.1 + cell * 0.03:.2f}s" x="{cell_x}" '
                               f'y="{ry + 6}" width="11" height="5" fill="{CYAN}"/>')
                else:
                    out.append(f'<rect x="{cell_x}" y="{ry + 6}" width="11" height="5" fill="{DIM}" fill-opacity=".3"/>')
        return "".join(out)

    def _activity(self, stats: UserStats, opts: RenderOptions, x: float, y: float, w: float, h: float) -> str:
        """12-week sensor sweep (heatmap) plus streak readouts and a weekday histogram."""
        out = [_panel(x, y, w, h, "SENSOR SWEEP // 12 WEEKS")]
        activity = stats.recent_activity
        gx, gy, cell, gap = x + 34, y + 30, 11, 3
        if not activity:
            out.append(f'<text x="{x + 20}" y="{y + 44}" class="m dim" font-size="12">NO SENSOR DATA</text>')
        else:
            try:
                end = date.fromisoformat(stats.recent_activity_end) if stats.recent_activity_end else date.today()
            except ValueError:
                end = date.today()
            start = end - timedelta(days=len(activity) - 1)
            first_monday = start - timedelta(days=start.weekday())
            peak = max(activity) or 1
            for row in (0, 2, 4, 6):
                out.append(f'<text x="{x + 16}" y="{gy + row * (cell + gap) + 9}" class="m dim" font-size="8">{WEEKDAYS[row][0]}</text>')
            for i, count in enumerate(activity):
                day = start + timedelta(days=i)
                col = (day - first_monday).days // 7
                level = 0 if count == 0 else min(4, 1 + int(3 * count / peak))
                out.append(f'<rect x="{gx + col * (cell + gap)}" y="{gy + day.weekday() * (cell + gap)}" '
                           f'width="{cell}" height="{cell}" fill="{HEAT[level]}"/>')
            active = sum(1 for d in activity if d > 0)
            ly = gy + 7 * (cell + gap) + 18
            out.append(
                f'<text x="{gx}" y="{ly}" class="m dim" font-size="9">LOW</text>'
                + "".join(f'<rect x="{gx + 26 + k * 13}" y="{ly - 8}" width="10" height="8" fill="{HEAT[k]}"/>' for k in range(5))
                + f'<text x="{gx + 94}" y="{ly}" class="m dim" font-size="9">HIGH</text>'
                f'<text x="{gx + 186}" y="{ly}" text-anchor="end" class="m c" font-size="9">{active}/{len(activity)} D</text>'
            )
        # readouts
        rx = x + w - 140
        totals = stats.weekday_totals
        peak_day = max(range(7), key=lambda d: totals[d]) if any(totals) else None
        readouts = []
        if opts.show("streak"):
            readouts += [("LONGEST BURN", f"{stats.longest_streak_days} D"), ("CURRENT BURN", f"{stats.streak_days} D")]
        readouts += [("SORTIES / YR", fmt_int(stats.contributions_last_year)),
                     ("PEAK CYCLE", WEEKDAYS[peak_day] if peak_day is not None else "---")]
        for i, (label, value) in enumerate(readouts):
            ry = y + 38 + i * 22
            out.append(
                f'<text x="{rx}" y="{ry}" class="m dim" font-size="10">{label}</text>'
                f'<text x="{rx + 124}" y="{ry}" text-anchor="end" class="m t" font-size="12" font-weight="700">{esc(value)}</text>'
            )
        # weekday histogram
        if peak_day is not None:
            base, max_h, slot = y + h - 22, 34, 124 / 7
            top = totals[peak_day]
            for d, total in enumerate(totals):
                bx = rx + d * slot + 2
                bh = max(1.5, max_h * total / top)
                color = ORANGE if d == peak_day else CYAN
                out.append(
                    f'<rect x="{bx:.1f}" y="{base - max_h}" width="{slot - 4:.1f}" height="{max_h}" fill="{DIM}" fill-opacity=".15"/>'
                    f'<rect class="rise" style="animation-delay:{0.3 + d * 0.05:.2f}s" x="{bx:.1f}" y="{base - bh:.1f}" '
                    f'width="{slot - 4:.1f}" height="{bh:.1f}" fill="{color}" fill-opacity="{1 if d == peak_day else 0.65}"/>'
                    f'<text x="{bx + (slot - 4) / 2:.1f}" y="{base + 11}" text-anchor="middle" class="m {"o" if d == peak_day else "dim"}" '
                    f'font-size="8">{WEEKDAYS[d][0]}</text>'
                )
        return "".join(out)

    def _render_full(self, stats: UserStats, opts: RenderOptions) -> str:
        w = self.width
        show_targets = opts.show("top_repos")
        h = self.full_height - (0 if show_targets else self.targets_height)
        parts = [DEFS, _visor(w, h, "scanf")]
        parts += self._header(stats, opts, full=True)

        parts.append(self._defense(stats, opts, 30, 108, 380, 150))
        parts.append(self._telemetry(stats, opts, 428, 108, 342, 150))
        y = 280
        if show_targets:
            parts.append(self._targets(stats, 30, y, 740, 318))
            y += self.targets_height
        bottom = []
        if opts.show("languages"):
            bottom.append("languages")
        if opts.show("activity"):
            bottom.append("activity")
        if bottom == ["languages", "activity"]:
            parts.append(self._arsenal(stats, 30, y, 330, 196))
            parts.append(self._activity(stats, opts, 378, y, 392, 196))
        elif bottom == ["languages"]:
            parts.append(self._arsenal(stats, 30, y, 740, 196))
        elif bottom == ["activity"]:
            parts.append(self._activity(stats, opts, 30, y, 740, 196))
        else:
            h -= 214
            parts[1] = _visor(w, h, "scanf")
        return svg_document(w, h, "".join(parts), style=STYLE, title=f"GitHub stats of @{stats.username}",
                            desc=f"{stats.display_name}: top {len(stats.top_repos[:10])} repositories, "
                                 f"{stats.total_commits} commits, {stats.total_stars} stars")

    # ------------------------------------------------------------------ API

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        if opts.layout == "full":
            return self._render_full(stats, opts)
        return self._render_compact(stats, opts)

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        w, h = self.width, 200
        body = (
            DEFS + _visor(w, h)
            + f'<text x="{w / 2}" y="66" text-anchor="middle" class="m o ping" font-size="12" font-weight="700" letter-spacing="3">⚠ ALERT</text>'
            + f'<text x="{w / 2}" y="104" text-anchor="middle" class="s t" font-size="28" font-weight="600">{esc(truncate(title, 36))}</text>'
            + f'<text x="{w / 2}" y="136" text-anchor="middle" class="m c" font-size="13">{esc(truncate(detail, 80))}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        w, h = 560, 64
        text = f"CONTATO DETECTADO // ORIGEM: {truncate(label, 28)}"
        body = (
            DEFS
            + f'<polygon points="{chamfer_points(2, 2, w - 4, h - 4, 12)}" fill="{BG}" stroke="{CYAN}" stroke-width="2"/>'
            + f'<circle cx="32" cy="32" r="12" fill="none" stroke="{CYAN}"/><circle cx="32" cy="32" r="5" fill="none" stroke="{CYAN}" stroke-opacity=".5"/>'
            + f'<circle class="ping" cx="36" cy="28" r="3" fill="{ORANGE}"/>'
            + f'<text x="56" y="37" class="m t" font-size="13" font-weight="700">{esc(text)}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=text)
