"""Clickable contact badges (LinkedIn, WhatsApp, e-mail...) drawn in the style of each theme.

A README image can only link as a whole, so every contact is its own small SVG; the studio wraps
each one in its own link. Icons are simple generic glyphs, not the brands' logos.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass

from ..i18n import fit, is_wide, pick
from .base import MONO, SANS, esc, svg_document

SERIF = "'Palatino Linotype','Book Antiqua',Palatino,Georgia,serif"
GSANS = "'Google Sans',Roboto,'Segoe UI',Arial,sans-serif"
CUTE = "'Nunito','Quicksand','Varela Round','Trebuchet MS'," + SANS  # same stack as themes/kawaii_pink.py

# kind -> (label, brand-ish color used by the corporate themes)
KINDS: dict[str, tuple[str, str]] = {
    "linkedin": ("LinkedIn", "#0A66C2"),
    "instagram": ("Instagram", "#E4405F"),
    "x": ("X", "#111111"),
    "youtube": ("YouTube", "#FF0000"),
    "portfolio": ("Portfolio", "#7C3AED"),
    "whatsapp": ("WhatsApp", "#25D366"),
    "phone": ("Phone", "#34A853"),
    "email": ("E-mail", "#EA4335"),
    "telegram": ("Telegram", "#26A5E4"),
}

# Platform names that are plain words; brands (LinkedIn, WhatsApp, X...) keep the KINDS label.
TEXT: dict[str, dict[str, str]] = {
    "en": {"portfolio": "Portfolio", "phone": "Phone", "email": "E-mail", "title": "{name}: {value}", "made": "made with"},
    "pt": {"portfolio": "Portfólio", "phone": "Telefone", "email": "E-mail", "title": "{name}: {value}", "made": "feito com"},
    "de": {"portfolio": "Portfolio", "phone": "Telefon", "email": "E-Mail", "title": "{name}: {value}", "made": "erstellt mit"},
    "hi": {"portfolio": "पोर्टफ़ोलियो", "phone": "फ़ोन", "email": "ईमेल", "title": "{name}: {value}", "made": "इससे बनाया गया"},
    "zh": {"portfolio": "作品集", "phone": "电话", "email": "邮箱", "title": "{name}：{value}", "made": "制作工具"},
    "ja": {"portfolio": "ポートフォリオ", "phone": "電話", "email": "メール", "title": "{name}：{value}", "made": "作成ツール"},
}

STUDIO_NAME = "Git README Studio BK"

# letter-spacing breaks Devanagari conjuncts and looks wrong in CJK
SPACED_LANGS = frozenset({"pt", "en", "de"})


def label_for(kind: str, lang: str) -> str:
    return pick(TEXT, lang).get(kind) or KINDS[kind][0]


# 16x16 glyphs; "S" is replaced by the stroke/fill color, "B" by the badge background.
ICONS: dict[str, str] = {
    "linkedin": '<rect x="1" y="1" width="14" height="14" rx="3" fill="S"/>'
                '<rect x="3.6" y="6.4" width="2" height="6" fill="B"/><circle cx="4.6" cy="4.2" r="1.2" fill="B"/>'
                '<path d="M7.4 12.4V6.4h1.9v.9c.4-.7 1.1-1.1 2-1.1 1.5 0 2.2.9 2.2 2.6v3.6h-2V9.1c0-.8-.3-1.2-.9-1.2-.7 0-1.2.5-1.2 1.4v3.1z" fill="B"/>',
    "instagram": '<rect x="1.5" y="1.5" width="13" height="13" rx="4" fill="none" stroke="S" stroke-width="1.6"/>'
                 '<circle cx="8" cy="8" r="3" fill="none" stroke="S" stroke-width="1.6"/><circle cx="11.9" cy="4.1" r="1" fill="S"/>',
    "x": '<path d="M2.5 2h3.2l7.8 12h-3.2zM13.2 2 9.3 6.6M6.7 9.4 2.8 14" fill="none" stroke="S" stroke-width="1.6" stroke-linecap="round"/>',
    "youtube": '<rect x="1" y="3" width="14" height="10" rx="3" fill="S"/><path d="M6.6 5.6v4.8L10.6 8z" fill="B"/>',
    "portfolio": '<circle cx="8" cy="8" r="6.4" fill="none" stroke="S" stroke-width="1.5"/>'
                 '<ellipse cx="8" cy="8" rx="2.7" ry="6.4" fill="none" stroke="S" stroke-width="1.3"/>'
                 '<path d="M1.8 8h12.4" stroke="S" stroke-width="1.3"/>',
    "whatsapp": '<path d="M8 1.6a6.4 6.4 0 0 0-5.5 9.7L1.6 14.4l3.2-.9A6.4 6.4 0 1 0 8 1.6z" fill="none" stroke="S" stroke-width="1.5" stroke-linejoin="round"/>'
                '<path d="M5.9 4.9c.2 0 .4 0 .5.3l.6 1.4c.1.2 0 .4-.1.5l-.4.5c.4.9 1.2 1.6 2.1 2l.5-.5c.1-.1.3-.2.5-.1l1.4.6c.2.1.3.3.3.5 0 .9-.8 1.5-1.6 1.4C7.6 11.2 4.8 8.4 4.6 6.3c0-.7.5-1.4 1.3-1.4z" fill="S"/>',
    "phone": '<path d="M4.2 1.6h2.4l1.2 3.3-1.6 1a7.6 7.6 0 0 0 3.9 3.9l1-1.6 3.3 1.2v2.4c0 .9-.8 1.7-1.7 1.6A11.4 11.4 0 0 1 2.6 3.3c-.1-.9.7-1.7 1.6-1.7z" fill="S"/>',
    "email": '<rect x="1.2" y="3" width="13.6" height="10" rx="1.8" fill="none" stroke="S" stroke-width="1.5"/>'
             '<path d="m1.8 4 6.2 4.8L14.2 4" fill="none" stroke="S" stroke-width="1.5" stroke-linejoin="round"/>',
    "telegram": '<path d="M1.2 7.4 14.6 2 12.4 14 8.3 10.9 6.3 13 6.4 9.6 12.6 4 4.9 8.6z" fill="S"/>',
    # studio: a card with a sparkle, for the "made with" badge
    "studio": '<rect x="1.2" y="3" width="11" height="11" rx="2" fill="none" stroke="S" stroke-width="1.5"/>'
              '<path d="M3.6 11.4h6M3.6 8.8h3.4" stroke="S" stroke-width="1.4" stroke-linecap="round"/>'
              '<path d="M12.6 .8l.9 2.2 2.2.9-2.2.9-.9 2.2-.9-2.2-2.2-.9 2.2-.9z" fill="S"/>',
}


@dataclass(frozen=True)
class BadgeStyle:
    bg: str
    border: str
    text: str
    sub: str
    accent: str  # icon color (game themes); corporate themes use the brand color
    font: str
    shape: str  # rounded | pill | pixel | chamfer | square
    upper: bool = False
    brand_icons: bool = False
    icon_tile: bool = False  # icon drawn on a filled tile


STYLES: dict[tuple[str, str], BadgeStyle] = {
    ("matrix_8bit", "dark"): BadgeStyle("#050505", "#00FF41", "#00FF41", "#008F11", "#00FF41", MONO, "square", upper=True),
    ("neon_sunset", "dark"): BadgeStyle("#1A0B2E", "#FF2A85", "#FFFFFF", "#00F5D4", "#00F5D4", SANS, "pill"),
    ("rpg", "dark"): BadgeStyle("#1B3283", "#F4F7FF", "#FFFFFF", "#EAC45C", "#EAC45C", SERIF, "rounded"),
    ("arcade", "dark"): BadgeStyle("#0B0E2D", "#00E5FF", "#FFD700", "#FF3366", "#FFD700", MONO, "pixel", upper=True),
    ("scifi_hud", "dark"): BadgeStyle("#1C211F", "#5A635C", "#F28C28", "#A99F8A", "#F28C28", MONO, "chamfer", upper=True),
    ("tcg_card", "dark"): BadgeStyle("#12141C", "#F59E0B", "#F1F5F9", "#A855F7", "#F59E0B", SERIF, "rounded"),
    ("anime", "dark"): BadgeStyle("#071A33", "#38BDF8", "#F0F9FF", "#7FA6C9", "#BAE6FD", SANS, "square", upper=True),
    ("football_manager", "dark"): BadgeStyle("#0B1F14", "#22C55E", "#F8FAFC", "#EAB308", "#EAB308", SANS, "rounded", upper=True),
    ("fluent", "light"): BadgeStyle("#FFFFFF", "#E0E0E0", "#242424", "#616161", "#0F6CBD", SANS, "rounded", brand_icons=True, icon_tile=True),
    ("fluent", "dark"): BadgeStyle("#292929", "#3D3D3D", "#FFFFFF", "#ADADAD", "#479EF5", SANS, "rounded", brand_icons=True, icon_tile=True),
    ("material", "light"): BadgeStyle("#FFFFFF", "#DADCE0", "#202124", "#5F6368", "#1A73E8", GSANS, "pill", brand_icons=True),
    ("material", "dark"): BadgeStyle("#303134", "#5F6368", "#E8EAED", "#9AA0A6", "#8AB4F8", GSANS, "pill", brand_icons=True),
    ("kawaii_pink", "light"): BadgeStyle("#FFF0F6", "#FF8FC2", "#7A2950", "#E0427F", "#FF4F98", CUTE, "pill"),
    ("kawaii_pink", "dark"): BadgeStyle("#2E1029", "#FF7DB8", "#FFE3F0", "#F3C567", "#FF7DB8", CUTE, "pill"),
    ("minimal", "light"): BadgeStyle("#FFFFFF", "#E5E7EB", "#111827", "#6B7280", "#1E293B", SANS, "pill"),
    ("minimal", "dark"): BadgeStyle("#0D1117", "#30363D", "#E6EDF3", "#8B949E", "#E6EDF3", SANS, "pill"),
}


def style_for(theme_id: str, mode: str) -> BadgeStyle:
    return STYLES.get((theme_id, mode)) or STYLES.get((theme_id, "dark")) or STYLES[("arcade", "dark")]


def _char_width(ch: str, size: float, mono: bool) -> float:
    if unicodedata.category(ch) == "Mn":
        return 0.0  # combining mark (Devanagari vowel signs, virama...)
    if is_wide(ch):
        return size  # CJK: one em
    if "\u0900" <= ch <= "\u097f":
        return size * 0.62
    if mono:
        return size * 0.61
    if ch in "MWmw@%":
        return size * 0.85
    if ch in "il.,:;|!'1 ":
        return size * 0.3
    return size * 0.56


def _text_width(text: str, size: float, mono: bool) -> float:
    return sum(_char_width(ch, size, mono) for ch in text)


def _outline(shape: str, w: float, h: float, st: BadgeStyle) -> str:
    if shape == "pill":
        return f'<rect x="1" y="1" width="{w - 2:g}" height="{h - 2:g}" rx="{(h - 2) / 2:g}" fill="{st.bg}" stroke="{st.border}" stroke-width="1.5"/>'
    if shape == "square":
        return f'<rect x="1" y="1" width="{w - 2:g}" height="{h - 2:g}" fill="{st.bg}" stroke="{st.border}" stroke-width="1.5"/>'
    if shape == "pixel":
        p = 4
        pts = (f"{p},1 {w - p},1 {w - p},{p} {w - 1},{p} {w - 1},{h - p} {w - p},{h - p} {w - p},{h - 1} "
               f"{p},{h - 1} {p},{h - p} 1,{h - p} 1,{p} {p},{p}")
        return f'<polygon points="{pts}" fill="{st.bg}" stroke="{st.border}" stroke-width="2"/>'
    if shape == "chamfer":
        c = 8
        pts = f"{c},1 {w - 1},1 {w - 1},{h - c} {w - c},{h - 1} 1,{h - 1} 1,{c}"
        return (f'<polygon points="{pts}" fill="{st.bg}" stroke="{st.border}" stroke-width="1.5"/>'
                f'<path d="M{w - 14},4 h10 v3" fill="none" stroke="{st.sub}" stroke-width="1.5"/>')
    return f'<rect x="1" y="1" width="{w - 2:g}" height="{h - 2:g}" rx="8" fill="{st.bg}" stroke="{st.border}" stroke-width="1.5"/>'


def _rpg_window(w: float, h: float, st: BadgeStyle) -> str:
    """rpg badge: blue menu-window gradient over the outline, silver inner line and gold corner studs."""
    rx = (h - 2) / 2 if st.shape == "pill" else 8
    studs = "".join(f'<path d="M{x - 3:g} {y:g}L{x:g} {y - 3:g}L{x + 3:g} {y:g}L{x:g} {y + 3:g}z" fill="#EAC45C" '
                    'stroke="#4A3208" stroke-width=".6"/>'
                    for x, y in ((6, 6), (w - 6, 6), (6, h - 6), (w - 6, h - 6)))
    return ('<defs><linearGradient id="rbw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2D4DA6"/>'
            '<stop offset="1" stop-color="#0E1B55"/></linearGradient></defs>'
            f'<rect x="1" y="1" width="{w - 2:g}" height="{h - 2:g}" rx="{rx:g}" fill="url(#rbw)" stroke="{st.border}" '
            'stroke-width="2"/>'
            f'<rect x="3.5" y="3.5" width="{w - 7:g}" height="{h - 7:g}" rx="{max(2, rx - 2.5):g}" fill="none" '
            'stroke="#C9D3EE" stroke-opacity=".7"/>' + studs)


def render_made_with(theme_id: str, mode: str, lang: str = "pt") -> str:
    """"made with Git README Studio BK" badge in the style of the theme, linked to the studio in the README."""
    from .made_with import render  # the plaque is drawn as an object of the theme

    return render(theme_id, mode, lang, pick(TEXT, lang)["made"], STUDIO_NAME, ICONS["studio"], _text_width, style_for)


def render_badge(kind: str, value: str, theme_id: str, mode: str, lang: str = "pt",
                 name: str | None = None, title: str | None = None) -> str:
    """One contact badge: icon, platform name and the value the person chose to show."""
    brand = KINDS[kind][1] if kind in KINDS else "#2DA44E"
    hover = title
    name = name or label_for(kind, lang)
    st = style_for(theme_id, mode)
    mono = st.font == MONO
    spaced = st.upper and lang in SPACED_LANGS
    title = name.upper() if st.upper else name
    shown = fit(value, 34) if value else ""
    h = 40
    icon_box = 40
    t_size, v_size = (9.5, 12.5) if shown else (13, 0)
    text_w = max(_text_width(title, t_size, mono) * (1.15 if spaced else 1), _text_width(shown, v_size, mono) if shown else 0)
    w = round(icon_box + 8 + text_w + (24 if theme_id == "kawaii_pink" else 16))
    if kind == "studio":
        w += 10  # long bold name: the width estimate runs short in serif and Google Sans
    color = brand if st.brand_icons else st.accent
    if st.brand_icons and kind == "x" and mode == "dark" and not st.icon_tile:
        color = "#FFFFFF"  # black glyph would vanish on a dark pill
    parts = [_outline(st.shape, w, h, st)]
    if theme_id == "neon_sunset":
        parts.append(f'<rect x="3" y="3" width="{w - 6}" height="{h - 6}" rx="{(h - 6) / 2}" fill="none" stroke="#00F5D4" stroke-opacity=".35"/>')
    if theme_id == "kawaii_pink":
        # pearl stitching inside the pill and a tiny heart charm on the right end
        parts.append(f'<rect x="4.5" y="4.5" width="{w - 9}" height="{h - 9}" rx="{(h - 9) / 2}" fill="none" stroke="{st.border}" '
                     'stroke-opacity=".55" stroke-width="1.6" stroke-dasharray="0 4" stroke-linecap="round"/>')
        hx, hy = w - 11, 10
        parts.append(f'<path d="M{hx},{hy - 1.6}c0-2.4-4-2.4-4,.4c0,1.8 2.4,3 4,4.4c1.6-1.4 4-2.6 4-4.4c0-2.8-4-2.8-4-.4z" '
                     f'fill="{st.accent}" stroke="{st.bg}" stroke-width="1"/>')
    if theme_id == "tcg_card":
        parts.append(f'<rect x="4" y="4" width="{w - 8}" height="{h - 8}" rx="5" fill="none" stroke="#F59E0B" stroke-opacity=".35"/>')
    if theme_id == "anime":
        parts.append("".join(f'<path d="M{x},{y + dy * 8} V{y} H{x + dx * 8}" fill="none" stroke="#BAE6FD" stroke-width="2"/>'
                             for x, y, dx, dy in ((2, 2, 1, 1), (w - 2, 2, -1, 1), (2, h - 2, 1, -1), (w - 2, h - 2, -1, -1))))
    if theme_id == "rpg":
        parts.append(_rpg_window(w, h, st))
    if st.icon_tile:
        parts.append(f'<rect x="6" y="6" width="28" height="28" rx="5" fill="{color}"/>')
        icon = ICONS[kind].replace('"S"', '"#FFFFFF"').replace('"B"', f'"{color}"')
    else:
        icon = ICONS[kind].replace('"S"', f'"{color}"').replace('"B"', f'"{st.bg}"')
    parts.append(f'<g transform="translate(10 10) scale(1.25)">{icon}</g>')
    parts.append(f'<line x1="{icon_box}" y1="9" x2="{icon_box}" y2="{h - 9}" stroke="{st.border}" stroke-opacity=".5"/>')
    tx = icon_box + 9
    letter = ' letter-spacing="1"' if spaced else ""
    if shown:
        parts.append(
            f'<text x="{tx}" y="17" font-family="{esc(st.font)}" font-size="{t_size}" font-weight="700" fill="{st.sub}"{letter}>{esc(title)}</text>'
            f'<text x="{tx}" y="31" font-family="{esc(st.font)}" font-size="{v_size}" font-weight="600" fill="{st.text}">{esc(shown)}</text>'
        )
    else:
        parts.append(f'<text x="{tx}" y="25" font-family="{esc(st.font)}" font-size="{t_size}" font-weight="700" fill="{st.text}"{letter}>{esc(title)}</text>')
    return svg_document(w, h, "".join(parts), style="", title=hover or (pick(TEXT, lang)["title"].format(name=name, value=value) if value else name))
