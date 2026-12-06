"""AI news card: the top headlines from brunokobi.tech/news drawn in the style of each theme.

A README image links as a whole, so the card points to the news page; the headlines are text only.
Everything that comes from the feed goes through ``esc()`` and is truncated to fit.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone

from ..news_service import NewsFeed, NewsItem
from .base import MONO, RenderOptions, esc, svg_document, truncate
from .contacts import BadgeStyle, _outline, style_for

W = 800
PAD = 26
HEAD = 70
ROW = 52
FOOT = 38

ROMAN = ("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X")
ORDINAL = ("1ST", "2ND", "3RD", "4TH", "5TH", "6TH", "7TH", "8TH", "9TH", "10TH")


@dataclass(frozen=True)
class Skin:
    title: str
    marker: Callable[[int, NewsItem], str]
    deco: Callable[[int, BadgeStyle], str] = lambda h, st: ""
    chip_shape: str = "rounded"  # rounded | pill | square
    show_score: bool = False
    cursor: bool = False


def _gradient_bar(h: int, st: BadgeStyle) -> str:
    return ('<defs><linearGradient id="nb" x1="0" x2="1"><stop offset="0" stop-color="#FF2A85"/>'
            '<stop offset=".5" stop-color="#B026FF"/><stop offset="1" stop-color="#00F5D4"/></linearGradient></defs>'
            f'<rect x="{PAD}" y="{HEAD - 3}" width="{W - 2 * PAD}" height="3" fill="url(#nb)"/>')


def _ornaments(h: int, st: BadgeStyle) -> str:
    inner = f'<rect x="7" y="7" width="{W - 14}" height="{h - 14}" rx="5" fill="none" stroke="{st.border}" stroke-opacity=".45"/>'
    gems = "".join(
        f'<path d="M{x} {y - 6} L{x + 6} {y} L{x} {y + 6} L{x - 6} {y}z" fill="{st.border}"/>'
        for x, y in ((7, 7), (W - 7, 7), (7, h - 7), (W - 7, h - 7))
    )
    return inner + gems


def _brackets(h: int, st: BadgeStyle) -> str:
    c = st.border
    marks = "".join(
        f'<path d="{d}" fill="none" stroke="{c}" stroke-width="2"/>'
        for d in (f"M12 30V12H30", f"M{W - 30} 12H{W - 12}V30", f"M12 {h - 30}V{h - 12}H30", f"M{W - 30} {h - 12}H{W - 12}V{h - 30}")
    )
    sweep = (f'<rect class="sweep" x="2" y="{HEAD}" width="{W - 4}" height="2" fill="{c}" opacity=".35"/>')
    return marks + sweep


def _scanlines(h: int, st: BadgeStyle) -> str:
    return ('<defs><pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">'
            '<rect width="4" height="1" fill="#00FF41" opacity=".05"/></pattern></defs>'
            f'<rect x="2" y="2" width="{W - 4}" height="{h - 4}" fill="url(#scan)"/>')


def _pitch(h: int, st: BadgeStyle) -> str:
    stripes = "".join(
        f'<rect x="{2 + i * 80}" y="2" width="40" height="{HEAD - 4}" fill="#FFFFFF" opacity=".03"/>' for i in range(10)
    )
    return (stripes + f'<rect x="{W - PAD - 92}" y="22" width="92" height="22" rx="3" fill="#DC2626"/>'
            f'<text x="{W - PAD - 46}" y="37" text-anchor="middle" font-family="{esc(st.font)}" font-size="11" '
            'font-weight="800" fill="#FFFFFF" letter-spacing="1.5">AO VIVO</text>')


def _app_bar(h: int, st: BadgeStyle) -> str:
    return f'<rect x="1" y="1" width="{W - 2}" height="5" rx="2" fill="{st.accent}"/>'


def _initial(i: int, item: NewsItem) -> str:
    return (item.source.strip()[:1] or "?").upper()


SKINS: dict[str, Skin] = {
    "matrix_8bit": Skin("> tail -f ai_news.log", lambda i, it: f"[{i + 1:02d}]", _scanlines, "square", cursor=True),
    "neon_sunset": Skin("AI NEWS // LIVE", lambda i, it: f"{i + 1:02d}", _gradient_bar, "pill"),
    "rpg": Skin("Pregão da Guilda · Notícias do Reino", lambda i, it: ROMAN[i], _ornaments),
    "arcade": Skin("AI NEWS HIGH SCORES", lambda i, it: ORDINAL[i], chip_shape="square", show_score=True),
    "scifi_hud": Skin("INCOMING TRANSMISSIONS", lambda i, it: f"TX{i + 1:02d}", _brackets, "square"),
    "tcg_card": Skin("Grimório de Notícias", lambda i, it: f"#{i + 1:02d}", _ornaments, show_score=True),
    "football_manager": Skin("BREAKING NEWS", lambda i, it: str(i + 1), _pitch),
    "fluent": Skin("Feed de notícias de IA", _initial, _app_bar),
    "material": Skin("Notícias de IA", _initial, chip_shape="pill"),
}

# level -> (dark color, light color)
LEVELS = {"URGENTE": ("#FF4D4D", "#C42B1C"), "DESTAQUE": ("#FFB020", "#9A5B00")}
TCG_RARITY = {"URGENTE": "LENDÁRIA", "DESTAQUE": "ÉPICA", "RELEVANTE": "RARA"}
AVATAR_COLORS = ("#0F6CBD", "#C239B3", "#13A10E", "#CA5010", "#8764B8", "#038387", "#D13438", "#4F6BED")


def _ago(date: datetime | None, now: datetime) -> str:
    if date is None:
        return ""
    if date.tzinfo is None:
        date = date.replace(tzinfo=timezone.utc)
    minutes = max(0, int((now - date).total_seconds() // 60))
    if minutes < 2:
        return "agora"
    if minutes < 60:
        return f"há {minutes} min"
    if minutes < 48 * 60:
        return f"há {minutes // 60} h"
    return f"há {minutes // 1440} d"


def _char_width(st: BadgeStyle, size: float) -> float:
    return size * (0.61 if st.font == MONO else 0.54)


def _chip(x: float, y: float, label: str, color: str, st: BadgeStyle, shape: str) -> tuple[str, float]:
    size = 9.5
    w = len(label) * (size * (0.66 if st.font == MONO else 0.72) + 0.6) + 14
    rx = {"pill": 9, "square": 0}.get(shape, 4)
    return (f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="18" rx="{rx}" fill="{color}" fill-opacity=".16" stroke="{color}"/>'
            f'<text x="{x + w / 2:.1f}" y="{y + 12.5}" text-anchor="middle" font-family="{esc(st.font)}" font-size="{size}" '
            f'font-weight="800" fill="{color}" letter-spacing=".6">{esc(label)}</text>', w)


def _marker(theme_id: str, skin: Skin, i: int, item: NewsItem, y: float, st: BadgeStyle, light: bool) -> str:
    text = skin.marker(i, item)
    font = esc(st.font)
    if theme_id in ("fluent", "material"):
        color = AVATAR_COLORS[sum(map(ord, item.source)) % len(AVATAR_COLORS)]
        if theme_id == "material":
            shape = f'<circle cx="{PAD + 15}" cy="{y + 26}" r="15" fill="{color}"/>'
        else:
            shape = f'<rect x="{PAD}" y="{y + 11}" width="30" height="30" rx="15" fill="{color}"/>'
        unread = ""
        if theme_id == "fluent" and item.level in LEVELS:
            unread = f'<rect x="{PAD - 14}" y="{y + 10}" width="3" height="32" rx="1.5" fill="{st.accent}"/>'
        return (unread + shape + f'<text x="{PAD + 15}" y="{y + 31}" text-anchor="middle" font-family="{font}" '
                f'font-size="13" font-weight="700" fill="#FFFFFF">{esc(text)}</text>')
    if theme_id == "football_manager":
        return (f'<path d="M{PAD + 6} {y + 12}h18l6 5-3 5h-3v19h-18v-19h-3l-3-5z" fill="{st.border}"/>'
                f'<text x="{PAD + 15}" y="{y + 36}" text-anchor="middle" font-family="{font}" font-size="12" '
                f'font-weight="800" fill="{st.bg}">{esc(text)}</text>')
    color = st.sub if theme_id in ("neon_sunset", "arcade", "scifi_hud") else st.accent
    if theme_id == "neon_sunset":
        color = "#FF2A85"
    return (f'<text x="{PAD}" y="{y + 31}" font-family="{font}" font-size="13" font-weight="800" '
            f'fill="{color}">{esc(text)}</text>')


def _frame(theme_id: str, st: BadgeStyle, skin: Skin, h: int, title: str, subtitle: str) -> list[str]:
    font = esc(st.font)
    shape = "rounded" if st.shape == "pill" else st.shape  # a pill this tall would turn into an ellipse
    if shape == "rounded" and st.shape == "pill":
        outline = f'<rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="18" fill="{st.bg}" stroke="{st.border}" stroke-width="1.5"/>'
    else:
        outline = _outline(shape, W, h, st)
    parts = [outline, skin.deco(h, st)]
    title_color = st.text if theme_id in ("fluent", "material", "rpg", "tcg_card") else st.accent
    if theme_id == "neon_sunset":
        title_color = "#FFFFFF"
    letter = ' letter-spacing="1.5"' if st.upper else ""
    parts.append(f'<text x="{PAD}" y="36" font-family="{font}" font-size="19" font-weight="800" fill="{title_color}"{letter}>'
                 f'{esc(title)}</text>')
    if skin.cursor:
        cx = PAD + len(title) * (_char_width(st, 19) + (1.5 if st.upper else 0)) + 6
        parts.append(f'<rect class="blink" x="{cx:.1f}" y="21" width="10" height="18" fill="{st.accent}"/>')
    parts.append(f'<text x="{PAD}" y="56" font-family="{font}" font-size="11.5" fill="{st.sub}">{esc(subtitle)}</text>')
    if theme_id != "football_manager":
        live_x = W - PAD - 70
        parts.append(f'<circle class="pulse" cx="{live_x}" cy="33" r="5" fill="{LEVELS["URGENTE"][0]}"/>'
                     f'<text x="{live_x + 12}" y="37" font-family="{font}" font-size="11" font-weight="800" '
                     f'fill="{st.sub}" letter-spacing="1">AO VIVO</text>')
    if theme_id not in ("neon_sunset",):
        parts.append(f'<line x1="{PAD}" y1="{HEAD - 2}" x2="{W - PAD}" y2="{HEAD - 2}" stroke="{st.border}" stroke-opacity=".6"/>')
    return parts


STYLE = (
    "@keyframes in{from{opacity:0}to{opacity:1}}.row{animation:in .5s ease-out both}"
    "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}.blink{animation:blink 1s steps(1) infinite}"
    "@keyframes pulse{0%,100%{opacity:1}50%{opacity:.25}}.pulse{animation:pulse 1.6s ease-in-out infinite}"
    "@keyframes sweep{from{transform:translateY(0)}to{transform:translateY(var(--sweep,300px))}}"
    ".sweep{animation:sweep 4s linear infinite}"
)


def render_news(feed: NewsFeed, theme_id: str, opts: RenderOptions, limit: int = 5,
                now: datetime | None = None) -> str:
    st = style_for(theme_id, opts.mode)
    skin = SKINS.get(theme_id, SKINS["arcade"])
    light = opts.mode == "light" and (theme_id, "light") in {("fluent", "light"), ("material", "light")}
    now = now or datetime.now(timezone.utc)
    items = feed.items[: max(1, min(limit, 10))]
    h = HEAD + len(items) * ROW + FOOT + 6
    updated = _ago(feed.generated_at, now)
    subtitle = f"Top {len(items)} da semana em IA" + (f" · atualizado {updated}" if updated else "")
    parts = _frame(theme_id, st, skin, h, opts.custom_title or skin.title, subtitle)
    font = esc(st.font)
    t_size = 13 if st.font == MONO else 14
    for i, item in enumerate(items):
        y = HEAD + i * ROW
        row = [_marker(theme_id, skin, i, item, y, st, light)]
        x = PAD + 50
        if item.level in LEVELS:
            label = TCG_RARITY.get(item.level, item.level) if theme_id == "tcg_card" else item.level
            chip, cw = _chip(x, y + 9, label, LEVELS[item.level][1 if light else 0], st, skin.chip_shape)
            row.append(chip)
            title_x = x + cw + 9
        else:
            title_x = x
        right = W - PAD - (64 if skin.show_score else 0)
        chars = int((right - title_x) / _char_width(st, t_size))
        title = item.title.upper() if theme_id == "arcade" else item.title
        row.append(f'<text x="{title_x:.1f}" y="{y + 23}" font-family="{font}" font-size="{t_size}" font-weight="600" '
                   f'fill="{st.text}">{esc(truncate(title, chars))}</text>')
        meta = " · ".join(p for p in (item.source, _ago(item.date, now), item.category or "") if p)
        row.append(f'<text x="{x}" y="{y + 42}" font-family="{font}" font-size="11.5" fill="{st.sub}">'
                   f'{esc(truncate(meta, 90))}</text>')
        if skin.show_score:
            label = f"{int(item.score)} PTS" if theme_id == "arcade" else f"{int(item.score)} ✦"
            row.append(f'<text x="{W - PAD}" y="{y + 23}" text-anchor="end" font-family="{font}" font-size="13" '
                       f'font-weight="800" fill="{st.accent}">{esc(label)}</text>')
        if i < len(items) - 1:
            row.append(f'<line x1="{x}" y1="{y + ROW}" x2="{W - PAD}" y2="{y + ROW}" stroke="{st.border}" '
                       'stroke-opacity=".22" stroke-dasharray="3 4"/>')
        parts.append(f'<g class="row" style="animation-delay:{i * 0.12:.2f}s">{"".join(row)}</g>')
    fy = h - 16
    parts.append(f'<text x="{PAD}" y="{fy}" font-family="{font}" font-size="11" fill="{st.sub}">'
                 'Fonte: brunokobi.tech/news · 54 feeds, sem tradução</text>'
                 f'<text x="{W - PAD}" y="{fy}" text-anchor="end" font-family="{font}" font-size="11" font-weight="700" '
                 f'fill="{st.accent}">Clique para ler →</text>')
    style = STYLE.replace("var(--sweep,300px)", f"{h - HEAD - 6}px")
    return svg_document(W, h, "".join(parts), style=style, title=opts.custom_title or skin.title,
                        desc="; ".join(truncate(i.title, 80) for i in items))


def render_news_error(theme_id: str, opts: RenderOptions, detail: str = "As notícias voltam em alguns minutos") -> str:
    st = style_for(theme_id, opts.mode)
    skin = SKINS.get(theme_id, SKINS["arcade"])
    h = HEAD + 70 + FOOT
    parts = _frame(theme_id, st, skin, h, opts.custom_title or skin.title, "Feed temporariamente indisponível")
    font = esc(st.font)
    parts.append(f'<text x="{W / 2}" y="{HEAD + 42}" text-anchor="middle" font-family="{font}" font-size="14" '
                 f'font-weight="600" fill="{st.text}">{esc(truncate(detail, 80))}</text>')
    return svg_document(W, h, "".join(parts), style=STYLE.replace("var(--sweep,300px)", "60px"),
                        title="Notícias indisponíveis")
