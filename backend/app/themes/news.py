"""AI news card: the top headlines from brunokobi.tech/news drawn in the style of each theme.

A README image links as a whole, so the card points to the news page; the headlines are text only.
Everything that comes from the feed goes through ``esc()`` and is truncated to fit.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timezone

from .. import i18n
from ..i18n import fit, pick
from ..news_service import NewsFeed, NewsItem
from .base import MONO, RenderOptions, esc, svg_document
from .contacts import SPACED_LANGS, BadgeStyle, _char_width as _glyph_width, _outline, style_for

W = 800
PAD = 26
HEAD = 70
ROW = 52
FOOT = 38

ROMAN = ("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X")

# Headlines, sources and categories come from the feed and are drawn as they are (no translation).
# "levels" maps the feed's level values to the chip label; "rarity" is the tcg_card version.
TEXT: dict[str, dict[str, object]] = {
    "en": {
        "titles": {"neon_sunset": "AI NEWS // LIVE", "rpg": "Guild Board · News of the Realm",
                   "arcade": "AI NEWS HIGH SCORES", "scifi_hud": "INCOMING TRANSMISSIONS", "tcg_card": "News Grimoire",
                   "football_manager": "TOP SQUAD NEWS // TRANSFER MARKET ALERTS", "fluent": "AI news feed", "material": "AI News",
                   "kawaii_pink": "Sweet AI News", "minimal": "AI news", "anime": "System Notifications · AI"},
        "subtitle": "Top {n} in AI right now", "updated": "updated {ago}", "live": "LIVE",
        "levels": {"URGENTE": "URGENT", "DESTAQUE": "FEATURED", "RELEVANTE": "RELEVANT"},
        "rarity": {"URGENTE": "LEGENDARY", "DESTAQUE": "EPIC", "RELEVANTE": "RARE"},
        "ordinal": ("1ST", "2ND", "3RD", "4TH", "5TH", "6TH", "7TH", "8TH", "9TH", "10TH"),
        "source": "Source: brunokobi.tech/news · 54 feeds, untranslated", "read": "Click to read →", "market_btn": "VIEW ALL NEWS // TRANSFER MARKET",
        "err_sub": "Feed temporarily unavailable", "err_detail": "The news will be back in a few minutes",
        "err_title": "News unavailable",
    },
    "pt": {
        "titles": {"neon_sunset": "NOTÍCIAS DE IA // AO VIVO", "rpg": "Pregão da Guilda · Notícias do Reino",
                   "arcade": "RANKING DE NOTÍCIAS DE IA", "scifi_hud": "TRANSMISSÕES RECEBIDAS",
                   "tcg_card": "Grimório de Notícias", "football_manager": "NOTÍCIAS DO ELENCO // ALERTAS DO MERCADO",
                   "fluent": "Feed de notícias de IA", "material": "Notícias de IA",
                   "kawaii_pink": "Notícias fofas de IA", "minimal": "Notícias de IA", "anime": "Notificações do Sistema · IA"},
        "subtitle": "Top {n} do momento em IA", "updated": "atualizado {ago}", "live": "AO VIVO",
        "levels": {"URGENTE": "URGENTE", "DESTAQUE": "DESTAQUE", "RELEVANTE": "RELEVANTE"},
        "rarity": {"URGENTE": "LENDÁRIA", "DESTAQUE": "ÉPICA", "RELEVANTE": "RARA"},
        "ordinal": tuple(f"{n}º" for n in range(1, 11)),
        "source": "Fonte: brunokobi.tech/news · 54 feeds, sem tradução", "read": "Clique para ler →", "market_btn": "VER TODAS AS NOTÍCIAS // MERCADO DA BOLA",
        "err_sub": "Feed temporariamente indisponível", "err_detail": "As notícias voltam em alguns minutos",
        "err_title": "Notícias indisponíveis",
    },
    "de": {
        "titles": {"neon_sunset": "KI-NEWS // LIVE", "rpg": "Gildenbrett · Kunde aus dem Reich",
                   "arcade": "KI-NEWS-HIGHSCORES", "scifi_hud": "EINGEHENDE ÜBERTRAGUNGEN",
                   "tcg_card": "Nachrichten-Grimoire", "football_manager": "KADER-NEWS // TRANSFERMARKT-ALARM",
                   "fluent": "KI-Newsfeed", "material": "KI-News",
                   "kawaii_pink": "Süße KI-News", "minimal": "KI-News", "anime": "Systemmeldungen · KI"},
        "subtitle": "Die Top {n} der KI gerade jetzt", "updated": "aktualisiert {ago}", "live": "LIVE",
        "levels": {"URGENTE": "DRINGEND", "DESTAQUE": "IM FOKUS", "RELEVANTE": "RELEVANT"},
        "rarity": {"URGENTE": "LEGENDÄR", "DESTAQUE": "EPISCH", "RELEVANTE": "SELTEN"},
        "ordinal": tuple(f"{n}." for n in range(1, 11)),
        "source": "Quelle: brunokobi.tech/news · 54 Feeds, unübersetzt", "read": "Zum Lesen klicken →", "market_btn": "ALLE NEWS // TRANSFERMARKT",
        "err_sub": "Feed vorübergehend nicht verfügbar", "err_detail": "Die News sind in ein paar Minuten zurück",
        "err_title": "News nicht verfügbar",
    },
    "hi": {
        "titles": {"neon_sunset": "AI न्यूज़ // लाइव", "rpg": "गिल्ड का ऐलान · राज्य के समाचार",
                   "arcade": "AI न्यूज़ हाई स्कोर", "scifi_hud": "आने वाले संदेश", "tcg_card": "समाचारों की जादुई किताब",
                   "football_manager": "टीम समाचार // ट्रांसफ़र अलर्ट", "fluent": "AI समाचार फ़ीड", "material": "AI समाचार",
                   "kawaii_pink": "प्यारी AI ख़बरें", "minimal": "AI समाचार", "anime": "सिस्टम सूचनाएँ · AI"},
        "subtitle": "AI में अभी के टॉप {n}", "updated": "अपडेट {ago}", "live": "लाइव",
        "levels": {"URGENTE": "तत्काल", "DESTAQUE": "ख़ास", "RELEVANTE": "प्रासंगिक"},
        "rarity": {"URGENTE": "लेजेंडरी", "DESTAQUE": "एपिक", "RELEVANTE": "रेयर"},
        "ordinal": ("1ST", "2ND", "3RD", "4TH", "5TH", "6TH", "7TH", "8TH", "9TH", "10TH"),
        "source": "स्रोत: brunokobi.tech/news · 54 फ़ीड, बिना अनुवाद", "read": "पढ़ने के लिए क्लिक करें →", "market_btn": "सभी समाचार // ट्रांसफ़र बाज़ार",
        "err_sub": "फ़ीड अस्थायी रूप से उपलब्ध नहीं", "err_detail": "समाचार कुछ मिनटों में लौटेंगे",
        "err_title": "समाचार उपलब्ध नहीं",
    },
    "zh": {
        "titles": {"neon_sunset": "AI 新闻 // 直播", "rpg": "公会布告 · 王国快讯", "arcade": "AI 新闻排行榜",
                   "scifi_hud": "接收传输中", "tcg_card": "新闻魔导书", "football_manager": "球队要闻 // 转会快讯",
                   "fluent": "AI 新闻动态", "material": "AI 新闻",
                   "kawaii_pink": "甜甜的 AI 新闻", "minimal": "AI 资讯", "anime": "系统通知 · AI"},
        "subtitle": "AI 当下热门 Top {n}", "updated": "{ago}更新", "live": "直播",
        "levels": {"URGENTE": "紧急", "DESTAQUE": "焦点", "RELEVANTE": "相关"},
        "rarity": {"URGENTE": "传说", "DESTAQUE": "史诗", "RELEVANTE": "稀有"},
        "ordinal": tuple(f"第{n}" for n in range(1, 11)),
        "source": "来源：brunokobi.tech/news · 54 个信息源，未翻译", "read": "点击阅读 →", "market_btn": "查看全部新闻 // 转会市场",
        "err_sub": "信息流暂时不可用", "err_detail": "新闻将在几分钟后恢复", "err_title": "新闻暂不可用",
    },
    "ja": {
        "titles": {"neon_sunset": "AIニュース // ライブ", "rpg": "ギルド掲示板 · 王国の知らせ",
                   "arcade": "AIニュース ハイスコア", "scifi_hud": "通信受信中", "tcg_card": "ニュースの魔導書",
                   "football_manager": "チームニュース // 移籍速報", "fluent": "AIニュースフィード", "material": "AIニュース",
                   "kawaii_pink": "ゆめかわ AIニュース", "minimal": "AIニュース", "anime": "システム通知・AI"},
        "subtitle": "いまのAIトップ{n}", "updated": "{ago}更新", "live": "ライブ",
        "levels": {"URGENTE": "緊急", "DESTAQUE": "注目", "RELEVANTE": "関連"},
        "rarity": {"URGENTE": "レジェンド", "DESTAQUE": "エピック", "RELEVANTE": "レア"},
        "ordinal": tuple(f"{n}位" for n in range(1, 11)),
        "source": "出典: brunokobi.tech/news · 54 フィード（原文のまま）", "read": "クリックして読む →", "market_btn": "全ニュースを見る // 移籍市場",
        "err_sub": "フィードは一時的に利用できません", "err_detail": "ニュースは数分後に戻ります",
        "err_title": "ニュースを表示できません",
    },
}


@dataclass(frozen=True)
class Skin:
    title: str  # fixed title (matrix terminal command); empty = TEXT["titles"][theme]
    marker: Callable[[int, NewsItem, dict], str]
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


def _matrix(h: int, st: BadgeStyle) -> str:
    """Matrix BK panels: faint scanlines and the falling green code behind the rows."""
    from .effects import digital_rain

    return _scanlines(h, st) + digital_rain(f"panel{h}", 2, 2, W - 4, h - 4, opacity=.2)


def _squad_board(h: int, st: BadgeStyle) -> str:
    """Checkered frame with a green outline around a dark pitch-green panel, plus the red LIVE box (football)."""
    return _squad_panel(h, st) + f'<rect x="{W - PAD - 92}" y="22" width="92" height="22" rx="3" fill="#DC2626"/>'


def _squad_panel(h: int, st: BadgeStyle) -> str:
    """Checkered frame with a green outline around a dark pitch-green panel (football), without the LIVE box."""
    return ('<defs><pattern id="nchk" width="16" height="16" patternUnits="userSpaceOnUse">'
            '<rect width="16" height="16" fill="#0A0F0C"/><rect width="8" height="8" fill="#121A15"/>'
            '<rect x="8" y="8" width="8" height="8" fill="#121A15"/></pattern></defs>'
            f'<rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="14" fill="url(#nchk)" stroke="#22C55E" stroke-opacity=".55" stroke-width="2"/>'
            f'<rect x="12" y="12" width="{W - 24}" height="{h - 24}" rx="10" fill="#0B1F14" stroke="#22C55E" stroke-opacity=".7" stroke-width="1.5"/>')


def _pitch(h: int, st: BadgeStyle) -> str:
    stripes = "".join(
        f'<rect x="{2 + i * 80}" y="2" width="40" height="{HEAD - 4}" fill="#FFFFFF" opacity=".03"/>' for i in range(10)
    )
    # the "LIVE" label on the red box is drawn by _frame (it is translated)
    return stripes + f'<rect x="{W - PAD - 92}" y="22" width="92" height="22" rx="3" fill="#DC2626"/>'


def _system_window(h: int, st: BadgeStyle) -> str:
    """Hunter "System" notification window: glowing blue edge, inner rule and bright corner ticks (anime)."""
    t = 12
    ticks = "".join(
        f'<path d="M{x},{y + dy * t} V{y} H{x + dx * t}" fill="none" stroke="#BAE6FD" stroke-width="2.5"/>'
        for x, y, dx, dy in ((4, 4, 1, 1), (W - 4, 4, -1, 1), (4, h - 4, 1, -1), (W - 4, h - 4, -1, -1))
    )
    return (f'<rect x="4" y="4" width="{W - 8}" height="{h - 8}" rx="3" fill="none" stroke="#38BDF8" stroke-width="1.6" '
            'stroke-opacity=".9"/>'
            f'<rect x="9" y="9" width="{W - 18}" height="{h - 18}" rx="2" fill="none" stroke="#38BDF8" stroke-opacity=".2"/>'
            f'<rect x="{PAD}" y="{HEAD - 3}" width="{W - 2 * PAD}" height="1.5" fill="#38BDF8" fill-opacity=".55"/>'
            + ticks)


def _app_bar(h: int, st: BadgeStyle) -> str:
    return f'<rect x="1" y="1" width="{W - 2}" height="5" rx="2" fill="{st.accent}"/>'


def _lace(h: int, st: BadgeStyle) -> str:
    """Pink sheet with a lace scallop edge on top and pearls on the corners (kawaii_pink), in the same colours as
    the main card's background, so every card of the profile shares it."""
    from .kawaii_pink import DARK, LIGHT, symbols

    dark = st.bg.upper() == DARK.bg_top.upper()
    pal = DARK if dark else LIGHT
    edge, lace = (pal.stroke, "#5A2450") if dark else (pal.stroke, "#FFFFFF")
    x0, y0, w, hh = 12, 14, W - 24, h - 26
    scallops = "".join(f"M{x},{y0 + 2} a7,7 0 0 1 14,0" for x in range(x0 + 6, x0 + w - 18, 14))
    holes = "".join(f'<circle cx="{x + 7}" cy="{y0 - 1.5}" r="1.5"/>' for x in range(x0 + 6, x0 + w - 18, 14))
    frame = ("#4A1B40", "#FF7DB8") if dark else ("#FFD3E5", "#FF8FC2")
    pearls = "".join(f'<circle cx="{x}" cy="{y}" r="4.5" fill="url(#kpPearl)"/>'
                     for x, y in ((x0, y0), (x0 + w, y0), (x0, y0 + hh), (x0 + w, y0 + hh)))
    waves = "".join(
        f'<path d="M{W - 150 + i * 22},{h - 12} a11,11 0 0 1 22,0" fill="none" stroke="{edge}" stroke-opacity=".35"/>'
        for i in range(6)
    )
    return (f"<defs>{symbols(pal)}"
            f'<linearGradient id="kpPaper" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{pal.bg_top}"/>'
            f'<stop offset="1" stop-color="{pal.bg_bot}"/></linearGradient></defs>'
            f'<rect x="2" y="2" width="{W - 4}" height="{h - 4}" rx="17" fill="{frame[0]}"/>'
            f'<path d="{scallops}Z" fill="{lace}" stroke="{frame[1]}" stroke-width="1"/>'
            f'<g fill="{frame[1]}" fill-opacity=".7">{holes}</g>'
            f'<rect x="{x0}" y="{y0}" width="{w}" height="{hh}" rx="8" fill="url(#kpPaper)"/>'
            f'<rect x="{x0}" y="{y0}" width="{w}" height="{hh}" rx="8" fill="{pal.panel}" fill-opacity=".55" stroke="{edge}" '
            'stroke-width="1.5"/>'
            f'<rect x="{x0 + 5}" y="{y0 + 10}" width="{w - 10}" height="{hh - 15}" rx="5" fill="none" stroke="{edge}" '
            'stroke-opacity=".45" stroke-dasharray="4 3"/>'
            f'{waves}{pearls}')


