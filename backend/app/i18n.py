"""Languages of the SVG texts: pt (default), en, hi, zh, ja, de.

Every theme module keeps its own strings in a ``TEXT = {"en": {...}, "pt": {...}, ...}`` table and
reads them with ``pick(TEXT, opts.lang)``; missing keys fall back to English. This module holds the
shared pieces: language list, month/weekday names, relative time and width-aware truncation
(CJK glyphs are about twice as wide as Latin letters, so truncating by character count overflows).
"""

from __future__ import annotations

import unicodedata
from datetime import datetime
from typing import Any

LANGS: tuple[str, ...] = ("pt", "en", "hi", "zh", "ja", "de")
DEFAULT_LANG = "pt"
LANG_PATTERN = "^(" + "|".join(LANGS) + ")$"

# Value of the SVG root xml:lang attribute.
HTML_LANG = {"pt": "pt-BR", "en": "en", "hi": "hi", "zh": "zh-CN", "ja": "ja", "de": "de"}


def normalize_lang(value: str | None) -> str:
    key = (value or "").strip().lower()[:2]
    return key if key in LANGS else DEFAULT_LANG


def pick(table: dict[str, dict[str, Any]], lang: str) -> dict[str, Any]:
    """The strings of one language, with English for any key it does not define."""
    base = table.get("en") or next(iter(table.values()))
    return {**base, **table.get(lang, {})}


MONTHS: dict[str, tuple[str, ...]] = {
    "en": ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"),
    "pt": ("jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"),
    "de": ("Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"),
    "hi": ("जन", "फ़र", "मार्च", "अप्रै", "मई", "जून", "जुला", "अग", "सित", "अक्टू", "नव", "दिस"),
    "zh": tuple(f"{m}月" for m in range(1, 13)),
    "ja": tuple(f"{m}月" for m in range(1, 13)),
}

# Monday first, like the contribution calendar rows used by the themes.
WEEKDAYS: dict[str, tuple[str, ...]] = {
    "en": ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"),
    "pt": ("Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"),
    "de": ("Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"),
    "hi": ("सोम", "मंगल", "बुध", "गुरु", "शुक्र", "शनि", "रवि"),
    "zh": ("周一", "周二", "周三", "周四", "周五", "周六", "周日"),
    "ja": ("月", "火", "水", "木", "金", "土", "日"),
}


def month_name(month: int, lang: str) -> str:
    return MONTHS.get(lang, MONTHS["en"])[(month - 1) % 12]


def weekday_name(index: int, lang: str) -> str:
    """index 0 = Monday."""
    return WEEKDAYS.get(lang, WEEKDAYS["en"])[index % 7]


def fmt_date(value: datetime, lang: str) -> str:
    """Short date: '06 Dec 2026', '06 dez 2026', '2026年12月6日'."""
    if lang in ("zh", "ja"):
        return f"{value.year}年{value.month}月{value.day}日"
    return f"{value.day:02d} {month_name(value.month, lang)} {value.year}"


def fmt_month(iso: str, lang: str) -> str:
    """'Dec 2026' from an ISO timestamp ('' when it does not parse)."""
    try:
        value = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    except ValueError:
        return ""
    if lang in ("zh", "ja"):
        return f"{value.year}年{value.month}月"
    return f"{month_name(value.month, lang)} {value.year}"


AGO: dict[str, dict[str, str]] = {
    "en": {"now": "just now", "min": "{n} min ago", "h": "{n} h ago", "d": "{n} d ago"},
    "pt": {"now": "agora", "min": "há {n} min", "h": "há {n} h", "d": "há {n} d"},
    "de": {"now": "gerade eben", "min": "vor {n} Min.", "h": "vor {n} Std.", "d": "vor {n} T."},
    "hi": {"now": "अभी", "min": "{n} मिनट पहले", "h": "{n} घंटे पहले", "d": "{n} दिन पहले"},
    "zh": {"now": "刚刚", "min": "{n} 分钟前", "h": "{n} 小时前", "d": "{n} 天前"},
    "ja": {"now": "たった今", "min": "{n} 分前", "h": "{n} 時間前", "d": "{n} 日前"},
}


