"""Candy Pink theme: a pastel "sweet dev diary" dashboard (pearl-bead frame, glossy cards,
glitter script name, bows, hearts, sparkles, sakura petals, cupcakes and candy-stripe bars).

Only generic decorative elements are drawn: no brands, mascots, characters, people or animals.
"""

from __future__ import annotations

import math
import unicodedata
from dataclasses import dataclass
from datetime import date, timedelta

from ..i18n import pick, weekday_name
from ..models import UserStats
from .base import fit_name, name_of, name_width  # never cut the owner's name or login
from .base import SANS, RenderOptions, Theme, esc, fmt_compact, fmt_int, svg_document

SCRIPT = "'Brush Script MT','Segoe Script','Lucida Handwriting',cursive"
ROUND = "'Nunito','Quicksand','Varela Round','Trebuchet MS'," + SANS
LATIN_LANGS = frozenset({"pt", "en", "de"})  # script font + letter-spacing only make sense for these

TEXT: dict[str, dict[str, str]] = {
    "en": {
        "title": "Sweet Dev Diary",
        "k_commits": "Commits", "k_prs": "Pull requests", "k_issues": "Issues", "k_stars": "Stars",
        "k_forks": "Forks", "k_followers": "Followers",
        "h_commits": "made with love", "h_prs": "opened", "h_issues": "opened", "h_stars": "collected",
        "h_forks": "shared", "h_followers": "besties",
        "top_repos": "Favorite repos", "ranked": "ranked by stars · top {n}",
        "col_name": "Name", "col_lang": "Language", "col_stars": "Stars", "col_forks": "Forks",
        "showing": "Showing 1–{n} of {total} lovely repositories",
        "no_repos": "No public repos yet", "no_repos_hint": "Your sweetest projects will bloom here.",
        "languages": "Languages", "by_bytes": "by bytes",
        "no_lang": "No languages yet", "no_lang_hint": "Push some code to fill the bakery!",
        "insights": "Profile charms", "cur_streak": "Current streak", "long_streak": "Longest streak",
        "contrib_12": "Contributions (12 mo)", "repos": "Repositories", "account_age": "Account age",
        "n_day": "{n} day", "n_days": "{n} days", "n_year": "{n} year", "n_years": "{n} years",
        "activity": "Activity", "last_12w": "· 12 wks",
        "no_activity": "No recent activity", "no_activity_hint": "Your heart garden is waiting to bloom.",
        "total": "Total", "active_days": "Active days", "busiest": "Busiest day", "less": "Less", "more": "More",
        "by_weekday": "Contributions by weekday", "peak": "peak", "no_contrib": "No contributions yet",
        "svg_title": "Kawaii GitHub stats of @{user}", "desc": "{name}: {commits} commits, {stars} stars",
        "desc_top": ", top {n} repositories",
        "visitor": "Sweet visitor from {label}", "hello": "hi!", "oops": "Oh no!",
    },
    "pt": {
        "title": "Diário Dev Fofo",
        "k_commits": "Commits", "k_prs": "Pull requests", "k_issues": "Issues", "k_stars": "Estrelas",
        "k_forks": "Forks", "k_followers": "Seguidores",
        "h_commits": "feitos com amor", "h_prs": "abertos", "h_issues": "abertas", "h_stars": "colecionadas",
        "h_forks": "compartilhados", "h_followers": "amizades",
        "top_repos": "Repositórios favoritos", "ranked": "por estrelas · top {n}",
        "col_name": "Nome", "col_lang": "Linguagem", "col_stars": "Estrelas", "col_forks": "Forks",
        "showing": "Mostrando 1–{n} de {total} repositórios queridos",
        "no_repos": "Nenhum repositório público ainda", "no_repos_hint": "Seus projetos mais fofos vão florescer aqui.",
        "languages": "Linguagens", "by_bytes": "por bytes",
        "no_lang": "Nenhuma linguagem ainda", "no_lang_hint": "Envie um pouco de código para encher a confeitaria!",
        "insights": "Charmes do perfil", "cur_streak": "Sequência atual", "long_streak": "Maior sequência",
        "contrib_12": "Contribuições (12 meses)", "repos": "Repositórios", "account_age": "Idade da conta",
        "n_day": "{n} dia", "n_days": "{n} dias", "n_year": "{n} ano", "n_years": "{n} anos",
        "activity": "Atividade", "last_12w": "· 12 sem.",
        "no_activity": "Nenhuma atividade recente", "no_activity_hint": "Seu jardim de corações está esperando florescer.",
        "total": "Total", "active_days": "Dias ativos", "busiest": "Dia mais cheio", "less": "Menos", "more": "Mais",
        "by_weekday": "Contribuições por dia da semana", "peak": "pico", "no_contrib": "Nenhuma contribuição ainda",
        "svg_title": "Estatísticas fofas do GitHub de @{user}", "desc": "{name}: {commits} commits, {stars} estrelas",
        "desc_top": ", top {n} repositórios",
        "visitor": "Visita fofa de: {label}", "hello": "oi!", "oops": "Ops!",
    },
    "de": {
        "title": "Süßes Dev-Tagebuch",
        "k_commits": "Commits", "k_prs": "Pull Requests", "k_issues": "Issues", "k_stars": "Sterne",
        "k_forks": "Forks", "k_followers": "Follower",
        "h_commits": "mit Liebe", "h_prs": "eröffnet", "h_issues": "eröffnet", "h_stars": "gesammelt",
        "h_forks": "geteilt", "h_followers": "Lieblinge",
        "top_repos": "Lieblings-Repos", "ranked": "nach Sternen · Top {n}",
        "col_name": "Name", "col_lang": "Sprache", "col_stars": "Sterne", "col_forks": "Forks",
        "showing": "Zeige 1–{n} von {total} süßen Repositories",
        "no_repos": "Noch keine öffentlichen Repos", "no_repos_hint": "Deine süßesten Projekte blühen hier auf.",
        "languages": "Sprachen", "by_bytes": "nach Bytes",
        "no_lang": "Noch keine Sprachen", "no_lang_hint": "Pushe etwas Code, um die Konditorei zu füllen!",
        "insights": "Profil-Glitzer", "cur_streak": "Aktuelle Serie", "long_streak": "Längste Serie",
        "contrib_12": "Beiträge (12 Mon.)", "repos": "Repositories", "account_age": "Kontoalter",
        "n_day": "{n} Tag", "n_days": "{n} Tage", "n_year": "{n} Jahr", "n_years": "{n} Jahre",
        "activity": "Aktivität", "last_12w": "· 12 Wo.",
        "no_activity": "Keine aktuelle Aktivität", "no_activity_hint": "Dein Herzgarten wartet aufs Blühen.",
        "total": "Gesamt", "active_days": "Aktive Tage", "busiest": "Stärkster Tag", "less": "Weniger", "more": "Mehr",
        "by_weekday": "Beiträge nach Wochentag", "peak": "Spitze", "no_contrib": "Noch keine Beiträge",
        "svg_title": "Süße GitHub-Statistiken von @{user}", "desc": "{name}: {commits} Commits, {stars} Sterne",
        "desc_top": ", Top {n} Repositories",
        "visitor": "Süßer Besuch aus: {label}", "hello": "hallo!", "oops": "Oh nein!",
    },
    "hi": {
        "title": "प्यारी डेव डायरी",
        "k_commits": "कमिट", "k_prs": "पुल रिक्वेस्ट", "k_issues": "इश्यू", "k_stars": "स्टार",
        "k_forks": "फ़ोर्क", "k_followers": "फ़ॉलोअर",
        "h_commits": "प्यार से बने", "h_prs": "खोले गए", "h_issues": "खोले गए", "h_stars": "जमा किए",
        "h_forks": "शेयर हुए", "h_followers": "प्यारे दोस्त",
        "top_repos": "पसंदीदा रिपॉज़िटरी", "ranked": "स्टार के क्रम में · टॉप {n}",
        "col_name": "नाम", "col_lang": "भाषा", "col_stars": "स्टार", "col_forks": "फ़ोर्क",
        "showing": "{total} प्यारी रिपॉज़िटरी में से 1–{n}",
        "no_repos": "अभी कोई सार्वजनिक रिपॉज़िटरी नहीं", "no_repos_hint": "आपके सबसे प्यारे प्रोजेक्ट यहाँ खिलेंगे।",
        "languages": "भाषाएँ", "by_bytes": "बाइट के हिसाब से",
        "no_lang": "अभी कोई भाषा नहीं", "no_lang_hint": "बेकरी भरने के लिए थोड़ा कोड पुश करें!",
        "insights": "प्रोफ़ाइल की झलक", "cur_streak": "मौजूदा स्ट्रीक", "long_streak": "सबसे लंबी स्ट्रीक",
        "contrib_12": "योगदान (12 माह)", "repos": "रिपॉज़िटरी", "account_age": "अकाउंट की उम्र",
        "n_day": "{n} दिन", "n_days": "{n} दिन", "n_year": "{n} साल", "n_years": "{n} साल",
        "activity": "गतिविधि", "last_12w": "· 12 सप्ताह",
        "no_activity": "हाल में कोई गतिविधि नहीं", "no_activity_hint": "आपका दिलों का बगीचा खिलने का इंतज़ार कर रहा है।",
        "total": "कुल", "active_days": "सक्रिय दिन", "busiest": "सबसे व्यस्त दिन", "less": "कम", "more": "ज़्यादा",
        "by_weekday": "सप्ताह के दिन के अनुसार योगदान", "peak": "शिखर", "no_contrib": "अभी कोई योगदान नहीं",
        "svg_title": "@{user} के प्यारे GitHub आँकड़े", "desc": "{name}: {commits} कमिट, {stars} स्टार",
        "desc_top": ", टॉप {n} रिपॉज़िटरी",
        "visitor": "प्यारे मेहमान: {label}", "hello": "नमस्ते!", "oops": "अरे!",
    },
    "zh": {
        "title": "甜心开发日记",
        "k_commits": "提交", "k_prs": "拉取请求", "k_issues": "议题", "k_stars": "星标",
        "k_forks": "复刻", "k_followers": "关注者",
        "h_commits": "用爱制作", "h_prs": "已发起", "h_issues": "已提出", "h_stars": "已收集",
        "h_forks": "被分享", "h_followers": "好朋友",
        "top_repos": "最爱的仓库", "ranked": "按星标排序 · 前 {n}",
        "col_name": "名称", "col_lang": "语言", "col_stars": "星标", "col_forks": "复刻",
        "showing": "显示 {total} 个可爱仓库中的 1–{n}",
        "no_repos": "还没有公开仓库", "no_repos_hint": "你最可爱的项目会在这里绽放。",
        "languages": "语言", "by_bytes": "按字节",
        "no_lang": "还没有语言数据", "no_lang_hint": "推送一些代码，把甜品店装满吧！",
        "insights": "个人魅力", "cur_streak": "当前连续", "long_streak": "最长连续",
        "contrib_12": "贡献（12 个月）", "repos": "仓库", "account_age": "账号年龄",
        "n_day": "{n} 天", "n_days": "{n} 天", "n_year": "{n} 年", "n_years": "{n} 年",
        "activity": "动态", "last_12w": "· 12 周",
        "no_activity": "最近没有动态", "no_activity_hint": "你的爱心花园正等着开花。",
        "total": "总计", "active_days": "活跃天数", "busiest": "最忙的一天", "less": "少", "more": "多",
        "by_weekday": "按星期的贡献", "peak": "高峰", "no_contrib": "还没有贡献",
        "svg_title": "@{user} 的可爱 GitHub 统计", "desc": "{name}：{commits} 次提交，{stars} 个星标",
        "desc_top": "，前 {n} 个仓库",
        "visitor": "可爱的访客来自：{label}", "hello": "你好！", "oops": "哎呀！",
    },
    "ja": {
        "title": "ゆめかわ開発日記",
        "k_commits": "コミット", "k_prs": "プルリク", "k_issues": "Issue", "k_stars": "スター",
        "k_forks": "フォーク", "k_followers": "フォロワー",
        "h_commits": "愛をこめて", "h_prs": "作成", "h_issues": "作成", "h_stars": "あつめた",
        "h_forks": "シェア", "h_followers": "なかよし",
        "top_repos": "お気に入りリポジトリ", "ranked": "スター順 · 上位 {n}",
        "col_name": "名前", "col_lang": "言語", "col_stars": "スター", "col_forks": "フォーク",
        "showing": "かわいいリポジトリ {total} 件中 1–{n} 件",
        "no_repos": "公開リポジトリはまだありません", "no_repos_hint": "いちばんかわいいプロジェクトがここに咲くよ。",
        "languages": "言語", "by_bytes": "バイト数順",
        "no_lang": "言語データはまだないよ", "no_lang_hint": "コードをプッシュしてお菓子屋さんをいっぱいにしよう！",
        "insights": "プロフィールのきらめき", "cur_streak": "現在の連続記録", "long_streak": "最長の連続記録",
        "contrib_12": "貢献（12か月）", "repos": "リポジトリ", "account_age": "アカウント歴",
        "n_day": "{n} 日", "n_days": "{n} 日", "n_year": "{n} 年", "n_years": "{n} 年",
        "activity": "アクティビティ", "last_12w": "· 12 週",
        "no_activity": "最近のアクティビティなし", "no_activity_hint": "ハートの花壇が咲くのを待ってるよ。",
        "total": "合計", "active_days": "活動日数", "busiest": "いちばん忙しい日", "less": "少", "more": "多",
        "by_weekday": "曜日別コントリビューション", "peak": "ピーク", "no_contrib": "まだコントリビューションなし",
        "svg_title": "@{user} のかわいい GitHub 統計", "desc": "{name}：コミット {commits} 件、スター {stars} 個",
        "desc_top": "、上位 {n} リポジトリ",
        "visitor": "かわいい訪問者: {label}", "hello": "やっほー！", "oops": "あれれ？",
    },
}