def _initial(i: int, item: NewsItem, tx: dict) -> str:
    return (item.source.strip()[:1] or "?").upper()


SKINS: dict[str, Skin] = {
    # a shell command reads the same in every language
    "matrix_8bit": Skin("> tail -f ai_news.log", lambda i, it, tx: f"[{i + 1:02d}]", _matrix, "square", cursor=True),
    "neon_sunset": Skin("", lambda i, it, tx: f"{i + 1:02d}", _gradient_bar, "pill"),
    "rpg": Skin("", lambda i, it, tx: ROMAN[i], _ornaments),
    "arcade": Skin("", lambda i, it, tx: tx["ordinal"][i], chip_shape="square", show_score=True),
    "scifi_hud": Skin("", lambda i, it, tx: f"TX{i + 1:02d}", _brackets, "square"),
    "tcg_card": Skin("", lambda i, it, tx: f"#{i + 1:02d}", _ornaments, show_score=True),
    "football_manager": Skin("", lambda i, it, tx: str(i + 1), _squad_board),
    "fluent": Skin("", _initial, _app_bar),
    "material": Skin("", _initial, chip_shape="pill"),
    "kawaii_pink": Skin("", lambda i, it, tx: str(i + 1), _lace, "pill"),
    "minimal": Skin("", lambda i, it, tx: f"#{i + 1:02d}", show_score=True),
    "anime": Skin("", lambda i, it, tx: f"[{i + 1:02d}]", _system_window, show_score=True),
}