def ago(minutes: int, lang: str) -> str:
    words = AGO.get(lang, AGO["en"])
    if minutes < 2:
        return words["now"]
    if minutes < 60:
        return words["min"].format(n=minutes)
    if minutes < 48 * 60:
        return words["h"].format(n=minutes // 60)
    return words["d"].format(n=minutes // 1440)


# --------------------------------------------------------------------------- width


def is_wide(ch: str) -> bool:
    return unicodedata.east_asian_width(ch) in ("W", "F")


def text_units(text: str) -> float:
    """Width in 'Latin letter' units: CJK counts 2, combining marks 0."""
    total = 0.0
    for ch in text:
        if unicodedata.combining(ch) or unicodedata.category(ch) == "Mn":
            continue
        total += 2 if is_wide(ch) else 1
    return total


def fit(text: str | None, limit: float) -> str:
    """Like base.truncate but measured in text_units, so a CJK line takes about half the characters."""
    text = " ".join((text or "").split())
    if text_units(text) <= limit:
        return text
    out, used = [], 0.0
    for ch in text:
        step = 0 if unicodedata.category(ch) == "Mn" else (2 if is_wide(ch) else 1)
        if used + step > max(1.0, limit - 1):
            break
        out.append(ch)
        used += step
    return "".join(out).rstrip() + "…"


# --------------------------------------------------------------------------- shared strings

COMMON: dict[str, dict[str, Any]] = {
    "en": {
        "metrics": {"commits": "Commits", "prs": "Pull Requests", "issues": "Issues", "stars": "Stars",
                    "forks": "Forks", "repos": "Repositories", "followers": "Followers",
                    "streak": "Streak", "age": "Account age"},
        "err_invalid": ("INVALID USERNAME", "Use a valid GitHub login, e.g. ?user=octocat"),
        "err_slow": ("SLOW DOWN", "Too many new profiles from your address, try again in a minute"),
        "err_404": ("404 // USER NOT FOUND", "@{user} does not exist on GitHub"),
        "err_rate": ("RATE LIMITED", "GitHub API quota reached, the card will be back soon"),
        "err_down": ("GITHUB UNAVAILABLE", "Could not reach GitHub right now, try again later"),
        "visitor_camo": "NOT AVAILABLE ON GITHUB",
        "visitor_local": "LOCAL NETWORK",
        "visitor_unknown": "UNKNOWN LOCATION",
    },
    "pt": {
        "metrics": {"commits": "Commits", "prs": "Pull Requests", "issues": "Issues", "stars": "Estrelas",
                    "forks": "Forks", "repos": "Repositórios", "followers": "Seguidores",
                    "streak": "Sequência", "age": "Idade da conta"},
        "err_invalid": ("USUÁRIO INVÁLIDO", "Use um login válido do GitHub, ex.: ?user=octocat"),
        "err_slow": ("CALMA AÍ", "Muitos perfis novos do seu endereço, tente de novo em um minuto"),
        "err_404": ("404 // USUÁRIO NÃO ENCONTRADO", "@{user} não existe no GitHub"),
        "err_rate": ("LIMITE ATINGIDO", "Cota da API do GitHub esgotada, o card volta em breve"),
        "err_down": ("GITHUB INDISPONÍVEL", "Não foi possível falar com o GitHub agora, tente mais tarde"),
        "visitor_camo": "INDISPONÍVEL NO GITHUB",
        "visitor_local": "REDE LOCAL",
        "visitor_unknown": "LOCAL DESCONHECIDO",
    },
    "de": {
        "metrics": {"commits": "Commits", "prs": "Pull Requests", "issues": "Issues", "stars": "Sterne",
                    "forks": "Forks", "repos": "Repositories", "followers": "Follower",
                    "streak": "Serie", "age": "Kontoalter"},
        "err_invalid": ("UNGÜLTIGER NAME", "Nutze einen gültigen GitHub-Login, z. B. ?user=octocat"),
        "err_slow": ("LANGSAMER", "Zu viele neue Profile von deiner Adresse, versuch es in einer Minute"),
        "err_404": ("404 // NICHT GEFUNDEN", "@{user} gibt es auf GitHub nicht"),
        "err_rate": ("LIMIT ERREICHT", "GitHub-API-Kontingent erschöpft, die Karte kommt bald zurück"),
        "err_down": ("GITHUB NICHT ERREICHBAR", "GitHub ist gerade nicht erreichbar, versuch es später"),
        "visitor_camo": "AUF GITHUB NICHT VERFÜGBAR",
        "visitor_local": "LOKALES NETZ",
        "visitor_unknown": "UNBEKANNTER ORT",
    },
    "hi": {
        "metrics": {"commits": "कमिट", "prs": "पुल रिक्वेस्ट", "issues": "इश्यू", "stars": "स्टार",
                    "forks": "फ़ोर्क", "repos": "रिपॉज़िटरी", "followers": "फ़ॉलोअर",
                    "streak": "स्ट्रीक", "age": "अकाउंट की उम्र"},
        "err_invalid": ("अमान्य यूज़रनेम", "मान्य GitHub लॉगिन डालें, जैसे ?user=octocat"),
        "err_slow": ("थोड़ा रुकें", "आपके पते से बहुत सारी नई प्रोफ़ाइल, एक मिनट बाद कोशिश करें"),
        "err_404": ("404 // यूज़र नहीं मिला", "@{user} GitHub पर मौजूद नहीं है"),
        "err_rate": ("सीमा पूरी", "GitHub API कोटा ख़त्म, कार्ड जल्द लौटेगा"),
        "err_down": ("GITHUB उपलब्ध नहीं", "अभी GitHub से संपर्क नहीं हो सका, बाद में कोशिश करें"),
        "visitor_camo": "GITHUB पर उपलब्ध नहीं",
        "visitor_local": "लोकल नेटवर्क",
        "visitor_unknown": "अज्ञात स्थान",
    },
    "zh": {
        "metrics": {"commits": "提交", "prs": "拉取请求", "issues": "议题", "stars": "星标",
                    "forks": "复刻", "repos": "仓库", "followers": "关注者",
                    "streak": "连续天数", "age": "账号年龄"},
        "err_invalid": ("用户名无效", "请使用有效的 GitHub 用户名，例如 ?user=octocat"),
        "err_slow": ("请稍候", "来自你地址的新资料过多，请一分钟后再试"),
        "err_404": ("404 // 用户不存在", "GitHub 上没有 @{user}"),
        "err_rate": ("已达上限", "GitHub API 配额已用完，卡片很快恢复"),
        "err_down": ("GITHUB 不可用", "暂时无法连接 GitHub，请稍后再试"),
        "visitor_camo": "GITHUB 中不可用",
        "visitor_local": "本地网络",
        "visitor_unknown": "未知位置",
    },
    "ja": {
        "metrics": {"commits": "コミット", "prs": "プルリク", "issues": "Issue", "stars": "スター",
                    "forks": "フォーク", "repos": "リポジトリ", "followers": "フォロワー",
                    "streak": "連続記録", "age": "アカウント歴"},
        "err_invalid": ("無効なユーザー名", "有効な GitHub ログインを使ってください（例: ?user=octocat）"),
        "err_slow": ("少し待って", "あなたのアドレスから新しいプロフィールが多すぎます。1 分後に再試行してください"),
        "err_404": ("404 // ユーザーが見つかりません", "@{user} は GitHub に存在しません"),
        "err_rate": ("制限に到達", "GitHub API の上限に達しました。カードはまもなく戻ります"),
        "err_down": ("GITHUB に接続できません", "現在 GitHub に接続できません。後でもう一度お試しください"),
        "visitor_camo": "GITHUB では利用不可",
        "visitor_local": "ローカルネットワーク",
        "visitor_unknown": "不明な場所",
    },
}


def common(lang: str) -> dict[str, Any]:
    return pick(COMMON, lang)