@dataclass(frozen=True)
class Palette:
    bg_top: str
    bg_bot: str
    panel: str
    card_top: str
    card_bot: str
    stroke: str
    text: str
    sub: str
    accent: str
    lilac: str
    link: str
    gold: str
    track: str
    row_hi: str
    band: str
    name: tuple[str, str, str]
    candy: tuple[str, str]
    pearl: tuple[str, str, str]
    heat: tuple[str, str, str, str]
    dot: str
    petal: str
    shadow: str
    shadow_op: str
    scoops: tuple[str, str, str, str]
    error: str


LIGHT = Palette(
    bg_top="#FFE6F0", bg_bot="#FFD0E2", panel="#FFF2F7", card_top="#FFFBFD", card_bot="#FFE8F1",
    stroke="#F5B0CD", text="#7A2950", sub="#B05A88", accent="#FF4F98", lilac="#A77BE0", link="#8B57D3",
    gold="#E7A93B", track="#FFE0EC", row_hi="#FFE3EF", band="#FFEDF4",
    name=("#FF9BCB", "#FF3D8B", "#B07BFF"), candy=("#FF7FB5", "#FFFFFF"),
    pearl=("#FFFFFF", "#FBE4EF", "#DDAFC5"), heat=("#FFC4DC", "#FF96C2", "#FF5FA2", "#E7337F"),
    dot="#F2B5CE", petal="#FFB3D0", shadow="#E27AA9", shadow_op=".28",
    scoops=("#FFB6D5", "#C9B5FF", "#BDEBD8", "#FFE6A8"), error="#E5336F",
)
DARK = Palette(
    bg_top="#2E1029", bg_bot="#1B0919", panel="#371432", card_top="#4A1B40", card_bot="#33112E",
    stroke="#80406F", text="#FFE3F0", sub="#E3A8C8", accent="#FF7DB8", lilac="#C9A2FF", link="#DDBDFF",
    gold="#F3C567", track="#52204A", row_hi="#5A2350", band="#41183A",
    name=("#FFD2E6", "#FF6FB0", "#F3C567"), candy=("#FF6FB0", "#FFE0EE"),
    pearl=("#FFF8F0", "#EBC9D6", "#9E7189"), heat=("#74305F", "#A93F84", "#E35A9F", "#FF8FC7"),
    dot="#653058", petal="#FF9CC8", shadow="#000000", shadow_op=".45",
    scoops=("#FF9CC8", "#C9A2FF", "#9FE0C6", "#F3C567"), error="#FF6F9F",
)

# symbol shapes in unit coordinates (drawn through <use>, colored with the color= attribute)
HEART_D = ("M0,-.55C0,-1.05 -1,-1.05 -1,-.3C-1,.3 -.3,.6 0,.95C.3,.6 1,.3 1,-.3C1,-1.05 0,-1.05 0,-.55Z")
SPARKLE_D = "M0,-1C.12,-.12 .12,-.12 1,0C.12,.12 .12,.12 0,1C-.12,.12 -.12,.12 -1,0C-.12,-.12 -.12,-.12 0,-1Z"
PETAL_D = "M0,.9C-.75,.35 -.6,-.75 -.18,-.9L0,-.68L.18,-.9C.6,-.75 .75,.35 0,.9Z"


def _glyph(ch: str) -> float:
    """Approximate advance of one glyph, in em (CJK full width, Devanagari matras ~0)."""
    cat = unicodedata.category(ch)
    if cat == "Mn":
        return 0.0
    if cat == "Mc":
        return 0.3
    if 0x0900 <= ord(ch) <= 0x097F:
        return 0.64
    if ord(ch) > 0x2E80:
        return 1.0
    if ch in "iljtf.,:;'|!()[] ":
        return 0.3
    if ch in "mwMW@%":
        return 0.92
    if ch.isupper() or ch.isdigit() or ch in "&#$?":
        return 0.66
    return 0.54


def _script_glyph(ch: str) -> float:
    """Handwriting fonts are much more even than sans: narrow letters (i, t, l) are about as wide as the rest."""
    if ch == " ":
        return 0.3
    if ch in ".,:;'|!·":
        return 0.25
    if ch.isupper():
        return 0.72
    return _glyph(ch) if ord(ch) > 0x2E80 or 0x0900 <= ord(ch) <= 0x097F else 0.58


def _text_w(text: str, size: float, bold: bool = False, script: bool = False) -> float:
    glyph = _script_glyph if script else _glyph
    return sum(glyph(ch) for ch in text) * size * (1.07 if bold else 1.0)


def _fit(text: str | None, max_px: float, size: float, bold: bool = False, script: bool = False) -> str:
    """Truncate by estimated rendered width, so wide glyphs (W, M, CJK) never overflow."""
    text = " ".join((text or "").split())
    glyph = _script_glyph if script else _glyph
    budget = max(0.0, max_px) / (size * (1.07 if bold else 1.0))
    used = 0.0
    for i, ch in enumerate(text):
        used += glyph(ch)
        if used > budget:
            return text[: max(1, i - 1)].rstrip() + "…"
    return text


