from datetime import datetime, timezone

from ..models import UserStats
from .base import (
    SANS, RenderOptions, Theme, archetype, esc, fmt_compact, log_score, polar, svg_document, truncate,
)

PITCH = "#0B1F14"
STRIPE = "#0E2619"
LINE = "rgba(255,255,255,.15)"
GREEN = "#22C55E"
GOLD = "#EAB308"
INK = "#F8FAFC"
DIM = "#86A893"

POSITIONS = {
    "data": "CAM", "frontend": "LW", "backend": "CB", "systems": "CDM",
    "enterprise": "CM", "devops": "GK", "mobile": "RW", "general": "ST",
}

STYLE = (
    f".s{{font-family:{SANS}}}.ink{{fill:{INK}}}.dim{{fill:{DIM}}}.gr{{fill:{GREEN}}}.gd{{fill:{GOLD}}}"
    ".radar{transform-box:fill-box;transform-origin:center;animation:radar 1.1s ease-out both}"
    "@keyframes radar{from{transform:scale(0);opacity:0}to{transform:scale(1);opacity:1}}"
    ".live{animation:live 1.4s ease-in-out infinite}@keyframes live{50%{opacity:.25}}"
)


def attributes(stats: UserStats) -> list[tuple[str, float]]:
    """Six 0..1 scores in radar order."""
    tec = min(1.0, len(stats.languages) / 5) * 0.6 + log_score(stats.total_code_bytes, 5_000_000) * 0.4
    return [
        ("COD", log_score(stats.total_commits, 5000)),
        ("STA", log_score(stats.streak_days, 100)),
        ("TEC", tec),
        ("POP", log_score(stats.total_stars + stats.followers, 2000)),
        ("COL", log_score(stats.total_prs, 500)),
        ("EXP", min(1.0, stats.account_age_years / 12)),
    ]


def rating(norm: float) -> int:
    return round(30 + 69 * norm)


def overall(attrs: list[tuple[str, float]]) -> int:
    avg = sum(v for _, v in attrs) / len(attrs)
    return max(60, min(99, round(60 + 39 * avg)))


def _pitch(width: int, height: int) -> str:
    stripes = "".join(f'<rect x="{x}" y="0" width="50" height="{height}" fill="{STRIPE}"/>' for x in range(0, width, 100))
    lines = (
        f'<g fill="none" stroke="{LINE}" stroke-width="1.5">'
        f'<rect x="14" y="14" width="{width - 28}" height="{height - 28}"/>'
        f'<line x1="{width / 2}" y1="14" x2="{width / 2}" y2="{height - 14}"/>'
        f'<circle cx="{width / 2}" cy="{height / 2}" r="58"/>'
        f'<rect x="14" y="{height / 2 - 90}" width="90" height="180"/>'
        f'<rect x="{width - 104}" y="{height / 2 - 90}" width="90" height="180"/></g>'
    )
    return f'<rect width="{width}" height="{height}" rx="14" fill="{PITCH}"/>{stripes}{lines}'


