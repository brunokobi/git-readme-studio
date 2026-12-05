from datetime import datetime, timezone

from ..models import UserStats
from .base import (
    MONO, SANS, RenderOptions, Theme, chamfer_points, esc, fmt_compact, fmt_int, segments, svg_document, truncate,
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
)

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


def _visor(width: int, height: int) -> str:
    return (
        f'<polygon points="{chamfer_points(2, 2, width - 4, height - 4, 26)}" fill="{BG}" stroke="{CYAN}" stroke-width="2"/>'
        f'<polygon points="{chamfer_points(2, 2, width - 4, height - 4, 26)}" fill="url(#grid)"/>'
        f'<polygon points="{chamfer_points(12, 12, width - 24, height - 24, 20)}" fill="none" stroke="{CYAN}" stroke-opacity=".25"/>'
        f'<clipPath id="vz"><polygon points="{chamfer_points(2, 2, width - 4, height - 4, 26)}"/></clipPath>'
        f'<g clip-path="url(#vz)"><rect class="scan" x="0" y="-40" width="{width}" height="40" fill="url(#beam)"/></g>'
    )


def _panel(x: float, y: float, w: float, h: float, title: str) -> str:
    return (
        f'<polygon points="{chamfer_points(x, y, w, h, 10)}" fill="{CYAN}" fill-opacity=".04" stroke="{CYAN}" stroke-opacity=".45"/>'
        f'<rect x="{x + 14}" y="{y - 7}" width="{len(title) * 7 + 12}" height="14" fill="{BG}"/>'
        f'<text x="{x + 20}" y="{y + 4}" class="m c" font-size="10" font-weight="700" letter-spacing="1.5">{title}</text>'
    )


def _gauge(cx: float, cy: float, r: float, pct: float, color: str, label: str, value: str, delay: float) -> str:
    """270-degree gauge. With pathLength=100 and a 200 gap, dashoffset 75 hides any dash <= 75,
    so one shared keyframe grows every value."""
    filled = 75 * max(0.0, min(1.0, pct))
    common = f'cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke-width="7" pathLength="100" transform="rotate(135 {cx} {cy})"'
    return (
        f'<circle {common} stroke="{DIM}" stroke-opacity=".35" stroke-dasharray="75 100"/>'
        f'<circle class="gauge" style="animation-delay:{delay:.2f}s" {common} stroke="{color}" '
        f'stroke-dasharray="{filled:.2f} 200" filter="url(#glow)"/>'
        f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" class="m t" font-size="20" font-weight="700">{value}</text>'
        f'<text x="{cx}" y="{cy + 20}" text-anchor="middle" class="m dim" font-size="9">INTEGRITY</text>'
        f'<text x="{cx}" y="{cy + r + 14}" text-anchor="middle" class="m" font-size="10" font-weight="700" letter-spacing="1.5" fill="{color}">{label}</text>'
    )


class SciFiHudTheme(Theme):
    id = "scifi_hud"
    name = "Sci-Fi Tactical HUD"
    group = "games"
    description = "Visor tático de cockpit: escudo e casco em gauges, arsenal de linguagens, telemetria e alvos prioritários."

    width = 800
    height = 440

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        w, h = self.width, self.height
        parts = [DEFS, _visor(w, h)]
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
            f'<text x="{name_x}" y="72" class="s t" font-size="24" font-weight="600" letter-spacing=".5">{esc(truncate(stats.display_name, 30))}</text>'
            f'<text x="{w - 40}" y="44" text-anchor="end" class="m o" font-size="11" font-weight="700">{stardate_text}</text>'
            f'<text x="{w - 40}" y="64" text-anchor="end" class="m dim" font-size="11">SECTOR: {esc(truncate(stats.location or "UNKNOWN", 24).upper())}</text>'
            f'<circle class="ping" cx="{w - 40}" cy="78" r="4" fill="{ORANGE}"/>'
        )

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