def _mix(color: str, other: str, t: float) -> str:
    """Blend two #RRGGBB colors (t=0 -> color, t=1 -> other); bad input falls back to `other`."""
    try:
        a = [int(color.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
        b = [int(other.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    except ValueError:
        return other
    if len(color.lstrip("#")) != 6:
        return other
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(a, b))


def _safe_color(color: str, fallback: str) -> str:
    c = (color or "").strip()
    if len(c) == 7 and c[0] == "#" and all(ch in "0123456789abcdefABCDEF" for ch in c[1:]):
        return c
    return fallback


def _use(sym: str, cx: float, cy: float, size: float, color: str = "", extra: str = "") -> str:
    col = f' color="{color}"' if color else ""
    return (f'<use href="#{sym}" x="{cx - size / 2:.1f}" y="{cy - size / 2:.1f}" width="{size:.1f}" '
            f'height="{size:.1f}"{col}{extra}/>')


def _heart_path(cx: float, cy: float, s: float) -> str:
    """HEART_D scaled to absolute coordinates (for clip paths and outlines)."""
    out, num = [], ""
    tokens: list[str] = []
    for ch in HEART_D + " ":
        if ch in "MCZ":
            if num:
                tokens.append(num)
                num = ""
            tokens.append(ch)
        elif ch in " ,":
            if num:
                tokens.append(num)
                num = ""
        elif ch == "-" and num:
            tokens.append(num)
            num = ch
        else:
            num += ch
    is_x = True
    for tok in tokens:
        if tok in "MCZ":
            out.append(tok)
            is_x = True
            continue
        v = float(tok)
        out.append(f"{cx + v * s:.1f}" if is_x else f"{cy + v * s:.1f}")
        out.append("," if is_x else " ")
        is_x = not is_x
    return "".join(out).replace(" Z", "Z").strip()


def _week_cells(stats: UserStats) -> tuple[list[tuple[int, int, int]], int]:
    """(column, weekday row, count) for every day of recent_activity, one column per week."""
    activity = stats.recent_activity
    try:
        end = date.fromisoformat(stats.recent_activity_end) if stats.recent_activity_end else date.today()
    except ValueError:
        end = date.today()
    start = end - timedelta(days=len(activity) - 1)
    first_monday = start - timedelta(days=start.weekday())
    cells = []
    for i, count in enumerate(activity):
        day = start + timedelta(days=i)
        cells.append(((day - first_monday).days // 7, day.weekday(), count))
    columns = max((c[0] for c in cells), default=0) + 1
    return cells, columns


def symbols(pal: Palette) -> str:
    """Reusable ornaments: heart, bow, sparkle, crown, strawberry, cupcake, ice cream, petal, pearl."""
    hl = 'fill="#FFFFFF" fill-opacity=".7"'
    return (
        f'<radialGradient id="kpPearl" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="{pal.pearl[0]}"/>'
        f'<stop offset=".55" stop-color="{pal.pearl[1]}"/><stop offset="1" stop-color="{pal.pearl[2]}"/></radialGradient>'
        # every heart beats: a double thump, then a rest (the same beat for all, like one heartbeat)
        "<style>.khb{transform-box:fill-box;transform-origin:center;animation:khb 1.6s ease-in-out infinite}"
        "@keyframes khb{0%,40%,100%{transform:scale(1)}12%{transform:scale(1.2)}24%{transform:scale(.96)}"
        "32%{transform:scale(1.12)}}</style>"
        f'<symbol id="kh" viewBox="-1.1 -1.1 2.2 2.2" overflow="visible"><g class="khb"><path d="{HEART_D}" fill="currentColor"/>'
        f'<ellipse cx="-.48" cy="-.5" rx=".24" ry=".13" transform="rotate(-38 -.48 -.5)" {hl}/></g></symbol>'
        f'<symbol id="kho" viewBox="-1.1 -1.1 2.2 2.2" overflow="visible"><path d="{HEART_D}" fill="none" '
        'stroke="currentColor" stroke-width=".16"/></symbol>'
        '<symbol id="kb" viewBox="-1.25 -1.1 2.5 2.2" overflow="visible">'
        '<path d="M-.12,.12L-.62,.98L-.36,.86L-.2,1.06L.06,.2Z M.12,.12L.62,.98L.36,.86L.2,1.06L-.06,.2Z" fill="currentColor"/>'
        '<path d="M-.12,.12L-.62,.98L-.36,.86L-.2,1.06L.06,.2Z M.12,.12L.62,.98L.36,.86L.2,1.06L-.06,.2Z" fill="#000" fill-opacity=".14"/>'
        '<path d="M0,0C-.35,-.75 -1.2,-.7 -1.15,0C-1.2,.7 -.35,.75 0,0Z M0,0C.35,-.75 1.2,-.7 1.15,0C1.2,.7 .35,.75 0,0Z" fill="currentColor"/>'
        '<path d="M-.2,0C-.4,-.35 -.8,-.35 -.85,0 M.2,0C.4,-.35 .8,-.35 .85,0" fill="none" stroke="#000" stroke-opacity=".16" stroke-width=".07"/>'
        f'<ellipse cx="-.72" cy="-.28" rx=".22" ry=".1" transform="rotate(-20 -.72 -.28)" {hl}/>'
        f'<ellipse cx=".62" cy="-.3" rx=".16" ry=".08" transform="rotate(20 .62 -.3)" {hl}/>'
        '<rect x="-.24" y="-.27" width=".48" height=".54" rx=".2" fill="currentColor"/>'
        '<rect x="-.24" y="-.27" width=".48" height=".54" rx=".2" fill="#000" fill-opacity=".12"/>'
        '<ellipse cx="-.06" cy="-.12" rx=".09" ry=".06" fill="#FFFFFF" fill-opacity=".75"/></symbol>'
        f'<symbol id="ks" viewBox="-1 -1 2 2" overflow="visible"><path d="{SPARKLE_D}" fill="currentColor"/></symbol>'
        '<symbol id="kc" viewBox="-1.1 -1.1 2.2 2.2" overflow="visible">'
        '<path d="M-.9,.5L-1,-.45L-.45,.02L0,-.72L.45,.02L1,-.45L.9,.5Z" fill="currentColor"/>'
        '<rect x="-.92" y=".42" width="1.84" height=".32" rx=".1" fill="currentColor"/>'
        '<rect x="-.92" y=".42" width="1.84" height=".32" rx=".1" fill="#000" fill-opacity=".12"/>'
        '<circle cx="-1" cy="-.5" r=".14" fill="#FF7FB5"/><circle cx="0" cy="-.78" r=".16" fill="#FF7FB5"/>'
        '<circle cx="1" cy="-.5" r=".14" fill="#FF7FB5"/><circle cx="0" cy=".58" r=".11" fill="#B07BFF"/>'
        '<circle cx="-.5" cy=".58" r=".08" fill="#FFFFFF"/><circle cx=".5" cy=".58" r=".08" fill="#FFFFFF"/>'
        f'<path d="M-.7,.3L-.75,-.1L-.45,.15Z" {hl}/></symbol>'
        '<symbol id="kst" viewBox="-1.1 -1.1 2.2 2.2" overflow="visible">'
        '<path d="M0,1C-.95,.42 -.95,-.52 -.45,-.56C-.2,-.6 .2,-.6 .45,-.56C.95,-.52 .95,.42 0,1Z" fill="currentColor"/>'
        + "".join(f'<ellipse cx="{x}" cy="{y}" rx=".05" ry=".08" fill="#FFF3B8"/>'
                  for x, y in ((-.4, -.25), (0, -.3), (.4, -.25), (-.25, .1), (.25, .1), (0, .45), (-.5, .15), (.5, .15)))
        + '<path d="M-.55,-.6L-.2,-.72L0,-1L.2,-.72L.55,-.6L.15,-.48L0,-.36L-.15,-.48Z" fill="#7CCB8A"/>'
        f'<ellipse cx="-.45" cy="-.2" rx=".14" ry=".24" transform="rotate(25 -.45 -.2)" {hl}/></symbol>'
        '<symbol id="kcup" viewBox="-1.1 -1.1 2.2 2.2" overflow="visible">'
        '<path d="M-.7,.08L.7,.08L.48,1L-.48,1Z" fill="#F7A3C6"/>'
        '<path d="M-.4,.08L-.28,1M0,.08L0,1M.4,.08L.28,1" stroke="#FFFFFF" stroke-opacity=".7" stroke-width=".07"/>'
        '<path d="M-.85,.15C-1.05,-.2 -.65,-.45 -.45,-.38C-.45,-.85 .45,-.85 .45,-.38C.65,-.45 1.05,-.2 .85,.15Z" fill="currentColor"/>'
        '<path d="M-.6,-.12C-.3,.02 .3,.02 .6,-.12" fill="none" stroke="#FFFFFF" stroke-opacity=".55" stroke-width=".08"/>'
        '<rect x="-.45" y="-.42" width=".16" height=".05" rx=".02" fill="#FFF3B8" transform="rotate(30 -.37 -.4)"/>'
        '<rect x=".25" y="-.3" width=".16" height=".05" rx=".02" fill="#FFFFFF" transform="rotate(-30 .33 -.28)"/>'
        '<rect x="-.1" y="-.15" width=".16" height=".05" rx=".02" fill="#B9E8FF" transform="rotate(60 -.02 -.13)"/>'
        '<circle cx="0" cy="-.82" r=".19" fill="#E8336D"/><circle cx="-.06" cy="-.88" r=".05" fill="#FFFFFF"/></symbol>'
        '<symbol id="kice" viewBox="-1.1 -1.1 2.2 2.2" overflow="visible">'
        '<path d="M-.5,-.05L.5,-.05L0,1.08Z" fill="#E9B872"/>'
        '<path d="M-.32,-.05L.18,.62M0,-.05L.33,.38M.32,-.05L-.18,.62M0,-.05L-.33,.38" stroke="#C88F47" stroke-width=".06"/>'
        '<circle cx="0" cy="-.4" r=".58" fill="currentColor"/>'
        '<path d="M-.58,-.3C-.5,0 -.3,.05 -.25,-.05C-.2,.12 0,.12 .05,-.05C.15,.1 .4,.05 .58,-.3Z" fill="currentColor"/>'
        f'<ellipse cx="-.22" cy="-.66" rx=".17" ry=".09" transform="rotate(-25 -.22 -.66)" {hl}/></symbol>'
        f'<symbol id="kpt" viewBox="-1 -1 2 2" overflow="visible"><path d="{PETAL_D}" fill="currentColor"/>'
        '<path d="M0,.7L0,-.3" stroke="#FFFFFF" stroke-opacity=".55" stroke-width=".07"/></symbol>'
    )


def pearl_frame(x: float, y: float, w: float, h: float, r: float, size: float = 4.4, gap: float = 1.6) -> str:
    """Beads along a rounded rectangle (x, y, w, h, corner radius r)."""
    straight_w, straight_h = w - 2 * r, h - 2 * r
    arc = math.pi * r / 2
    total = 2 * straight_w + 2 * straight_h + 4 * arc
    n = max(8, round(total / (2 * size + gap)))
    out = []
    for i in range(n):
        s = i * total / n
        segs = [("top", straight_w), ("tr", arc), ("right", straight_h), ("br", arc),
                ("bottom", straight_w), ("bl", arc), ("left", straight_h), ("tl", arc)]
        for name, length in segs:
            if s <= length:
                break
            s -= length
        if name == "top":
            px, py = x + r + s, y
        elif name == "right":
            px, py = x + w, y + r + s
        elif name == "bottom":
            px, py = x + w - r - s, y + h
        elif name == "left":
            px, py = x, y + h - r - s
        else:
            a = s / r
            cx, cy, start = {"tr": (x + w - r, y + r, -math.pi / 2), "br": (x + w - r, y + h - r, 0),
                             "bl": (x + r, y + h - r, math.pi / 2), "tl": (x + r, y + r, math.pi)}[name]
            px, py = cx + r * math.cos(start + a), cy + r * math.sin(start + a)
        out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{size}"/>')
    return f'<g fill="url(#kpPearl)" stroke="#000" stroke-opacity=".06" stroke-width=".6">{"".join(out)}</g>'


class KawaiiPinkTheme(Theme):
    id = "kawaii_pink"
    name = "Candy Pink"
    group = "cute"
    description = ("Painel fofo em tons pastel: moldura de pérolas, cards brilhantes, nome em letra cursiva com glitter, "
                   "laços, corações, estrelinhas e pétalas. layout=full traz top 10 com barras de bala, linguagens em "
                   "cupcakes, heatmap de corações e dias da semana em sorvetes.")
    modes = ("light", "dark")
    default_mode = "light"
    layouts = ("compact", "full")

    width = 800

    # ------------------------------------------------------------------ basics

    def _palette(self, opts: RenderOptions) -> Palette:
        return LIGHT if opts.mode == "light" else DARK

    def _style(self, pal: Palette) -> str:
        return (
            f".r{{font-family:{ROUND}}}.sc{{font-family:{SCRIPT}}}.t{{fill:{pal.text}}}.sb{{fill:{pal.sub}}}"
            f".ac{{fill:{pal.accent}}}.lk{{fill:{pal.link}}}"
            ".in{animation:in .6s ease-out both}@keyframes in{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}"
            ".grow{transform-box:fill-box;transform-origin:left;animation:grow 1s ease-out both}"
            "@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
            ".up{transform-box:fill-box;transform-origin:bottom;animation:up .9s ease-out both}"
            "@keyframes up{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
            ".pop{transform-box:fill-box;transform-origin:center;animation:pop .5s ease-out both}"
            "@keyframes pop{from{opacity:0;transform:scale(.3)}to{opacity:1;transform:scale(1)}}"
            ".tw{transform-box:fill-box;transform-origin:center;animation:tw 2.4s ease-in-out infinite}"
            "@keyframes tw{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.35;transform:scale(.6)}}"
            ".fl{animation:fl 9s ease-in-out infinite}"
            "@keyframes fl{0%,100%{transform:translate(0,0) rotate(0)}50%{transform:translate(10px,14px) rotate(25deg)}}"
            ".bob{transform-box:fill-box;transform-origin:center;animation:bob 3s ease-in-out infinite}"
            "@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-3px)}}"
        )

    def _defs(self, pal: Palette, extra: str = "") -> str:
        a, b = pal.candy
        return (
            "<defs>"
            f'<linearGradient id="kpBg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{pal.bg_top}"/>'
            f'<stop offset="1" stop-color="{pal.bg_bot}"/></linearGradient>'
            f'<linearGradient id="kpCard" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{pal.card_top}"/>'
            f'<stop offset="1" stop-color="{pal.card_bot}"/></linearGradient>'
            f'<linearGradient id="kpName" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{pal.name[0]}"/>'
            f'<stop offset=".5" stop-color="{pal.name[1]}"/><stop offset="1" stop-color="{pal.name[2]}"/></linearGradient>'
            f'<linearGradient id="kpVal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{pal.accent}"/>'
            f'<stop offset="1" stop-color="{pal.lilac}"/></linearGradient>'
            '<linearGradient id="kpGloss" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".75"/>'
            '<stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>'
            f'<pattern id="kpCandy" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<rect width="9" height="9" fill="{a}"/><rect width="4" height="9" fill="{b}" fill-opacity=".85"/></pattern>'
            '<pattern id="kpGlit" width="7" height="7" patternUnits="userSpaceOnUse">'
            '<circle cx="1.5" cy="1.5" r=".75" fill="#FFFFFF"/><circle cx="5" cy="4.6" r=".55" fill="#FFFFFF" fill-opacity=".8"/>'
            '<circle cx="4.2" cy="1" r=".35" fill="#FFF6C8"/></pattern>'
            '<filter id="kpSh" x="-10%" y="-10%" width="120%" height="140%">'
            f'<feDropShadow dx="0" dy="2" stdDeviation="2.2" flood-color="{pal.shadow}" flood-opacity="{pal.shadow_op}"/></filter>'
            f"{symbols(pal)}{extra}</defs>"
        )

    def _latin(self, lang: str) -> bool:
        return lang in LATIN_LANGS

    def _heading(self, x: float, y: float, text: str, max_px: float, lang: str, anchor: str = "start",
                 size: float = 15) -> str:
        """Card title: glitter script for Latin languages, rounded bold for Devanagari / CJK."""
        anchor_attr = f' text-anchor="{anchor}"' if anchor != "start" else ""
        if self._latin(lang):
            px = size * 1.3
            while px > size * 1.02 and _text_w(text, px, script=True) > max_px:
                px -= 0.5  # shrink a little before truncating long translated titles
            text = _fit(text, max_px, px, script=True)
            return (f'<text x="{x:.1f}" y="{y:.1f}"{anchor_attr} class="sc" font-size="{px:.1f}" fill="url(#kpName)" '
                    f'stroke="#FFFFFF" stroke-opacity=".7" stroke-width=".6" paint-order="stroke">{esc(text)}</text>')
        text = _fit(text, max_px, size, True)
        return (f'<text x="{x:.1f}" y="{y:.1f}"{anchor_attr} class="r ac" font-size="{size}" font-weight="800">'
                f"{esc(text)}</text>")

    def _heading_w(self, text: str, lang: str, size: float = 15) -> float:
        return _text_w(text, size * 1.3, script=True) if self._latin(lang) else _text_w(text, size, True)

    def _heading_px(self, text: str, max_px: float, lang: str, size: float = 15) -> float:
        """Drawn width of _heading(text) once shrunk/truncated to max_px."""
        if not self._latin(lang):
            return min(max_px, _text_w(text, size, True))
        px = size * 1.3
        while px > size * 1.02 and _text_w(text, px, script=True) > max_px:
            px -= 0.5
        return min(max_px, _text_w(text, px, script=True))

    def _card(self, pal: Palette, x: float, y: float, w: float, h: float, delay: float = 0, flower: bool = True) -> str:
        deco = ""
        if flower:
            fx, fy = x + w - 16, y + 16
            deco = "".join(
                _use("kpt", fx + 7 * math.sin(math.radians(a)), fy - 7 * math.cos(math.radians(a)), 9, pal.petal,
                     f' opacity=".35" transform="rotate({a} {fx + 7 * math.sin(math.radians(a)):.1f} '
                     f'{fy - 7 * math.cos(math.radians(a)):.1f})"')
                for a in range(0, 360, 72)
            ) + f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="2" fill="{pal.gold}" opacity=".5"/>'
        return (
            f'<g class="in" style="animation-delay:{delay:.2f}s">'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="14" fill="url(#kpCard)" '
            f'stroke="{pal.stroke}" stroke-width="1.4" filter="url(#kpSh)"/>'
            f'<rect x="{x + 4:.1f}" y="{y + 3:.1f}" width="{w - 8:.1f}" height="{min(26, h / 3):.1f}" rx="11" fill="url(#kpGloss)" '
            f'opacity="{.55 if pal is LIGHT else .12}"/>'
            f'<rect x="{x + 3.5:.1f}" y="{y + 3.5:.1f}" width="{w - 7:.1f}" height="{h - 7:.1f}" rx="11" fill="none" '
            f'stroke="{pal.stroke}" stroke-opacity=".55" stroke-dasharray="1.2 3.2" stroke-linecap="round"/>'
            f"{deco}</g>"
        )

    def _canvas(self, pal: Palette, w: float, h: float) -> str:
        return (
            f'<rect width="{w}" height="{h}" rx="28" fill="url(#kpBg)"/>'
            f'<rect x="12" y="12" width="{w - 24}" height="{h - 24}" rx="22" fill="{pal.panel}" fill-opacity=".55"/>'
            + pearl_frame(12, 12, w - 24, h - 24, 22)
        )

    def _petals(self, pal: Palette, w: float, h: float, seed: int = 0) -> str:
        spots = [(0.06, 0.2), (0.93, 0.08), (0.52, 0.03), (0.97, 0.45), (0.03, 0.62), (0.48, 0.985), (0.9, 0.97),
                 (0.25, 0.04)]
        out = []
        for i, (fx, fy) in enumerate(spots[seed:] + spots[:seed]):
            out.append(f'<g class="fl" style="animation-delay:-{i * 1.3:.1f}s">'
                       + _use("kpt", w * fx, h * fy, 10 + (i % 3) * 2, pal.petal,
                              f' opacity=".75" transform="rotate({i * 47} {w * fx:.1f} {h * fy:.1f})"')
                       + "</g>")
        return "".join(out)

    def _sparkle(self, cx: float, cy: float, size: float, color: str, delay: float = 0) -> str:
        return _use("ks", cx, cy, size, color, f' class="tw" style="animation-delay:{delay:.1f}s"')

    # ------------------------------------------------------------------ header

    def _ornament(self, stats: UserStats, opts: RenderOptions, pal: Palette, cx: float, cy: float, s: float) -> str:
        """Heart mirror (avatar inside when shown) crowned with a glossy bow, plus hearts and sparkles."""
        out = ['<g class="pop">']
        out.append(f'<path d="{_heart_path(cx, cy + s * .08, s * 1.12)}" fill="{pal.gold}" opacity=".9"/>')
        out.append(f'<path d="{_heart_path(cx, cy + s * .08, s)}" fill="#FFFFFF"/>')
        inner = _heart_path(cx, cy + s * .1, s * 0.86)
        if opts.show("avatar") and stats.avatar_b64:
            out.append(f'<clipPath id="kpAv"><path d="{inner}"/></clipPath>'
                       f'<image href="{esc(stats.avatar_b64)}" x="{cx - s:.1f}" y="{cy - s * .85:.1f}" width="{2 * s:.1f}" '
                       f'height="{2 * s:.1f}" clip-path="url(#kpAv)" preserveAspectRatio="xMidYMid slice"/>')
        else:
            out.append(f'<radialGradient id="kpMir" cx=".35" cy=".3" r=".9"><stop offset="0" stop-color="#FFFFFF"/>'
                       f'<stop offset=".45" stop-color="{pal.heat[0]}"/><stop offset="1" stop-color="{pal.heat[2]}"/></radialGradient>'
                       f'<path d="{inner}" fill="url(#kpMir)"/>')
            out.append(_use("kc", cx, cy + s * .02, s * .95, pal.gold))
            out.append(self._sparkle(cx + s * .42, cy - s * .32, s * .2, "#FFFFFF" if pal is LIGHT else pal.gold, .4))
        out.append(f'<path d="{inner}" fill="none" stroke="{pal.accent}" stroke-opacity=".5" stroke-width="1.2"/>')
        out.append(f'<ellipse cx="{cx - s * .45:.1f}" cy="{cy - s * .35:.1f}" rx="{s * .2:.1f}" ry="{s * .1:.1f}" '
                   f'transform="rotate(-38 {cx - s * .45:.1f} {cy - s * .35:.1f})" fill="#FFFFFF" fill-opacity="{.6 if pal is LIGHT else .25}"/>')
        # pearl handle dots along the bottom tip
        for k in range(3):
            out.append(f'<circle cx="{cx:.1f}" cy="{cy + s * (1.12 + k * .16):.1f}" r="{s * (.07 - k * .012):.1f}" fill="url(#kpPearl)"/>')
        out.append("</g>")
        out.append(f'<g class="bob">{_use("kb", cx, cy - s * .92, s * 1.25, pal.accent)}</g>')
        out.append(_use("kh", cx - s * 1.18, cy - s * .2, s * .38, pal.lilac, ' class="tw" style="animation-delay:.8s"'))
        out.append(_use("kh", cx + s * 1.2, cy + s * .55, s * .3, pal.heat[1], ' class="tw" style="animation-delay:1.6s"'))
        out.append(_use("kh", cx + s * 1.0, cy - s * .75, s * .22, pal.heat[2]))
        out.append(self._sparkle(cx - s * 1.0, cy + s * .7, s * .3, pal.gold, 0.2))
        out.append(self._sparkle(cx + s * 1.25, cy - s * .2, s * .26, "#FFFFFF" if pal is LIGHT else pal.gold, 1.1))
        out.append(self._sparkle(cx - s * .8, cy - s * 1.05, s * .2, pal.lilac, 1.9))
        return "".join(out)

    def _header(self, stats: UserStats, opts: RenderOptions, pal: Palette, y: float, h: float, big: bool) -> str:
        tx = pick(TEXT, opts.lang)
        w = self.width
        s = 44 if big else 32
        orn_cx = 32 + s * 1.5
        out = [self._ornament(stats, opts, pal, orn_cx, y + h * 0.52, s)]
        left = orn_cx + s * 1.6 + 10
        right = w - 44
        room = right - left
        # tag pill (custom title or the theme's motto)
        tag = opts.custom_title or tx["title"]
        tag_size = 11.5 if big else 10.5
        spaced = self._latin(opts.lang)
        tag = _fit(tag, room * 0.6, tag_size, True)
        tag_w = _text_w(tag, tag_size, True) * (1.1 if spaced else 1) + 40
        ty = y + (14 if big else 8)
        letter = ' letter-spacing="1"' if spaced else ""
        out.append(
            f'<rect x="{right - tag_w:.1f}" y="{ty:.1f}" width="{tag_w:.1f}" height="{tag_size + 11:.1f}" rx="{(tag_size + 11) / 2:.1f}" '
            f'fill="#FFFFFF" fill-opacity="{.7 if pal is LIGHT else .08}" stroke="{pal.stroke}"/>'
            + _use("kh", right - tag_w + 13, ty + (tag_size + 11) / 2, 10, pal.accent)
            + f'<text x="{right - 14:.1f}" y="{ty + tag_size + 4.5:.1f}" text-anchor="end" class="r lk" font-size="{tag_size}" '
            f'font-weight="800"{letter}>{esc(tag)}</text>'
        )
        # glitter script name, shrunk to fit before truncating
        name = " ".join((stats.display_name or stats.username or "").split()) or stats.username
        size = 52 if big else 40
        min_size = 30 if big else 26
        while size > min_size and _text_w(name, size, script=True) > room - 10:
            size -= 2
        squeeze = (f' textLength="{room - 10:.0f}" lengthAdjust="spacingAndGlyphs"'
                   if _text_w(name, size, script=True) > room - 10 else "")  # never cut the name: squeeze it
        ny = y + h * (0.62 if big else 0.64)
        common = f'x="{right:.1f}" y="{ny:.1f}" text-anchor="end" class="sc" font-size="{size}" font-weight="700"{squeeze}'
        out.append(
            f'<text {common} fill="none" stroke="#FFFFFF" stroke-width="6" stroke-linejoin="round" '
            f'stroke-opacity="{.95 if pal is LIGHT else .18}" filter="url(#kpSh)">{esc(name)}</text>'
            f'<text {common} fill="url(#kpName)">{esc(name)}</text>'
            f'<text {common} fill="url(#kpGlit)" opacity=".75">{esc(name)}</text>'
        )
        name_w = min(room, _text_w(name, size, script=True))
        out.append(self._sparkle(right - name_w - 8, ny - size * 0.62, 14 if big else 11, pal.gold, 0.3))
        out.append(self._sparkle(right + 6, ny - size * 0.7, 10, "#FFFFFF" if pal is LIGHT else pal.lilac, 1.2))
        # @login · location
        meta = " · ".join(p for p in (f"@{stats.username}", stats.location) if p)
        meta_size = 13 if big else 12
        meta = _fit(meta, room - 24, meta_size, True)
        my = ny + (28 if big else 22)
        mw = _text_w(meta, meta_size, True) * 0.92
        out.append(_use("kh", right - mw - 10, my - meta_size * 0.35, 10, pal.accent)
                   + f'<text x="{right:.1f}" y="{my:.1f}" text-anchor="end" class="r sb" font-size="{meta_size}" '
                   f'font-weight="700">{esc(meta)}</text>')
        if big:
            ly = my + 14
            lx = max(left, right - max(mw, name_w) - 20)
            out.append(f'<line x1="{lx:.1f}" y1="{ly:.1f}" x2="{right:.1f}" y2="{ly:.1f}" stroke="{pal.accent}" '
                       f'stroke-opacity=".45" stroke-dasharray="1 5" stroke-linecap="round" stroke-width="2"/>')
        return "".join(out)

    # ------------------------------------------------------------------ KPI cards

    def _kpis(self, stats: UserStats, opts: RenderOptions, pal: Palette, y: float, h: float) -> str:
        tx = pick(TEXT, opts.lang)
        candidates = [
            ("commits", stats.total_commits, "kh", pal.accent),
            ("prs", stats.total_prs, "kb", pal.lilac),
            ("issues", stats.total_issues, "kst", "#FF5C8A"),
            ("stars", stats.total_stars, "ks", pal.gold),
            ("forks", stats.total_forks, "kcup", pal.scoops[1]),
            ("followers", stats.followers, "kc", pal.gold),
        ]
        tiles = [c for c in candidates if opts.show(c[0])]
        if not tiles:
            return ""
        gap, x0 = 10, 32
        total = self.width - 2 * x0
        cw = (total - gap * (len(tiles) - 1)) / len(tiles)
        out = []
        val_size = 24 if h >= 88 else 21
        for i, (key, value, sym, color) in enumerate(tiles):
            x = x0 + i * (cw + gap)
            shown = fmt_compact(value) if value >= 100_000 else fmt_int(value)
            label = tx[f"k_{key}"]
            hint = tx[f"h_{key}"]
            out.append(self._card(pal, x, y, cw, h, i * 0.06, flower=False))
            icon = 24 if h >= 88 else 21  # sticker on the top-right corner
            out.append(
                f'<g class="in" style="animation-delay:{i * 0.06:.2f}s">'
                f'<text x="{x + 13:.1f}" y="{y + 22:.1f}" class="r t" font-size="12" font-weight="800">'
                f'{esc(_fit(label, cw - 30, 12, True))}</text>'
                f'<text x="{x + 13:.1f}" y="{y + h * 0.6:.1f}" class="r" font-size="{val_size}" font-weight="800" fill="url(#kpVal)">'
                f'{esc(shown)}</text>'
                f'<text x="{x + 13:.1f}" y="{y + h - 13:.1f}" class="r sb" font-size="10.5" font-weight="600">'
                f'{esc(_fit(hint, cw - 24, 10.5))}</text>'
                + _use(sym, x + cw - 8, y + 8, icon, color, ' class="bob"')
                + "</g>"
            )
        return "".join(out)

    # ------------------------------------------------------------------ repos table

    def _empty(self, pal: Palette, cx: float, cy: float, sym: str, title: str, hint: str, w: float) -> str:
        title, hint = _fit(title, w - 36, 13, True), _fit(hint, w - 36, 11.5)
        return (
            f'<g class="in" style="animation-delay:.3s">'
            f'<circle cx="{cx:.1f}" cy="{cy - 24:.1f}" r="22" fill="{pal.row_hi}" stroke="{pal.stroke}" stroke-dasharray="1.5 3"/>'
            + _use(sym, cx, cy - 24, 26, pal.accent)
            + f'<text x="{cx:.1f}" y="{cy + 16:.1f}" text-anchor="middle" class="r t" font-size="13" font-weight="800">{esc(title)}</text>'
            f'<text x="{cx:.1f}" y="{cy + 34:.1f}" text-anchor="middle" class="r sb" font-size="11.5">{esc(hint)}</text>'
            "</g>"
        )

    def _candy_bar(self, pal: Palette, x: float, y: float, w: float, fill: float, h: float = 8) -> str:
        out = f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h}" rx="{h / 2}" fill="{pal.track}" stroke="{pal.stroke}" stroke-width=".8"/>'
        if fill > 0:
            out += (f'<rect class="grow" x="{x:.1f}" y="{y:.1f}" width="{max(h, fill):.1f}" height="{h}" rx="{h / 2}" '
                    f'fill="url(#kpCandy)" stroke="{pal.accent}" stroke-opacity=".6" stroke-width=".8"/>')
        return out

    def _repo_table(self, stats: UserStats, opts: RenderOptions, pal: Palette, x: float, y: float, w: float, h: float,
                    limit: int, compact: bool) -> str:
        tx = pick(TEXT, opts.lang)
        lang = opts.lang
        repos = stats.top_repos[:limit]
        cap = _fit(tx["ranked"].format(n=len(repos) or limit), w * 0.42, 11)
        cap_w = _text_w(cap, 11) + 14
        out = [
            self._card(pal, x, y, w, h, 0.15, flower=False),
            self._heading(x + 16, y + 30, tx["top_repos"], w - 32 - cap_w, lang),
            f'<text x="{x + w - 16:.1f}" y="{y + 28}" text-anchor="end" class="r sb" font-size="11">{esc(cap)}</text>',
        ]
        if not repos:
            out.append(self._empty(pal, x + w / 2, y + h / 2 + 10, "kcup", tx["no_repos"], tx["no_repos_hint"], w))
            return "".join(out)
        row_h = 26 if compact else 28
        end = x + w - 16
        if compact:
            stars_end = end
            forks_end = None
        else:
            forks_end = end
            stars_end = end - 46
        bar_w = 64 if w > 420 else 48
        bar_x = stars_end - 42 - bar_w
        lang_x = bar_x - (92 if w > 420 else 84)
        name_x = x + 56
        hy = y + 42
        out.append(f'<rect x="{x + 8:.1f}" y="{hy}" width="{w - 16:.1f}" height="{row_h}" rx="{row_h / 2}" fill="{pal.band}" '
                   f'stroke="{pal.stroke}" stroke-opacity=".7"/>')
        hm = hy + row_h / 2 + 4
        col_name = _fit(tx["col_name"], lang_x - name_x - 8, 11.5, True)
        col_lang = _fit(tx["col_lang"], bar_x - lang_x - 6, 11.5, True)
        col_stars = _fit(tx["col_stars"], stars_end - bar_x - (8 if forks_end else 0), 11.5, True)
        out.append(
            _use("kho", x + 24, hm - 4, 11, pal.accent)
            + f'<text x="{x + 46:.1f}" y="{hm:.1f}" text-anchor="end" class="r sb" font-size="11.5" font-weight="800">#</text>'
            f'<text x="{name_x:.1f}" y="{hm:.1f}" class="r sb" font-size="11.5" font-weight="800">{esc(col_name)}</text>'
            f'<text x="{lang_x:.1f}" y="{hm:.1f}" class="r sb" font-size="11.5" font-weight="800">{esc(col_lang)}</text>'
            f'<text x="{bar_x:.1f}" y="{hm:.1f}" class="r sb" font-size="11.5" font-weight="800">{esc(col_stars)}</text>'
        )
        if forks_end:
            stars_room = bar_x + _text_w(col_stars, 11.5, True) + 10
            col_forks = _fit(tx["col_forks"], forks_end - stars_room, 11.5, True)
            out.append(f'<text x="{forks_end:.1f}" y="{hm:.1f}" text-anchor="end" class="r sb" font-size="11.5" '
                       f'font-weight="800">{esc(col_forks)}</text>')
        top = max(repo.stars for repo in repos) or 1
        for i, repo in enumerate(repos):
            ry = hy + row_h + 2 + i * row_h
            mid = ry + row_h / 2 + 4.5
            selected = i == 0
            color = _safe_color(repo.language_color, pal.sub)
            lang_cell = (
                _use("kh", lang_x + 5, mid - 4, 10, color)
                + f'<text x="{lang_x + 14:.1f}" y="{mid:.1f}" class="r t" font-size="11.5">'
                f'{esc(_fit(repo.primary_language, bar_x - lang_x - 20, 11.5))}</text>'
                if repo.primary_language else f'<text x="{lang_x + 2:.1f}" y="{mid:.1f}" class="r sb" font-size="12">—</text>'
            )
            fill = bar_w * repo.stars / top if repo.stars else 0
            out.append(
                f'<g class="in" style="animation-delay:{0.25 + i * 0.05:.2f}s">'
                + (f'<rect x="{x + 8:.1f}" y="{ry + 1:.1f}" width="{w - 16:.1f}" height="{row_h - 2}" rx="{(row_h - 2) / 2}" '
                   f'fill="{pal.row_hi}"/>' if selected else "")
                + (f'<line x1="{x + 16:.1f}" y1="{ry + row_h:.1f}" x2="{x + w - 16:.1f}" y2="{ry + row_h:.1f}" '
                   f'stroke="{pal.stroke}" stroke-opacity=".6" stroke-dasharray="1 4" stroke-linecap="round"/>'
                   if i < len(repos) - 1 else "")
                + (_use("kh", x + 24, mid - 4, 13, pal.accent) if selected else _use("kho", x + 24, mid - 4, 11, pal.stroke))
                + f'<text x="{x + 46:.1f}" y="{mid:.1f}" text-anchor="end" class="r sb" font-size="11.5" font-weight="700">{i + 1}</text>'
                f'<text x="{name_x:.1f}" y="{mid:.1f}" class="r lk" font-size="12.5" font-weight="800">'
                f'{esc(_fit(repo.name, lang_x - name_x - 10, 12.5, True))}</text>'
                f"{lang_cell}"
                + self._candy_bar(pal, bar_x, mid - 8, bar_w, fill)
                + f'<text x="{stars_end:.1f}" y="{mid:.1f}" text-anchor="end" class="r t" font-size="12" font-weight="800">'
                f'{esc(fmt_compact(repo.stars))}</text>'
                + (f'<text x="{forks_end:.1f}" y="{mid:.1f}" text-anchor="end" class="r sb" font-size="12" font-weight="700">'
                   f'{esc(fmt_compact(repo.forks))}</text>' if forks_end else "")
                + "</g>"
            )
        if not compact:
            total = max(stats.public_repos, len(repos))
            fy = y + h - 15
            out.append(
                f'<text x="{x + 16:.1f}" y="{fy:.1f}" class="r sb" font-size="11" font-weight="600">'
                f'{esc(_fit(tx["showing"].format(n=len(repos), total=fmt_int(total)), w - 120, 11))}</text>'
                f'<path d="M{x + w - 66:.1f},{fy - 8:.1f} l-4,4 l4,4" fill="none" stroke="{pal.accent}" stroke-width="1.6" '
                'stroke-linecap="round" stroke-opacity=".5"/>'
                f'<rect x="{x + w - 58:.1f}" y="{fy - 15:.1f}" width="26" height="20" rx="10" fill="{pal.heat[1]}"/>'
                f'<text x="{x + w - 45:.1f}" y="{fy - 0.8:.1f}" text-anchor="middle" class="r" fill="#FFFFFF" font-size="11.5" '
                'font-weight="800">1</text>'
                f'<path d="M{x + w - 24:.1f},{fy - 8:.1f} l4,4 l-4,4" fill="none" stroke="{pal.accent}" stroke-width="1.6" '
                'stroke-linecap="round"/>'
            )
        return "".join(out)

    # ------------------------------------------------------------------ languages + insights

    def _languages(self, stats: UserStats, opts: RenderOptions, pal: Palette, x: float, y: float, w: float, h: float,
                   row_gap: float = 22) -> str:
        tx = pick(TEXT, opts.lang)
        cap = _fit(tx["by_bytes"], w * 0.4, 11)
        out = [
            self._card(pal, x, y, w, h, 0.2, flower=False),
            self._heading(x + 16, y + 30, tx["languages"], w - 40 - _text_w(cap, 11), opts.lang),
            f'<text x="{x + w - 16:.1f}" y="{y + 28}" text-anchor="end" class="r sb" font-size="11">{esc(cap)}</text>',
        ]
        langs = stats.languages[:5]
        if not langs:
            out.append(self._empty(pal, x + w / 2, y + h / 2 + 14, "kcup", tx["no_lang"], tx["no_lang_hint"], w))
            return "".join(out)
        # bakery shelf: one cupcake per language, frosting tinted with the language color
        slot = (w - 32) / 5
        shelf_y = y + 64
        out.append(f'<rect x="{x + 14:.1f}" y="{shelf_y + 14:.1f}" width="{w - 28:.1f}" height="4" rx="2" fill="{pal.stroke}" opacity=".6"/>')
        for i, lang in enumerate(langs):
            frosting = _mix(_safe_color(lang.color, pal.accent), "#FFFFFF" if pal is LIGHT else "#FFD6EA", 0.45)
            out.append(_use("kcup", x + 16 + slot * (i + 0.5), shelf_y, 30, frosting,
                            f' class="pop" style="animation-delay:{0.3 + i * 0.08:.2f}s"'))
        for i, lang in enumerate(langs):
            ry = shelf_y + 42 + i * row_gap
            pct = f"{lang.percentage:.1f}%"
            color = _safe_color(lang.color, pal.accent)
            out.append(
                _use("kh", x + 23, ry - 4, 11, color)
                + f'<text x="{x + 34:.1f}" y="{ry:.1f}" class="r t" font-size="12" font-weight="700">'
                f'{esc(_fit(lang.name, w - 60 - _text_w(pct, 12, True), 12, True))}</text>'
                f'<text x="{x + w - 16:.1f}" y="{ry:.1f}" text-anchor="end" class="r ac" font-size="12" font-weight="800">{pct}</text>'
            )
        return "".join(out)

    def _insight_rows(self, stats: UserStats, opts: RenderOptions) -> list[tuple[str, str]]:
        tx = pick(TEXT, opts.lang)

        def days(n: int) -> str:
            return tx["n_day" if n == 1 else "n_days"].format(n=n)

        years = stats.account_age_years
        rows = [
            ("streak", tx["cur_streak"], days(stats.streak_days)),
            ("streak", tx["long_streak"], days(stats.longest_streak_days)),
            ("activity", tx["contrib_12"], fmt_int(stats.contributions_last_year)),
            ("repos", tx["repos"], fmt_int(stats.public_repos)),
            ("age", tx["account_age"], tx["n_year" if years == 1 else "n_years"].format(n=years)),
        ]
        return [(label, value) for key, label, value in rows if opts.show(key)]

    def _insights(self, rows: list[tuple[str, str]], opts: RenderOptions, pal: Palette,
                  x: float, y: float, w: float, h: float) -> str:
        tx = pick(TEXT, opts.lang)
        out = [self._card(pal, x, y, w, h, 0.3), self._heading(x + 16, y + 30, tx["insights"], w - 50, opts.lang)]
        for i, (label, value) in enumerate(rows):
            ry = y + 56 + i * 21
            if i:
                out.append(f'<line x1="{x + 16:.1f}" y1="{ry - 14:.1f}" x2="{x + w - 16:.1f}" y2="{ry - 14:.1f}" '
                           f'stroke="{pal.stroke}" stroke-opacity=".7" stroke-dasharray="1 4" stroke-linecap="round"/>')
            label = _fit(label, w - 40 - _text_w(value, 12, True), 11.5)
            out.append(
                f'<text x="{x + 16:.1f}" y="{ry:.1f}" class="r sb" font-size="11.5" font-weight="600">{esc(label)}</text>'
                f'<text x="{x + w - 16:.1f}" y="{ry:.1f}" text-anchor="end" class="r t" font-size="12" font-weight="800">{esc(value)}</text>'
            )
        # charm row: crowns and bows
        cy = y + h - 20
        n = 6
        slot = (w - 32) / n
        for k in range(n):
            sym, color = ("kc", pal.gold) if k < 3 else ("kb", (pal.accent, pal.lilac, pal.heat[1])[k - 3])
            out.append(_use(sym, x + 16 + slot * (k + 0.5), cy, 22, color,
                            f' class="pop" style="animation-delay:{0.5 + k * 0.08:.2f}s"'))
        return "".join(out)

    # ------------------------------------------------------------------ activity + weekdays

    def _heatmap(self, stats: UserStats, opts: RenderOptions, pal: Palette, x: float, y: float, w: float, h: float) -> str:
        tx = pick(TEXT, opts.lang)
        lang = opts.lang
        activity = stats.recent_activity
        has_data = bool(activity) and any(activity)
        less, more = tx["less"], tx["more"]
        less_w, more_w = _text_w(less, 10) + 5, _text_w(more, 10) + 5
        lx = x + w - 16 - more_w - 5 * 13 - less_w
        title_room = (lx - 10 if has_data else x + w - 16) - (x + 16)
        head_w = self._heading_px(tx["activity"], title_room, lang)
        sub = _fit(tx["last_12w"], max(0.0, title_room - head_w - 6), 10.5)
        if sub.startswith("…") or len(sub) < 4:
            sub = ""
        out = [
            self._card(pal, x, y, w, h, 0.35, flower=False),
            self._heading(x + 16, y + 30, tx["activity"], title_room, lang),
        ]
        if sub and head_w < title_room:
            out.append(f'<text x="{x + 16 + head_w + 5:.1f}" y="{y + 29}" class="r sb" font-size="10.5">{esc(sub)}</text>')
        if not has_data:
            out.append(self._empty(pal, x + w / 2, y + h / 2 + 14, "kh", tx["no_activity"], tx["no_activity_hint"], w))
            return "".join(out)
        cells, columns = _week_cells(stats)
        step = 16 if columns <= 12 else 15
        gx, gy = x + 46, y + 50
        for row in (0, 2, 4):
            out.append(f'<text x="{x + 16:.1f}" y="{gy + row * step + 10:.1f}" class="r sb" font-size="10" font-weight="600">'
                       f'{esc(_fit(weekday_name(row, lang), 26, 10))}</text>')
        peak = max(activity) or 1
        out.append('<g class="in" style="animation-delay:.45s">')
        twinkles = 0
        for col, row, count in cells:
            cx, cy = gx + col * step + step / 2, gy + row * step + step / 2 - 1
            level = 0 if count == 0 else min(4, 1 + int(3 * count / peak))
            if level == 0:
                out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.8" fill="{pal.dot}"/>')
            elif level == 4:
                extra = f' class="tw" style="animation-delay:{twinkles * .35:.2f}s"' if twinkles < 6 else ""
                twinkles += 1
                out.append(_use("ks", cx, cy, step + 1, pal.gold, extra))
            else:
                out.append(_use("kh", cx, cy, (8, 10.5, 13)[level - 1], pal.heat[level - 1]))
        out.append("</g>")
        sx = gx + columns * step + 12
        room = x + w - 12 - sx
        out.append(f'<line x1="{sx - 6:.1f}" y1="{gy - 2}" x2="{sx - 6:.1f}" y2="{gy + 7 * step:.1f}" stroke="{pal.stroke}" '
                   'stroke-dasharray="1 4" stroke-linecap="round"/>')
        active = sum(1 for d in activity if d > 0)
        stats_rows = [
            (tx["total"], esc(fmt_int(sum(activity)))),
            (tx["active_days"], f'{active}<tspan class="sb" font-size="10" font-weight="600"> / {len(activity)}</tspan>'),
            (tx["busiest"], esc(fmt_int(peak))),
        ]
        for k, (label, value) in enumerate(stats_rows):
            sy = gy + 9 + k * 38
            out.append(f'<text x="{sx:.1f}" y="{sy:.1f}" class="r sb" font-size="10.5" font-weight="600">{esc(_fit(label, room, 10.5))}</text>'
                       f'<text x="{sx:.1f}" y="{sy + 19:.1f}" class="r" font-size="17" font-weight="800" fill="url(#kpVal)">{value}</text>')
        out.append(f'<text x="{lx:.1f}" y="{y + 29}" class="r sb" font-size="10">{esc(less)}</text>')
        for k in range(5):
            kx, ky = lx + less_w + k * 13 + 5, y + 25
            if k == 0:
                out.append(f'<circle cx="{kx:.1f}" cy="{ky}" r="1.8" fill="{pal.dot}"/>')
            elif k == 4:
                out.append(_use("ks", kx, ky, 12, pal.gold))
            else:
                out.append(_use("kh", kx, ky, (8, 9.5, 11)[k - 1], pal.heat[k - 1]))
        out.append(f'<text x="{x + w - 16:.1f}" y="{y + 29}" text-anchor="end" class="r sb" font-size="10">{esc(more)}</text>')
        return "".join(out)

    def _weekdays(self, stats: UserStats, opts: RenderOptions, pal: Palette, x: float, y: float, w: float, h: float) -> str:
        tx = pick(TEXT, opts.lang)
        lang = opts.lang
        totals = (list(stats.weekday_totals) + [0] * 7)[:7]
        peak_i = max(range(7), key=lambda d: totals[d])
        peak = totals[peak_i]
        out = [self._card(pal, x, y, w, h, 0.4, flower=False)]
        if peak:  # second line under the title, so long translated titles keep the full width
            day = weekday_name(peak_i, lang)
            out.append(_use("kc", x + 23, y + 46, 14, pal.gold)
                       + f'<text x="{x + 35:.1f}" y="{y + 50}" class="r sb" font-size="11">'
                       f'{esc(tx["peak"])} <tspan class="ac" font-weight="800">{esc(day)} · {esc(fmt_int(peak))}</tspan></text>')
        out.append(self._heading(x + 16, y + 30, tx["by_weekday"], w - 40, lang))
        base, top = y + h - 30, y + 102
        left, right = x + 16, x + w - 16
        out.append(f'<line x1="{left:.1f}" y1="{base:.1f}" x2="{right:.1f}" y2="{base:.1f}" stroke="{pal.stroke}" '
                   'stroke-width="2" stroke-linecap="round"/>')
        slot = (right - left) / 7
        bw = min(20, slot * 0.46)
        for d, value in enumerate(totals):
            cx = left + slot * (d + 0.5)
            bh = (base - top) * value / peak if peak else 0
            is_peak = bool(peak) and d == peak_i
            delay = 0.45 + d * 0.06
            if bh:
                bh = max(bh, 6)
                scoop = pal.scoops[d % 4] if not is_peak else pal.accent
                out.append(
                    f'<rect class="up" style="animation-delay:{delay:.2f}s" x="{cx - bw / 2:.1f}" y="{base - bh:.1f}" '
                    f'width="{bw:.1f}" height="{bh:.1f}" rx="{bw / 2:.1f}" fill="url(#kpCandy)" '
                    f'stroke="{pal.accent if is_peak else pal.stroke}" stroke-width="{1.4 if is_peak else 1}"/>'
                    + _use("kice", cx, base - bh - 8, bw * 1.45, scoop, f' class="pop" style="animation-delay:{delay + .5:.2f}s"')
                    + (_use("kb", cx, base - bh - 28, bw * 1.15, pal.accent, ' class="bob"') if is_peak else "")
                    + ("" if is_peak else  # the peak value is in the caption, the bow sits where the number would
                       f'<text x="{cx:.1f}" y="{base - bh - 25:.1f}" text-anchor="middle" class="r sb" font-size="10" '
                       f'font-weight="600">{esc(fmt_compact(value))}</text>')
                )
            out.append(f'<text x="{cx:.1f}" y="{base + 16:.1f}" text-anchor="middle" class="r {"ac" if is_peak else "sb"}" '
                       f'font-size="11" font-weight="{800 if is_peak else 600}">{esc(_fit(weekday_name(d, lang), slot - 4, 11))}</text>')
        if not peak:
            out.append(f'<text x="{x + w / 2:.1f}" y="{top + (base - top) * 0.6:.1f}" text-anchor="middle" class="r sb" '
                       f'font-size="12" font-weight="700">{esc(_fit(tx["no_contrib"], w - 36, 12))}</text>')
        return "".join(out)

    # ------------------------------------------------------------------ layouts

    def _document(self, w: float, h: float, body: list[str], pal: Palette, stats: UserStats, opts: RenderOptions,
                  desc: str, seed: int = 0) -> str:
        tx = pick(TEXT, opts.lang)
        content = self._defs(pal) + self._canvas(pal, w, h) + "".join(body) + self._petals(pal, w, h, seed)
        return svg_document(int(w), int(h), content, style=self._style(pal),
                            title=tx["svg_title"].format(user=stats.username), desc=desc)

    def _render_full(self, stats: UserStats, opts: RenderOptions) -> str:
        pal = self._palette(opts)
        tx = pick(TEXT, opts.lang)
        w = self.width
        body = [self._header(stats, opts, pal, 26, 160, True)]
        y = 196
        kpis = self._kpis(stats, opts, pal, y, 92)
        if kpis:
            body.append(kpis)
            y += 92 + 14
        side = []
        if opts.show("languages"):
            side.append(("lang", 100 + 22 * len(stats.languages[:5]) if stats.languages else 200))
        rows = self._insight_rows(stats, opts)
        if rows:
            side.append(("ins", 52 + 21 * len(rows) + 34))
        main_x, main_w = 32, 474
        side_x, side_w = main_x + main_w + 12, w - 32 - (main_x + main_w + 12)
        if opts.show("top_repos"):
            side_h = sum(sh for _, sh in side) + 12 * (len(side) - 1)
            n = len(stats.top_repos[:10])
            main_h = max(side_h, 42 + 28 + 2 + 28 * max(2, n) + 40, 250)
            if side:
                body.append(self._repo_table(stats, opts, pal, main_x, y, main_w, main_h, 10, False))
                sy = y
                free = main_h - side_h
                for k, (kind, sh) in enumerate(side):
                    sh += free if k == len(side) - 1 else 0
                    body.append(self._languages(stats, opts, pal, side_x, sy, side_w, sh) if kind == "lang"
                                else self._insights(rows, opts, pal, side_x, sy, side_w, sh))
                    sy += sh + 12
            else:
                body.append(self._repo_table(stats, opts, pal, main_x, y, w - 64, main_h, 10, False))
            y += main_h + 14
        elif side:
            sh = max(h for _, h in side)
            cw = (w - 64 - 12 * (len(side) - 1)) / len(side)
            for k, (kind, _) in enumerate(side):
                sx = 32 + k * (cw + 12)
                body.append(self._languages(stats, opts, pal, sx, y, cw, sh) if kind == "lang"
                            else self._insights(rows, opts, pal, sx, y, cw, sh))
            y += sh + 14
        if opts.show("activity"):
            cw = (w - 64 - 12) / 2
            body.append(self._heatmap(stats, opts, pal, 32, y, cw, 196))
            body.append(self._weekdays(stats, opts, pal, 32 + cw + 12, y, cw, 196))
            y += 196 + 14
        h = max(y + 18, 230)
        desc = (tx["desc"].format(name=stats.display_name, commits=stats.total_commits, stars=stats.total_stars)
                + tx["desc_top"].format(n=min(10, len(stats.top_repos))))
        return self._document(w, h, body, pal, stats, opts, desc)

    def _render_compact(self, stats: UserStats, opts: RenderOptions) -> str:
        pal = self._palette(opts)
        tx = pick(TEXT, opts.lang)
        w = self.width
        body = [self._header(stats, opts, pal, 22, 118, False)]
        y = 148
        kpis = self._kpis(stats, opts, pal, y, 78)
        if kpis:
            body.append(kpis)
            y += 78 + 12
        show_lang, show_repos = opts.show("languages"), opts.show("top_repos")
        panel_h = 42 + 26 + 2 + 26 * 5 + 14
        if show_lang and show_repos:
            body.append(self._repo_table(stats, opts, pal, 32, y, 452, panel_h, 5, True))
            body.append(self._languages(stats, opts, pal, 496, y, w - 32 - 496, panel_h, 20))
        elif show_repos:
            body.append(self._repo_table(stats, opts, pal, 32, y, w - 64, panel_h, 5, True))
        elif show_lang:
            body.append(self._languages(stats, opts, pal, 32, y, w - 64, panel_h, 20))
        if show_lang or show_repos:
            y += panel_h + 12
        h = max(y + 18, 200)
        desc = tx["desc"].format(name=stats.display_name, commits=stats.total_commits, stars=stats.total_stars)
        return self._document(w, h, body, pal, stats, opts, desc, seed=3)

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        if opts.layout == "full":
            return self._render_full(stats, opts)
        return self._render_compact(stats, opts)

    # ------------------------------------------------------------------ error + visitor

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        pal = self._palette(opts)
        tx = pick(TEXT, opts.lang)
        w, h = self.width, 156
        cx, cy, s = 92, 80, 30
        crack = (f'M{cx - 2},{cy - s * .5:.1f} L{cx + 6},{cy - s * .1:.1f} L{cx - 5},{cy + s * .2:.1f} '
                 f'L{cx + 3},{cy + s * .55:.1f} L{cx},{cy + s * .9:.1f}')
        oops = tx["oops"]
        heading = (f'<text x="150" y="62" class="sc" font-size="30" fill="url(#kpName)">{esc(oops)}</text>'
                   if self._latin(opts.lang) else
                   f'<text x="150" y="60" class="r ac" font-size="20" font-weight="800">{esc(oops)}</text>')
        body = (
            self._defs(pal) + self._canvas(pal, w, h)
            + f'<path d="{_heart_path(cx, cy, s)}" fill="{pal.heat[1]}" stroke="#FFFFFF" stroke-width="2.5"/>'
            + f'<path d="{crack}" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>'
            + _use("kb", cx, cy - s * 1.05, 34, pal.lilac, ' class="bob"')
            + self._sparkle(cx + 40, cy - 20, 12, pal.gold, 0.2) + self._sparkle(cx - 40, cy + 26, 10, pal.lilac, 1.1)
            + heading
            + f'<text x="150" y="90" class="r t" font-size="15" font-weight="800">{esc(_fit(title, w - 200, 15, True))}</text>'
            + f'<text x="150" y="112" class="r sb" font-size="12.5" font-weight="600">{esc(_fit(detail, w - 200, 12.5))}</text>'
            + _use("kh", w - 64, 52, 16, pal.accent, ' class="tw"')
            + _use("kh", w - 88, 104, 11, pal.lilac, ' class="tw" style="animation-delay:1s"')
        )
        return svg_document(w, h, body, style=self._style(pal), title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        pal = self._palette(opts)
        tx = pick(TEXT, opts.lang)
        w, h = 520, 72
        hello = _fit(tx["hello"], 80, 11.5, True)
        pill_w = _text_w(hello, 11.5, True) + 34
        pill_x = w - 26 - pill_w
        text = tx["visitor"].format(label=" ".join((label or "").split()))
        body = (
            self._defs(pal)
            + f'<rect width="{w}" height="{h}" rx="{h / 2}" fill="url(#kpBg)"/>'
            + pearl_frame(7, 7, w - 14, h - 14, (h - 14) / 2, 3.2, 1.4)
            + f'<circle cx="38" cy="{h / 2}" r="17" fill="#FFFFFF" fill-opacity="{.8 if pal is LIGHT else .1}" stroke="{pal.stroke}"/>'
            + _use("kh", 38, h / 2 + 1, 20, pal.accent, ' class="bob"')
            + f'<text x="64" y="{h / 2 + 5}" class="r t" font-size="14" font-weight="800">{esc(_fit(text, pill_x - 76, 14, True))}</text>'
            + f'<rect x="{pill_x:.1f}" y="{h / 2 - 12}" width="{pill_w:.1f}" height="24" rx="12" fill="{pal.heat[1]}"/>'
            + _use("ks", pill_x + 13, h / 2, 10, "#FFFFFF", ' class="tw"')
            + f'<text x="{pill_x + 23:.1f}" y="{h / 2 + 4}" class="r" fill="#FFFFFF" font-size="11.5" font-weight="800">{esc(hello)}</text>'
        )
        return svg_document(w, h, body, style=self._style(pal), title=text)