# level -> (dark color, light color)
LEVELS = {"URGENTE": ("#FF4D4D", "#C42B1C"), "DESTAQUE": ("#FFB020", "#9A5B00")}
AVATAR_COLORS = ("#0F6CBD", "#C239B3", "#13A10E", "#CA5010", "#8764B8", "#038387", "#D13438", "#4F6BED")


def _ago(date: datetime | None, now: datetime, lang: str = "pt") -> str:
    if date is None:
        return ""
    if date.tzinfo is None:
        date = date.replace(tzinfo=timezone.utc)
    return i18n.ago(max(0, int((now - date).total_seconds() // 60)), lang)


def _char_width(st: BadgeStyle, size: float) -> float:
    """Width of one text unit (i18n.text_units: a Latin letter; a CJK glyph counts 2)."""
    return size * (0.61 if st.font == MONO else 0.54)


def _spacing(lang: str, value: str) -> str:
    """letter-spacing attribute, dropped for Devanagari and CJK (it breaks conjuncts / looks wrong)."""
    return f' letter-spacing="{value}"' if lang in SPACED_LANGS else ""


def _width(text: str, size: float, st: BadgeStyle, spacing: float = 0) -> float:
    """Approximate drawn width of bold uppercase text, script aware."""
    mono = st.font == MONO
    total = 0.0
    for ch in text:
        base = _glyph_width(ch, size, mono)
        if base and ("a" <= ch.lower() <= "z" or ch in "ÁÉÍÓÚÂÊÔÃÕÇÄÖÜ"):
            base = size * (0.66 if mono else 0.72)  # bold capitals are wider than the average letter
        total += base + (spacing if base else 0)
    return total


def _chip(x: float, y: float, label: str, color: str, st: BadgeStyle, shape: str, lang: str) -> tuple[str, float]:
    size = 9.5
    spaced = lang in SPACED_LANGS
    w = _width(label, size, st, 0.6 if spaced else 0) + 14
    rx = {"pill": 9, "square": 0}.get(shape, 4)
    return (f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="18" rx="{rx}" fill="{color}" fill-opacity=".16" stroke="{color}"/>'
            f'<text x="{x + w / 2:.1f}" y="{y + 12.5}" text-anchor="middle" font-family="{esc(st.font)}" font-size="{size}" '
            f'font-weight="800" fill="{color}"{_spacing(lang, ".6")}>{esc(label)}</text>', w)


def _marker(theme_id: str, skin: Skin, i: int, item: NewsItem, y: float, st: BadgeStyle, light: bool, tx: dict) -> str:
    text = skin.marker(i, item, tx)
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
    if theme_id == "kawaii_pink":
        # heart = urgent, bow = featured, sparkle = the rest; a pink tab on the left like a bookmark
        sym, color, size = {"URGENTE": ("kh", "#FF4F98", 28), "DESTAQUE": ("kb", "#F06BB0", 30)}.get(
            item.level or "", ("ks", "#E7A93B", 20))
        return (f'<rect x="{PAD - 13}" y="{y + 11}" width="3.5" height="30" rx="1.75" fill="{st.accent}" fill-opacity=".7"/>'
                f'<use href="#{sym}" x="{PAD + 15 - size / 2}" y="{y + 26 - size / 2}" width="{size}" height="{size}" color="{color}"/>')
    if theme_id == "football_manager":
        return (f'<path d="M{PAD + 6} {y + 12}h18l6 5-3 5h-3v19h-18v-19h-3l-3-5z" fill="{st.border}"/>'
                f'<text x="{PAD + 15}" y="{y + 36}" text-anchor="middle" font-family="{font}" font-size="12" '
                f'font-weight="800" fill="{st.bg}">{esc(text)}</text>')
    color = st.sub if theme_id in ("neon_sunset", "arcade", "scifi_hud") else st.accent
    if theme_id == "neon_sunset":
        color = "#FF2A85"
    return (f'<text x="{PAD}" y="{y + 31}" font-family="{font}" font-size="13" font-weight="800" '
            f'fill="{color}">{esc(text)}</text>')


def _frame(theme_id: str, st: BadgeStyle, skin: Skin, h: int, title: str, subtitle: str, lang: str,
           live_badge: bool = True) -> list[str]:
    tx = pick(TEXT, lang)
    font = esc(st.font)
    shape = "rounded" if st.shape == "pill" else st.shape  # a pill this tall would turn into an ellipse
    if shape == "rounded" and st.shape == "pill":
        outline = f'<rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="18" fill="{st.bg}" stroke="{st.border}" stroke-width="1.5"/>'
    else:
        outline = _outline(shape, W, h, st)
    parts = [outline, skin.deco(h, st)]
    title_color = st.text if theme_id in ("fluent", "material", "rpg", "tcg_card", "minimal") else st.accent
    if theme_id == "neon_sunset":
        title_color = "#FFFFFF"
    if theme_id == "kawaii_pink":
        title_color = st.sub
    spaced = st.upper and lang in SPACED_LANGS
    letter = ' letter-spacing="1.5"' if spaced else ""
    # room up to the LIVE badge (football: up to the red box), in text units of the 19px title
    unit = _char_width(st, 19) + (1.5 if spaced else 0)
    title = fit(title, (W - 2 * PAD - (120 if live_badge else 20)) / unit)
    parts.append(f'<text x="{PAD}" y="36" font-family="{font}" font-size="19" font-weight="800" fill="{title_color}"{letter}>'
                 f'{esc(title)}</text>')
    if skin.cursor:
        cx = PAD + i18n.text_units(title) * unit + 6
        parts.append(f'<rect class="blink" x="{cx:.1f}" y="21" width="10" height="18" fill="{st.accent}"/>')
    parts.append(f'<text x="{PAD}" y="56" font-family="{font}" font-size="11.5" fill="{st.sub}">{esc(fit(subtitle, 110))}</text>')
    live = fit(tx["live"], 9)
    if not live_badge:
        pass
    elif theme_id == "football_manager":
        parts.append(f'<text x="{W - PAD - 46}" y="37" text-anchor="middle" font-family="{font}" font-size="11" '
                     f'font-weight="800" fill="#FFFFFF"{_spacing(lang, "1.5")}>{esc(live)}</text>')
    else:
        live_x = W - PAD - 70
        parts.append(f'<circle class="pulse" cx="{live_x}" cy="33" r="5" fill="{LEVELS["URGENTE"][0]}"/>'
                     f'<text x="{live_x + 12}" y="37" font-family="{font}" font-size="11" font-weight="800" '
                     f'fill="{st.sub}"{_spacing(lang, "1")}>{esc(live)}</text>')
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
    if theme_id == "rpg":
        return _render_news_rpg(feed, opts, limit, now)
    if theme_id == "scifi_hud":
        return _render_news_tactical(feed, opts, limit, now)
    st = style_for(theme_id, opts.mode)
    skin = SKINS.get(theme_id, SKINS["arcade"])
    lang = opts.lang
    tx = pick(TEXT, lang)
    light = opts.mode == "light" and (theme_id, "light") in {("fluent", "light"), ("material", "light"), ("kawaii_pink", "light"), ("minimal", "light")}
    now = now or datetime.now(timezone.utc)
    items = feed.items[: max(1, min(limit, 10))]
    button = theme_id == "football_manager"
    h = HEAD + len(items) * ROW + FOOT + 6 + (58 if button else 0)
    updated = _ago(feed.generated_at, now, lang)
    subtitle = tx["subtitle"].format(n=len(items)) + (" · " + tx["updated"].format(ago=updated) if updated else "")
    title = opts.custom_title or _skin_title(theme_id, skin, tx)
    parts = _frame(theme_id, st, skin, h, title, subtitle, lang)
    font = esc(st.font)
    t_size = 13 if st.font == MONO else 14
    for i, item in enumerate(items):
        y = HEAD + i * ROW
        row = [_marker(theme_id, skin, i, item, y, st, light, tx)]
        x = PAD + 50
        if item.level in LEVELS:
            label = tx["rarity" if theme_id in ("tcg_card", "anime") else "levels"].get(item.level, item.level)
            chip, cw = _chip(x, y + 9, label, LEVELS[item.level][1 if light else 0], st, skin.chip_shape, lang)
            row.append(chip)
            title_x = x + cw + 9
        else:
            title_x = x
        right = W - PAD - (64 if skin.show_score else 0)
        chars = int((right - title_x) / _char_width(st, t_size))
        heading = item.title.upper() if theme_id == "arcade" else item.title
        row.append(f'<text x="{title_x:.1f}" y="{y + 23}" font-family="{font}" font-size="{t_size}" font-weight="600" '
                   f'fill="{st.text}">{esc(fit(heading, chars))}</text>')
        meta = " · ".join(p for p in (item.source, _ago(item.date, now, lang), item.category or "") if p)
        row.append(f'<text x="{x}" y="{y + 42}" font-family="{font}" font-size="11.5" fill="{st.sub}">'
                   f'{esc(fit(meta, 90))}</text>')
        if skin.show_score:
            label = (f"{int(item.score)} PTS" if theme_id == "arcade" else f"{int(item.score)} ▲" if theme_id == "minimal"
                     else f"{int(item.score)} ✦")
            row.append(f'<text x="{W - PAD}" y="{y + 23}" text-anchor="end" font-family="{font}" font-size="13" '
                       f'font-weight="800" fill="{st.accent}">{esc(label)}</text>')
        if i < len(items) - 1:
            row.append(f'<line x1="{x}" y1="{y + ROW}" x2="{W - PAD}" y2="{y + ROW}" stroke="{st.border}" '
                       'stroke-opacity=".22" stroke-dasharray="3 4"/>')
        parts.append(f'<g class="row" style="animation-delay:{i * 0.12:.2f}s">{"".join(row)}</g>')
    fy = h - (26 if button else 16)
    if button:  # "view all news // transfer market" call to action instead of the small link
        label = fit(tx["market_btn"], 60)
        bw = _width(label, 13, st) + 48
        by = HEAD + len(items) * ROW + 10
        parts.append(f'<rect x="{W / 2 - bw / 2:.1f}" y="{by}" width="{bw:.1f}" height="32" rx="9" fill="#EAB308" fill-opacity=".06" '
                     f'stroke="#EAB308" stroke-width="1.5"/>'
                     f'<text x="{W / 2}" y="{by + 21}" text-anchor="middle" font-family="{font}" font-size="13" font-weight="800" '
                     f'fill="#FACC15"{_spacing(lang, ".8")}>{esc(label)}</text>'
                     f'<text x="{PAD}" y="{fy}" font-family="{font}" font-size="11" fill="{st.sub}">{esc(fit(tx["source"], 80))}</text>'
                     f'<text x="{W - PAD}" y="{fy}" text-anchor="end" font-family="{font}" font-size="11" font-weight="700" '
                     f'fill="{st.accent}">{esc(fit(tx["read"], 30))}</text>')
    else:
        parts.append(f'<text x="{PAD}" y="{fy}" font-family="{font}" font-size="11" fill="{st.sub}">'
                     f'{esc(fit(tx["source"], 80))}</text>'
                     f'<text x="{W - PAD}" y="{fy}" text-anchor="end" font-family="{font}" font-size="11" font-weight="700" '
                     f'fill="{st.accent}">{esc(fit(tx["read"], 30))}</text>')
    style = STYLE.replace("var(--sweep,300px)", f"{h - HEAD - 6}px")
    return svg_document(W, h, "".join(parts), style=style, title=title,
                        desc="; ".join(fit(i.title, 80) for i in items))


def _skin_title(theme_id: str, skin: Skin, tx: dict) -> str:
    return skin.title or tx["titles"].get(theme_id) or tx["titles"]["arcade"]


def render_news_error(theme_id: str, opts: RenderOptions, detail: str | None = None) -> str:
    if theme_id == "rpg":
        return _render_news_error_rpg(opts, detail)
    if theme_id == "scifi_hud":
        return _render_news_error_tactical(opts, detail)
    st = style_for(theme_id, opts.mode)
    skin = SKINS.get(theme_id, SKINS["arcade"])
    tx = pick(TEXT, opts.lang)
    h = HEAD + 70 + FOOT
    parts = _frame(theme_id, st, skin, h, opts.custom_title or _skin_title(theme_id, skin, tx), tx["err_sub"], opts.lang)
    font = esc(st.font)
    parts.append(f'<text x="{W / 2}" y="{HEAD + 42}" text-anchor="middle" font-family="{font}" font-size="14" '
                 f'font-weight="600" fill="{st.text}">{esc(fit(detail or tx["err_detail"], 80))}</text>')
    return svg_document(W, h, "".join(parts), style=STYLE.replace("var(--sweep,300px)", "60px"),
                        title=tx["err_title"])


# --------------------------------------------------------------------------- rpg (menu window)

# level -> (gem color, chip color) for the rpg skin: ruby, topaz, emerald; other items get a sapphire gem.
RPG_GEMS = {"URGENTE": ("#E5484D", "#FF6B6B"), "DESTAQUE": ("#F2CC55", "#EAC45C"), "RELEVANTE": ("#3DDC84", "#3DDC84")}
RPG_STYLE = (
    "@keyframes in{from{opacity:0}to{opacity:1}}.row{animation:in .5s ease-out both}"
    "@keyframes pulse{0%,100%{opacity:1}50%{opacity:.25}}.pulse{animation:pulse 1.6s ease-in-out infinite both}"
)


def _rpg_header(h: int, title: str, subtitle: str, lang: str) -> list[str]:
    """Blue window with gold corners, serif title, AO VIVO pill and a gold rule ending in diamonds."""
    from .rpg import CREAM, DEFS as RPG_DEFS, HEAD_GOLD, SERIF, _shadow_text, _window

    tx = pick(TEXT, lang)
    serif = esc(SERIF)
    live = fit(tx["live"], 9)
    pill_w = i18n.text_units(live) * 7.4 + 34
    px = W - PAD - 22 - pill_w
    title = fit(title, (px - PAD - 34) / (22 * 0.52))
    return [
        RPG_DEFS, _window(W, h, scale=0.85),
        _shadow_text(PAD + 20, 40, title, f'font-family="{serif}" font-size="22" font-weight="700"'),
        _shadow_text(PAD + 20, 59, fit(subtitle, 100), f'font-family="{serif}" font-size="12.5" font-style="italic"', CREAM),
        f'<rect x="{px:.1f}" y="21" width="{pill_w:.1f}" height="22" rx="11" fill="#0B1440" fill-opacity=".85" '
        'stroke="#C9D3EE" stroke-opacity=".8"/>'
        f'<circle class="pulse" cx="{px + 14:.1f}" cy="32" r="4.5" fill="#E5484D"/>'
        f'<text x="{px + 24:.1f}" y="36" font-family="{serif}" font-size="11.5" font-weight="700" fill="{HEAD_GOLD}"'
        f'{_spacing(lang, "1.2")}>{esc(live)}</text>',
        f'<line x1="{PAD + 8}" y1="{HEAD - 2}" x2="{W - PAD - 8}" y2="{HEAD - 2}" stroke="{HEAD_GOLD}" stroke-opacity=".7"/>'
        + "".join(f'<polygon points="{x - 5},{HEAD - 2} {x},{HEAD - 6} {x + 5},{HEAD - 2} {x},{HEAD + 2}" fill="{HEAD_GOLD}"/>'
                  for x in (PAD + 8, W - PAD - 8)),
    ]


def _render_news_rpg(feed: NewsFeed, opts: RenderOptions, limit: int, now: datetime | None) -> str:
    from .rpg import CREAM, HEAD_GOLD, SERIF, _gem, _glove, _shadow_text

    lang = opts.lang
    tx = pick(TEXT, lang)
    now = now or datetime.now(timezone.utc)
    items = feed.items[: max(1, min(limit, 10))]
    h = HEAD + len(items) * ROW + FOOT + 10
    updated = _ago(feed.generated_at, now, lang)
    subtitle = tx["subtitle"].format(n=len(items)) + (" · " + tx["updated"].format(ago=updated) if updated else "")
    title = opts.custom_title or tx["titles"]["rpg"]
    parts = _rpg_header(h, title, subtitle, lang)
    serif = esc(SERIF)
    st = style_for("rpg", "dark")
    for i, item in enumerate(items):
        y = HEAD + 4 + i * ROW
        gem, chip_color = RPG_GEMS.get(item.level or "", ("#5AA9FF", "#5AA9FF"))
        row = [
            f'<text x="{PAD + 30}" y="{y + 30}" text-anchor="middle" font-family="{serif}" font-size="14" font-weight="700" '
            f'fill="{HEAD_GOLD}">{ROMAN[i]}</text>',
            _gem(PAD + 58, y + 24, 9, gem, delay=i * 0.35),
        ]
        if i == 0:
            row.append(_glove(PAD - 20, y + 15))
        x = PAD + 76
        if item.level in LEVELS:
            label = tx["levels"].get(item.level, item.level)
            chip, cw = _chip(x, y + 9, label, chip_color, st, "square", lang)
            row.append(chip.replace('fill-opacity=".16"', 'fill-opacity=".22"', 1))
            title_x = x + cw + 9
        else:
            title_x = x
        chars = int((W - PAD - 10 - title_x) / (15 * 0.5))
        row.append(_shadow_text(title_x, y + 23, fit(item.title, chars), f'font-family="{serif}" font-size="15" font-weight="700"'))
        meta = " · ".join(p for p in (item.source, _ago(item.date, now, lang), item.category or "") if p)
        row.append(f'<text x="{x}" y="{y + 42}" font-family="{serif}" font-size="12" fill="{CREAM}" fill-opacity=".9">'
                   f'{esc(fit(meta, 90))}</text>')
        if i < len(items) - 1:
            row.append(f'<line x1="{x}" y1="{y + ROW - 1}" x2="{W - PAD - 8}" y2="{y + ROW - 1}" stroke="#C9D3EE" '
                       'stroke-opacity=".3" stroke-dasharray="2 4"/>')
        parts.append(f'<g class="row" style="animation-delay:{i * 0.12:.2f}s">{"".join(row)}</g>')
    fy = h - 20
    parts.append(f'<text x="{PAD + 20}" y="{fy}" font-family="{serif}" font-size="11.5" font-style="italic" fill="{CREAM}">'
                 f'{esc(fit(tx["source"], 80))}</text>'
                 f'<text x="{W - PAD - 20}" y="{fy}" text-anchor="end" font-family="{serif}" font-size="12" font-weight="700" '
                 f'fill="{HEAD_GOLD}">{esc(fit(tx["read"], 30))}</text>')
    return svg_document(W, h, "".join(parts), style=RPG_STYLE, title=title,
                        desc="; ".join(fit(i.title, 80) for i in items))


def _render_news_error_rpg(opts: RenderOptions, detail: str | None) -> str:
    from .rpg import CREAM, SERIF, _shadow_text

    tx = pick(TEXT, opts.lang)
    h = HEAD + 70 + FOOT
    parts = _rpg_header(h, opts.custom_title or tx["titles"]["rpg"], tx["err_sub"], opts.lang)
    parts.append(_shadow_text(W / 2, HEAD + 44, fit(detail or tx["err_detail"], 80),
                              f'text-anchor="middle" font-family="{esc(SERIF)}" font-size="15" font-style="italic"', CREAM))
    return svg_document(W, h, "".join(parts), style=RPG_STYLE, title=tx["err_title"])


# --------------------------------------------------------------------------- scifi_hud (CRT terminal)

TAC_TEXT, TAC_META = "#FFB35C", "#B07B45"
TAC_STAMPS = {"URGENTE": "#E5484D", "DESTAQUE": "#F2A33A"}
TAC_TOP = 26  # screen top inside the bezel
TAC_BOTTOM = 40  # bezel strip under the screen


def _tac_monitor(h: int, title: str, subtitle: str, lang: str) -> list[str]:
    """Gunmetal board, rounded CRT bezel, amber phosphor screen with scanlines, vignette and corner brackets."""
    from .scifi_hud import AMBER, DEFS as TAC_DEFS, EDGE_LO, GREEN, _screw

    tx = pick(TEXT, lang)
    sx, sy, sw, sh = 30, TAC_TOP, W - 60, h - TAC_TOP - TAC_BOTTOM
    mono = esc(MONO)
    brackets = "".join(
        f'<path d="{d}" fill="none" stroke="{AMBER}" stroke-opacity=".7" stroke-width="1.5"/>'
        for d in (f"M{sx + 10},{sy + 26}V{sy + 10}H{sx + 26}", f"M{sx + sw - 26},{sy + 10}H{sx + sw - 10}V{sy + 26}",
                  f"M{sx + 10},{sy + sh - 26}V{sy + sh - 10}H{sx + 26}",
                  f"M{sx + sw - 26},{sy + sh - 10}H{sx + sw - 10}V{sy + sh - 26}")
    )
    live = fit(tx["live"], 9)
    live_x = W - PAD - 92
    title = fit(title, (live_x - PAD - 40) / (20 * 0.62))
    return [
        TAC_DEFS,
        '<defs><radialGradient id="crt" cx=".5" cy=".45" r=".75"><stop offset="0" stop-color="#22160B"/>'
        '<stop offset="1" stop-color="#0A0705"/></radialGradient>'
        '<radialGradient id="vig" cx=".5" cy=".5" r=".72"><stop offset=".6" stop-color="#000" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#000" stop-opacity=".6"/></radialGradient>'
        '<pattern id="crtl" width="4" height="3" patternUnits="userSpaceOnUse">'
        f'<rect width="4" height="1" fill="{AMBER}" opacity=".07"/></pattern></defs>',
        f'<rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="14" fill="url(#tmetal)" stroke="{EDGE_LO}" stroke-width="2"/>',
        f'<rect x="12" y="10" width="{W - 24}" height="{h - 20}" rx="26" fill="url(#tbezel)" stroke="{EDGE_LO}" stroke-width="2"/>',
        f'<rect x="{sx - 4}" y="{sy - 4}" width="{sw + 8}" height="{sh + 8}" rx="22" fill="#050403"/>',
        f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="18" fill="url(#crt)"/>',
        f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="18" fill="url(#crtl)"/>',
        f'<clipPath id="crtc"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="18"/></clipPath>'
        f'<g clip-path="url(#crtc)"><rect class="sweep" x="{sx}" y="{sy}" width="{sw}" height="2" fill="{AMBER}" opacity=".25"/></g>',
        brackets,
        "".join(_screw(x, y, 3.2) for x, y in ((24, h - 22), (W - 24, h - 22))),
        f'<circle class="pulse" cx="52" cy="{h - 22}" r="3" fill="{GREEN}" filter="url(#glow)"/>'
        f'<circle cx="66" cy="{h - 22}" r="3" fill="{GREEN}" filter="url(#glow)"/>'
        + "".join(f'<rect x="{W - 150 + i * 9}" y="{h - 28}" width="5" height="12" rx="1.5" fill="#0D0F0E"/>' for i in range(10)),
        f'<text x="{PAD + 28}" y="{sy + 38}" font-family="{mono}" font-size="20" font-weight="800" fill="{AMBER}" '
        f'filter="url(#glow)"{_spacing(lang, "1.5")}>{esc(title)}</text>',
        f'<text x="{PAD + 28}" y="{sy + 57}" font-family="{mono}" font-size="11.5" fill="{TAC_META}">{esc(fit(subtitle, 100))}</text>',
        f'<circle class="pulse" cx="{live_x}" cy="{sy + 33}" r="5" fill="{LEVELS["URGENTE"][0]}"/>'
        f'<text x="{live_x + 12}" y="{sy + 37}" font-family="{mono}" font-size="11" font-weight="800" fill="{TAC_TEXT}"'
        f'{_spacing(lang, "1")}>{esc(live)}</text>',
        f'<line x1="{PAD + 28}" y1="{sy + HEAD - 4}" x2="{W - PAD - 28}" y2="{sy + HEAD - 4}" stroke="{AMBER}" '
        'stroke-opacity=".45" stroke-dasharray="6 3"/>',
    ]


def _tac_stamp(cx: float, cy: float, label: str, color: str, st: BadgeStyle, lang: str) -> tuple[str, float]:
    """Rubber stamp: double outline, heavy letters, tilted a few degrees."""
    spaced = lang in SPACED_LANGS
    w = _width(label, 11, st, 1.2 if spaced else 0) + 20
    x, y = cx - w / 2, cy - 12
    return (f'<g transform="rotate(-8 {cx:.1f} {cy:.1f})" opacity=".92">'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="24" rx="3" fill="{color}" fill-opacity=".08" '
            f'stroke="{color}" stroke-width="2"/>'
            f'<rect x="{x + 3:.1f}" y="{y + 3:.1f}" width="{w - 6:.1f}" height="18" rx="2" fill="none" stroke="{color}" '
            'stroke-width=".8"/>'
            f'<text x="{cx:.1f}" y="{cy + 4:.1f}" text-anchor="middle" font-family="{esc(MONO)}" font-size="11" '
            f'font-weight="800" fill="{color}"{_spacing(lang, "1.2")}>{esc(label)}</text></g>', w)


def _render_news_tactical(feed: NewsFeed, opts: RenderOptions, limit: int, now: datetime | None) -> str:
    from .scifi_hud import AMBER

    lang = opts.lang
    tx = pick(TEXT, lang)
    st = style_for("scifi_hud", "dark")
    now = now or datetime.now(timezone.utc)
    items = feed.items[: max(1, min(limit, 10))]
    h = TAC_TOP + HEAD + len(items) * ROW + FOOT + TAC_BOTTOM
    updated = _ago(feed.generated_at, now, lang)
    subtitle = tx["subtitle"].format(n=len(items)) + (" · " + tx["updated"].format(ago=updated) if updated else "")
    title = opts.custom_title or tx["titles"]["scifi_hud"]
    parts = _tac_monitor(h, title, subtitle, lang)
    mono = esc(MONO)
    x0 = PAD + 28
    for i, item in enumerate(items):
        y = TAC_TOP + HEAD + i * ROW
        row = [f'<text x="{x0}" y="{y + 31}" font-family="{mono}" font-size="13" font-weight="800" fill="{AMBER}">'
               f'TX{i + 1:02d}</text>']
        x = x0 + 52
        right = W - PAD - 34
        if item.level in TAC_STAMPS:
            label = tx["levels"].get(item.level, item.level)
            stamp, sw = _tac_stamp(W - PAD - 34 - 70, y + 26, label, TAC_STAMPS[item.level], st, lang)
            row.append(stamp)
            right = W - PAD - 34 - 70 - sw / 2 - 12
        chars = int((right - x) / _char_width(st, 13))
        row.append(f'<text x="{x}" y="{y + 23}" font-family="{mono}" font-size="13" font-weight="700" fill="{TAC_TEXT}">'
                   f'{esc(fit(item.title, chars))}</text>')
        meta = " · ".join(p for p in (item.source, _ago(item.date, now, lang), item.category or "") if p)
        row.append(f'<text x="{x}" y="{y + 42}" font-family="{mono}" font-size="11" fill="{TAC_META}">'
                   f'{esc(fit(meta, int((right - x) / _char_width(st, 11))))}</text>')
        if i < len(items) - 1:
            row.append(f'<line x1="{x}" y1="{y + ROW}" x2="{W - PAD - 34}" y2="{y + ROW}" stroke="{AMBER}" '
                       'stroke-opacity=".18" stroke-dasharray="2 4"/>')
        parts.append(f'<g class="row" style="animation-delay:{i * 0.12:.2f}s">{"".join(row)}</g>')
    fy = h - TAC_BOTTOM - 16
    parts.append(f'<text x="{x0}" y="{fy}" font-family="{mono}" font-size="11" fill="{TAC_META}">{esc(fit(tx["source"], 74))}</text>'
                 f'<text x="{W - PAD - 34}" y="{fy}" text-anchor="end" font-family="{mono}" font-size="11" font-weight="700" '
                 f'fill="{AMBER}">{esc(fit(tx["read"], 28))}</text>')
    style = STYLE.replace("var(--sweep,300px)", f"{h - TAC_TOP - TAC_BOTTOM - 2}px")
    return svg_document(W, h, "".join(parts), style=style, title=title, desc="; ".join(fit(i.title, 80) for i in items))


def _render_news_error_tactical(opts: RenderOptions, detail: str | None) -> str:
    tx = pick(TEXT, opts.lang)
    h = TAC_TOP + HEAD + 70 + TAC_BOTTOM
    parts = _tac_monitor(h, opts.custom_title or tx["titles"]["scifi_hud"], tx["err_sub"], opts.lang)
    parts.append(f'<text x="{W / 2}" y="{TAC_TOP + HEAD + 40}" text-anchor="middle" font-family="{esc(MONO)}" font-size="14" '
                 f'font-weight="700" fill="{TAC_TEXT}">{esc(fit(detail or tx["err_detail"], 80))}</text>')
    return svg_document(W, h, "".join(parts), style=STYLE.replace("var(--sweep,300px)", f"{h - TAC_TOP - TAC_BOTTOM - 2}px"),
                        title=tx["err_title"])