class FootballManagerTheme(Theme):
    id = "football_manager"
    name = "Tactical Scout"
    group = "games"
    description = "Relatório de olheiro: card de jogador com OVR, radar hexagonal de atributos e campo tático com os repositórios."

    width = 800
    height = 440

    def _player_card(self, stats: UserStats, opts: RenderOptions, attrs: list[tuple[str, float]], ovr: int) -> str:
        x, y, w, h = 30, 30, 200, 380
        top = GOLD if ovr >= 80 else "#CBD5E1"
        shield = f"{x},{y} {x + w},{y} {x + w},{y + h - 50} {x + w / 2},{y + h} {x},{y + h - 50}"
        out = [
            '<defs><linearGradient id="badge" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{top}" stop-opacity=".35"/><stop offset="1" stop-color="{PITCH}" stop-opacity=".95"/></linearGradient></defs>',
            f'<polygon points="{shield}" fill="url(#badge)" stroke="{top}" stroke-width="2.5"/>',
            f'<text x="{x + 20}" y="{y + 56}" class="s ink" font-size="44" font-weight="800">{ovr}</text>',
            f'<text x="{x + 22}" y="{y + 78}" class="s" font-size="15" font-weight="700" fill="{top}">{POSITIONS[archetype(stats)]}</text>',
            f'<text x="{x + 22}" y="{y + 98}" class="s dim" font-size="10" letter-spacing="1">OVR</text>',
        ]
        if opts.show("avatar") and stats.avatar_b64:
            out.append(
                f'<clipPath id="av"><circle cx="{x + 138}" cy="{y + 70}" r="44"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="{x + 94}" y="{y + 26}" width="88" height="88" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>'
                f'<circle cx="{x + 138}" cy="{y + 70}" r="45" fill="none" stroke="{top}" stroke-width="2"/>'
            )
        name = truncate(stats.display_name.upper(), 22)
        name_size = 17 if len(name) <= 13 else 14 if len(name) <= 17 else 12
        out.append(
            f'<text x="{x + w / 2}" y="{y + 150}" text-anchor="middle" class="s ink" font-size="{name_size}" font-weight="800">'
            f'{esc(name)}</text>'
            f'<line x1="{x + 24}" y1="{y + 164}" x2="{x + w - 24}" y2="{y + 164}" stroke="{top}" stroke-opacity=".5"/>'
        )
        for i, (code, norm) in enumerate(attrs):
            col, row = i % 2, i // 2
            ax, ay = x + 34 + col * 76, y + 194 + row * 34
            out.append(
                f'<text x="{ax + 30}" y="{ay}" text-anchor="end" class="s ink" font-size="20" font-weight="800">{rating(norm)}</text>'
                f'<text x="{ax + 36}" y="{ay}" class="s dim" font-size="12" font-weight="700">{code}</text>'
            )
        out.append(
            f'<text x="{x + w / 2}" y="{y + 312}" text-anchor="middle" class="s dim" font-size="10">'
            f'{esc(truncate(stats.location or "Free agent", 26))}</text>'
        )
        return "".join(out)

    def _radar(self, attrs: list[tuple[str, float]]) -> str:
        cx, cy, r = 392, 236, 112
        n = len(attrs)
        out = []
        for level in (1 / 3, 2 / 3, 1):
            pts = " ".join(f"{px:.1f},{py:.1f}" for px, py in (polar(cx, cy, r * level, i * 360 / n) for i in range(n)))
            out.append(f'<polygon points="{pts}" fill="{"#000" if level == 1 else "none"}" fill-opacity=".25" stroke="{LINE}"/>')
        for i in range(n):
            px, py = polar(cx, cy, r, i * 360 / n)
            out.append(f'<line x1="{cx}" y1="{cy}" x2="{px:.1f}" y2="{py:.1f}" stroke="{LINE}"/>')
        values = " ".join(
            f"{px:.1f},{py:.1f}" for px, py in (polar(cx, cy, r * max(0.06, v), i * 360 / n) for i, (_, v) in enumerate(attrs))
        )
        out.append(f'<polygon class="radar" points="{values}" fill="{GREEN}" fill-opacity=".32" stroke="{GREEN}" stroke-width="2"/>')
        for i, (code, norm) in enumerate(attrs):
            vx, vy = polar(cx, cy, r * max(0.06, norm), i * 360 / n)
            lx, ly = polar(cx, cy, r + 22, i * 360 / n)
            out.append(
                f'<circle cx="{vx:.1f}" cy="{vy:.1f}" r="3.5" fill="{INK}"/>'
                f'<text x="{lx:.1f}" y="{ly - 2:.1f}" text-anchor="middle" class="s dim" font-size="10" font-weight="700">{code}</text>'
                f'<text x="{lx:.1f}" y="{ly + 12:.1f}" text-anchor="middle" class="s gd" font-size="12" font-weight="800">{rating(norm)}</text>'
            )
        return "".join(out)

    def _tactics(self, stats: UserStats, opts: RenderOptions) -> str:
        x, y, w, h = 566, 64, 204, 300
        out = [
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#000" fill-opacity=".28" stroke="{LINE}" stroke-width="1.5"/>',
            f'<g fill="none" stroke="{LINE}"><line x1="{x}" y1="{y + h / 2}" x2="{x + w}" y2="{y + h / 2}"/>'
            f'<circle cx="{x + w / 2}" cy="{y + h / 2}" r="28"/>'
            f'<rect x="{x + w / 2 - 50}" y="{y}" width="100" height="44"/><rect x="{x + w / 2 - 50}" y="{y + h - 44}" width="100" height="44"/></g>',
            f'<text x="{x}" y="{y - 10}" class="s dim" font-size="10" font-weight="700" letter-spacing="2">TACTICAL PITCH</text>',
        ]
        if not opts.show("top_repos") or not stats.top_repos:
            out.append(f'<text x="{x + w / 2}" y="{y + h / 2 + 50}" text-anchor="middle" class="s dim" font-size="11">No squad selected</text>')
            return "".join(out)
        spots = [(x + w / 2, y + 74, "ST"), (x + 46, y + 150, "LW"), (x + w - 46, y + 150, "RW")]
        for (px, py, pos), repo in zip(spots, stats.top_repos[:3]):
            out.append(
                f'<circle cx="{px}" cy="{py}" r="15" fill="{esc(repo.language_color)}" stroke="{INK}" stroke-width="2"/>'
                f'<text x="{px}" y="{py + 4}" text-anchor="middle" class="s ink" font-size="10" font-weight="800">{pos}</text>'
                f'<text x="{px}" y="{py + 30}" text-anchor="middle" class="s ink" font-size="10.5" font-weight="700">{esc(truncate(repo.name, 16))}</text>'
                f'<text x="{px}" y="{py + 43}" text-anchor="middle" class="s gd" font-size="10">★ {esc(fmt_compact(repo.stars))}</text>'
            )
        # keeper = the user
        out.append(
            f'<circle cx="{x + w / 2}" cy="{y + h - 26}" r="13" fill="{GOLD}" stroke="{INK}" stroke-width="2"/>'
            f'<text x="{x + w / 2}" y="{y + h - 22}" text-anchor="middle" class="s" font-size="9" font-weight="800" fill="{PITCH}">YOU</text>'
        )
        return "".join(out)

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        w, h = self.width, self.height
        attrs = attributes(stats)
        ovr = overall(attrs)
        season = datetime.now(timezone.utc).year
        parts = [_pitch(w, h), self._player_card(stats, opts, attrs, ovr)]
        parts.append(
            f'<text x="392" y="48" text-anchor="middle" class="s ink" font-size="15" font-weight="800" letter-spacing="2">'
            f'{esc((opts.custom_title or "SCOUT REPORT").upper()[:22])} // @{esc(truncate(stats.username, 18).upper())}</text>'
            f'<circle class="live" cx="306" cy="66" r="4" fill="{GREEN}"/>'
            f'<text x="316" y="70" class="s gr" font-size="10" font-weight="700" letter-spacing="1.5">LIVE · SEASON {season}</text>'
        )
        parts.append(self._radar(attrs))
        parts.append(self._tactics(stats, opts))
        board = [("commits", "GOALS", stats.total_commits), ("prs", "ASSISTS", stats.total_prs),
                 ("stars", "FANS", stats.total_stars), ("repos", "CAPS", stats.public_repos)]
        board = [b for b in board if opts.show(b[0])]
        for i, (_, label, value) in enumerate(board):
            bx = 566 + i * 52
            parts.append(
                f'<text x="{bx}" y="392" class="s ink" font-size="15" font-weight="800">{esc(fmt_compact(value))}</text>'
                f'<text x="{bx}" y="406" class="s dim" font-size="8.5" font-weight="700" letter-spacing="1">{label}</text>'
            )
        return svg_document(w, h, "".join(parts), style=STYLE, title=f"GitHub stats of @{stats.username}",
                            desc=f"OVR {ovr}: {stats.total_commits} commits, {stats.total_stars} stars")

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        w, h = self.width, 200
        body = (
            _pitch(w, h)
            + f'<rect x="{w / 2 - 22}" y="34" width="44" height="58" rx="5" fill="#DC2626" transform="rotate(10 {w / 2} 63)"/>'
            + f'<text x="{w / 2}" y="132" text-anchor="middle" class="s ink" font-size="26" font-weight="800">{esc(truncate(title, 36))}</text>'
            + f'<text x="{w / 2}" y="160" text-anchor="middle" class="s dim" font-size="13">{esc(truncate(detail, 80))}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        w, h = 540, 64
        text = f"Torcedor de {truncate(label, 32)}"
        body = (
            f'<rect width="{w}" height="{h}" rx="12" fill="{PITCH}" stroke="{GREEN}" stroke-opacity=".6" stroke-width="2"/>'
            + f'<circle class="live" cx="28" cy="32" r="6" fill="{GREEN}"/>'
            + f'<text x="46" y="37" class="s gr" font-size="11" font-weight="800" letter-spacing="1.5">LIVE</text>'
            + f'<text x="90" y="38" class="s ink" font-size="15" font-weight="700">{esc(text)}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=text)
