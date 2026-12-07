"""Material 3 theme: looks like a search-company web console (top bar with colored wordmark and search,
scorecards, spreadsheet-like table). Generic branding only, no real product names or logos."""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from datetime import date, timedelta

from ..i18n import pick, weekday_name
from ..models import UserStats
from .base import fit_name, name_of, name_width  # never cut the owner's name or login
from .base import (
    RenderOptions, Theme, esc, fmt_compact, fmt_int, nice_ceiling, star_points, svg_document,
)

FONT = "'Google Sans',Roboto,'Segoe UI',Arial,sans-serif"
BLUE, RED, YELLOW, GREEN = "#4285F4", "#EA4335", "#FBBC05", "#34A853"
VIVID = (BLUE, RED, YELLOW, GREEN)
# letter colors of the wordmark (blue, red, yellow, blue, green, red ... repeating)
WORDMARK = (BLUE, RED, YELLOW, BLUE, GREEN, RED)

TEXT: dict[str, dict[str, str]] = {
    "en": {
        "hl_best": "Best streak", "hl_year": "Last 12 months",
        "wordmark": "Developer", "search": "Search repositories",
        "tab_overview": "Overview", "tab_repos": "Repositories", "tab_langs": "Languages", "tab_activity": "Activity",
        "range": "Last 12 months", "year_on": "{n} year on GitHub", "years_on": "{n} years on GitHub",
        "k_commits": "Commits", "k_repos": "Repositories", "k_stars": "Stars", "k_streak": "Day streak",
        "k_prs": "Pull requests", "k_followers": "Followers", "k_issues": "Issues", "k_forks": "Forks",
        "of_goal": "{pct}% of {goal}",
        "languages": "Languages", "no_lang": "No language data yet", "no_lang_hint": "Push some code to see the mix.",
        "top_repos": "Top repositories", "no_repos": "No public repositories yet",
        "no_repos_hint": "Starred projects will show up here.", "no_desc": "No description",
        "sorted": "Sorted by stars", "col_repo": "Repository", "col_lang": "Language", "col_stars": "Stars",
        "col_forks": "Forks", "rows_page": "Rows per page: 10", "range_of": "1–{n} of {total}",
        "highlights": "Highlights", "n_day": "{n} day", "n_days": "{n} days",
        "activity": "Activity", "last_12w": "· last 12 weeks", "total": "Total", "active_days": "Active days",
        "busiest": "Busiest day", "less": "Less", "more": "More", "no_activity": "No recent activity",
        "no_activity_hint": "Nothing contributed in the last 12 weeks.",
        "by_weekday": "By weekday", "peak": "Peak · {day}", "no_contrib": "No contributions yet",
        "svg_title": "GitHub stats of @{user}", "desc": "{name}: {commits} commits, {stars} stars",
        "desc_top": ", top {n} repositories", "visitor": "Visitor from {label}",
    },
    "pt": {
        "hl_best": "Recorde", "hl_year": "Em 12 meses",
        "wordmark": "Desenvolvedor", "search": "Pesquisar repositórios",
        "tab_overview": "Visão geral", "tab_repos": "Repositórios", "tab_langs": "Linguagens", "tab_activity": "Atividade",
        "range": "Últimos 12 meses", "year_on": "{n} ano no GitHub", "years_on": "{n} anos no GitHub",
        "k_commits": "Commits", "k_repos": "Repositórios", "k_stars": "Estrelas", "k_streak": "Dias seguidos",
        "k_prs": "Pull requests", "k_followers": "Seguidores", "k_issues": "Issues", "k_forks": "Forks",
        "of_goal": "{pct}% de {goal}",
        "languages": "Linguagens", "no_lang": "Sem dados de linguagens", "no_lang_hint": "Envie algum código para ver a mistura.",
        "top_repos": "Principais repositórios", "no_repos": "Nenhum repositório público",
        "no_repos_hint": "Os projetos com estrelas aparecerão aqui.", "no_desc": "Sem descrição",
        "sorted": "Ordenado por estrelas", "col_repo": "Repositório", "col_lang": "Linguagem", "col_stars": "Estrelas",
        "col_forks": "Forks", "rows_page": "Linhas por página: 10", "range_of": "1–{n} de {total}",
        "highlights": "Destaques", "n_day": "{n} dia", "n_days": "{n} dias",
        "activity": "Atividade", "last_12w": "· últimas 12 semanas", "total": "Total", "active_days": "Dias ativos",
        "busiest": "Dia de pico", "less": "Menos", "more": "Mais", "no_activity": "Nenhuma atividade recente",
        "no_activity_hint": "Nenhuma contribuição nas últimas 12 semanas.",
        "by_weekday": "Por dia da semana", "peak": "Pico · {day}", "no_contrib": "Nenhuma contribuição ainda",
        "svg_title": "Estatísticas do GitHub de @{user}", "desc": "{name}: {commits} commits, {stars} estrelas",
        "desc_top": ", top {n} repositórios", "visitor": "Visitante de {label}",
    },
    "de": {
        "hl_best": "Beste Serie", "hl_year": "12 Monate",
        "wordmark": "Entwickler", "search": "Repositories durchsuchen",
        "tab_overview": "Übersicht", "tab_repos": "Repositories", "tab_langs": "Sprachen", "tab_activity": "Aktivität",
        "range": "Letzte 12 Monate", "year_on": "{n} Jahr auf GitHub", "years_on": "{n} Jahre auf GitHub",
        "k_commits": "Commits", "k_repos": "Repositories", "k_stars": "Sterne", "k_streak": "Tage in Folge",
        "k_prs": "Pull Requests", "k_followers": "Follower", "k_issues": "Issues", "k_forks": "Forks",
        "of_goal": "{pct}% von {goal}",
        "languages": "Sprachen", "no_lang": "Noch keine Sprachdaten", "no_lang_hint": "Lade Code hoch, um die Verteilung zu sehen.",
        "top_repos": "Top-Repositories", "no_repos": "Noch keine öffentlichen Repositories",
        "no_repos_hint": "Projekte mit Sternen erscheinen hier.", "no_desc": "Keine Beschreibung",
        "sorted": "Nach Sternen sortiert", "col_repo": "Repository", "col_lang": "Sprache", "col_stars": "Sterne",
        "col_forks": "Forks", "rows_page": "Zeilen pro Seite: 10", "range_of": "1–{n} von {total}",
        "highlights": "Highlights", "n_day": "{n} Tag", "n_days": "{n} Tage",
        "activity": "Aktivität", "last_12w": "· letzte 12 Wochen", "total": "Gesamt", "active_days": "Aktive Tage",
        "busiest": "Spitzentag", "less": "Weniger", "more": "Mehr", "no_activity": "Keine aktuelle Aktivität",
        "no_activity_hint": "Keine Beiträge in den letzten 12 Wochen.",
        "by_weekday": "Nach Wochentag", "peak": "Spitze · {day}", "no_contrib": "Noch keine Beiträge",
        "svg_title": "GitHub-Statistiken von @{user}", "desc": "{name}: {commits} Commits, {stars} Sterne",
        "desc_top": ", Top {n} Repositories", "visitor": "Besucher aus {label}",
    },
    "hi": {
        "hl_best": "सबसे लंबी स्ट्रीक", "hl_year": "पिछले 12 महीने",
        "wordmark": "डेवलपर", "search": "रिपॉज़िटरी खोजें",
        "tab_overview": "अवलोकन", "tab_repos": "रिपॉज़िटरी", "tab_langs": "भाषाएँ", "tab_activity": "गतिविधि",
        "range": "पिछले 12 महीने", "year_on": "GitHub पर {n} साल", "years_on": "GitHub पर {n} साल",
        "k_commits": "कमिट", "k_repos": "रिपॉज़िटरी", "k_stars": "स्टार", "k_streak": "लगातार दिन",
        "k_prs": "पुल रिक्वेस्ट", "k_followers": "फ़ॉलोअर", "k_issues": "इश्यू", "k_forks": "फ़ोर्क",
        "of_goal": "{goal} का {pct}%",
        "languages": "भाषाएँ", "no_lang": "अभी भाषा का डेटा नहीं", "no_lang_hint": "मिश्रण देखने के लिए कुछ कोड पुश करें।",
        "top_repos": "टॉप रिपॉज़िटरी", "no_repos": "अभी कोई सार्वजनिक रिपॉज़िटरी नहीं",
        "no_repos_hint": "स्टार वाले प्रोजेक्ट यहाँ दिखेंगे।", "no_desc": "कोई विवरण नहीं",
        "sorted": "स्टार के अनुसार", "col_repo": "रिपॉज़िटरी", "col_lang": "भाषा", "col_stars": "स्टार",
        "col_forks": "फ़ोर्क", "rows_page": "प्रति पेज पंक्तियाँ: 10", "range_of": "{total} में से 1–{n}",
        "highlights": "मुख्य बातें", "n_day": "{n} दिन", "n_days": "{n} दिन",
        "activity": "गतिविधि", "last_12w": "· पिछले 12 हफ़्ते", "total": "कुल", "active_days": "सक्रिय दिन",
        "busiest": "सबसे व्यस्त दिन", "less": "कम", "more": "ज़्यादा", "no_activity": "हाल में कोई गतिविधि नहीं",
        "no_activity_hint": "पिछले 12 हफ़्तों में कोई योगदान नहीं।",
        "by_weekday": "सप्ताह के दिन के अनुसार", "peak": "शिखर · {day}", "no_contrib": "अभी कोई योगदान नहीं",
        "svg_title": "@{user} के GitHub आँकड़े", "desc": "{name}: {commits} कमिट, {stars} स्टार",
        "desc_top": ", टॉप {n} रिपॉज़िटरी", "visitor": "विज़िटर का स्थान: {label}",
    },
    "zh": {
        "hl_best": "最长连续", "hl_year": "过去 12 个月",
        "wordmark": "开发者", "search": "搜索仓库",
        "tab_overview": "概览", "tab_repos": "仓库", "tab_langs": "语言", "tab_activity": "活动",
        "range": "过去 12 个月", "year_on": "加入 GitHub {n} 年", "years_on": "加入 GitHub {n} 年",
        "k_commits": "提交", "k_repos": "仓库", "k_stars": "星标", "k_streak": "连续天数",
        "k_prs": "拉取请求", "k_followers": "关注者", "k_issues": "议题", "k_forks": "复刻",
        "of_goal": "{goal} 的 {pct}%",
        "languages": "语言", "no_lang": "暂无语言数据", "no_lang_hint": "推送一些代码即可查看构成。",
        "top_repos": "热门仓库", "no_repos": "暂无公开仓库",
        "no_repos_hint": "获得星标的项目会显示在这里。", "no_desc": "暂无描述",
        "sorted": "按星标排序", "col_repo": "仓库", "col_lang": "语言", "col_stars": "星标",
        "col_forks": "复刻", "rows_page": "每页行数：10", "range_of": "第 1–{n} 行，共 {total} 行",
        "highlights": "亮点", "n_day": "{n} 天", "n_days": "{n} 天",
        "activity": "活动", "last_12w": "· 最近 12 周", "total": "总计", "active_days": "活跃天数",
        "busiest": "最忙一天", "less": "少", "more": "多", "no_activity": "近期无活动",
        "no_activity_hint": "最近 12 周没有任何贡献。",
        "by_weekday": "按星期", "peak": "峰值 · {day}", "no_contrib": "尚无贡献",
        "svg_title": "@{user} 的 GitHub 统计", "desc": "{name}：{commits} 次提交，{stars} 个星标",
        "desc_top": "，前 {n} 个仓库", "visitor": "访客来自：{label}",
    },
    "ja": {
        "hl_best": "最長の連続記録", "hl_year": "過去 12 か月",
        "wordmark": "開発者", "search": "リポジトリを検索",
        "tab_overview": "概要", "tab_repos": "リポジトリ", "tab_langs": "言語", "tab_activity": "アクティビティ",
        "range": "過去 12 か月", "year_on": "GitHub 歴 {n} 年", "years_on": "GitHub 歴 {n} 年",
        "k_commits": "コミット", "k_repos": "リポジトリ", "k_stars": "スター", "k_streak": "連続日数",
        "k_prs": "プルリク", "k_followers": "フォロワー", "k_issues": "Issue", "k_forks": "フォーク",
        "of_goal": "{goal} の {pct}%",
        "languages": "言語", "no_lang": "言語データはまだありません", "no_lang_hint": "コードをプッシュすると構成が表示されます。",
        "top_repos": "人気のリポジトリ", "no_repos": "公開リポジトリはまだありません",
        "no_repos_hint": "スター付きのプロジェクトがここに表示されます。", "no_desc": "説明なし",
        "sorted": "スター順", "col_repo": "リポジトリ", "col_lang": "言語", "col_stars": "スター",
        "col_forks": "フォーク", "rows_page": "1 ページの行数: 10", "range_of": "{total} 件中 1–{n} 件",
        "highlights": "ハイライト", "n_day": "{n} 日", "n_days": "{n} 日",
        "activity": "アクティビティ", "last_12w": "· 過去 12 週間", "total": "合計", "active_days": "活動日数",
        "busiest": "最多の日", "less": "少", "more": "多", "no_activity": "最近のアクティビティなし",
        "no_activity_hint": "過去 12 週間のコントリビューションはありません。",
        "by_weekday": "曜日別", "peak": "ピーク · {day}", "no_contrib": "コントリビューションはまだありません",
        "svg_title": "@{user} の GitHub 統計", "desc": "{name}: コミット {commits} 件、スター {stars} 個",
        "desc_top": "、上位 {n} リポジトリ", "visitor": "訪問者の場所: {label}",
    },
}


def _short_day(index: int, lang: str) -> str:
    """Bar-axis weekday label: one letter where the script allows it, else the shortest real form."""
    name = weekday_name(index, lang)
    if lang in ("en", "pt"):
        return name[0]
    if lang == "zh":
        return name[-1]  # 周一 -> 一
    return name  # de: Mo/Di..., ja: 月/火..., hi: full (first letters would collide and break conjuncts)


def _clusters(text: str) -> list[str]:
    """Split into grapheme-like clusters (keeps Devanagari matras/conjuncts together for per-letter coloring)."""
    out: list[str] = []
    for ch in text:
        joins = out and (unicodedata.category(ch) in ("Mn", "Mc") or out[-1].endswith("्"))
        if joins:
            out[-1] += ch
        else:
            out.append(ch)
    return out


@dataclass(frozen=True)
class Palette:
    canvas: str
    bar: str
    card: str
    stroke: str  # card outline ("none" in dark: tonal surfaces instead)
    divider: str
    text: str
    sub: str
    track: str
    chip: str
    search: str
    link: str
    tonal: str  # secondary container (selected chip, icon button)
    accents: tuple[str, str, str, str]  # blue, red, yellow, green tuned for the surface
    on_accent: tuple[str, str, str, str]
    heat: tuple[str, str, str, str, str]  # level 0..4 (blue ramp)
    grey: str


LIGHT = Palette(
    canvas="#F8F9FA", bar="#FFFFFF", card="#FFFFFF", stroke="#DADCE0", divider="#E8EAED", text="#202124",
    sub="#5F6368", track="#E8EAED", chip="#F1F3F4", search="#F1F3F4", link="#1A73E8", tonal="#E8F0FE",
    accents=("#1A73E8", "#EA4335", "#FBBC05", "#34A853"), on_accent=("#FFFFFF", "#FFFFFF", "#202124", "#FFFFFF"),
    heat=("#EBEDF0", "#D2E3FC", "#AECBFA", "#669DF6", "#1A73E8"), grey="#9AA0A6",
)
DARK = Palette(
    canvas="#202124", bar="#202124", card="#2D2E31", stroke="none", divider="#3C4043", text="#E8EAED",
    sub="#9AA0A6", track="#3C4043", chip="#35363A", search="#303134", link="#8AB4F8", tonal="#394457",
    accents=("#8AB4F8", "#F28B82", "#FDD663", "#81C995"), on_accent=("#202124", "#202124", "#202124", "#202124"),
    heat=("#35363A", "#1E3A5F", "#2B5797", "#4A86E8", "#8AB4F8"), grey="#80868B",
)


def _char_em(ch: str) -> float:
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
    if ch.isdigit():
        return 0.57
    if ch.isupper() or ch in "&#$?":
        return 0.66
    return 0.54


def _px(text: str, size: float, bold: bool = False) -> float:
    """Rough rendered width of `text` (used to size chips and fit columns)."""
    return sum(_char_em(ch) for ch in text) * size * (1.06 if bold else 1.0)


def _num_px(text: str, size: float) -> float:
    """Width of a formatted number (digits are narrower than the generic estimate)."""
    return sum(0.27 if ch in ",." else 0.57 for ch in text) * size


def _fit(text: str | None, max_px: float, size: float, bold: bool = False) -> str:
    """truncate() by estimated rendered width, so wide glyphs (W, M, CJK) never overflow a column."""
    text = " ".join((text or "").split())
    budget = max_px / (size * (1.06 if bold else 1.0))
    used = 0.0
    for i, ch in enumerate(text):
        used += _char_em(ch)
        if used > budget:
            return text[: max(1, i - 1)].rstrip() + "…"
    return text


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


def _glyph(kind: str, cx: float, cy: float, c: str) -> str:
    """Small outlined Material-style icons (about 14px)."""
    line = f'fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "commits":
        return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.4" {line}/>'
                f'<path d="M{cx - 8:.1f},{cy:.1f} H{cx - 3.4:.1f} M{cx + 3.4:.1f},{cy:.1f} H{cx + 8:.1f}" {line}/>')
    if kind == "repos":
        return (f'<rect x="{cx - 5.5:.1f}" y="{cy - 6.5:.1f}" width="11" height="13" rx="1.6" {line}/>'
                f'<path d="M{cx - 2.5:.1f},{cy - 6.5:.1f} V{cy + 6.5:.1f}" {line}/>')
    if kind == "stars":
        return f'<polygon points="{star_points(cx, cy + 0.5, 7, 3)}" {line}/>'
    if kind == "streak":
        return (f'<path d="M{cx + 1.5:.1f},{cy - 7:.1f} L{cx - 4.5:.1f},{cy + 1:.1f} H{cx:.1f} L{cx - 1.5:.1f},{cy + 7:.1f} '
                f'L{cx + 4.5:.1f},{cy - 1:.1f} H{cx:.1f} Z" {line}/>')
    if kind == "prs":
        return (f'<circle cx="{cx - 4:.1f}" cy="{cy - 5:.1f}" r="1.9" {line}/><circle cx="{cx - 4:.1f}" cy="{cy + 5:.1f}" r="1.9" {line}/>'
                f'<circle cx="{cx + 4:.1f}" cy="{cy + 5:.1f}" r="1.9" {line}/>'
                f'<path d="M{cx - 4:.1f},{cy - 3:.1f} V{cy + 3:.1f} M{cx + 4:.1f},{cy + 3:.1f} V{cy - 1:.1f} Q{cx + 4:.1f},{cy - 5:.1f} {cx:.1f},{cy - 5:.1f}" {line}/>')
    if kind == "followers":
        return (f'<circle cx="{cx:.1f}" cy="{cy - 3:.1f}" r="3.2" {line}/>'
                f'<path d="M{cx - 6:.1f},{cy + 7:.1f} Q{cx - 6:.1f},{cy + 1.5:.1f} {cx:.1f},{cy + 1.5:.1f} Q{cx + 6:.1f},{cy + 1.5:.1f} {cx + 6:.1f},{cy + 7:.1f}" {line}/>')
    if kind == "code":
        return f'<path d="M{cx - 2.5:.1f},{cy - 5:.1f} L{cx - 7:.1f},{cy:.1f} L{cx - 2.5:.1f},{cy + 5:.1f} M{cx + 2.5:.1f},{cy - 5:.1f} L{cx + 7:.1f},{cy:.1f} L{cx + 2.5:.1f},{cy + 5:.1f}" {line}/>'
    if kind == "chart":
        return f'<path d="M{cx - 6:.1f},{cy + 6:.1f} V{cy:.1f} M{cx:.1f},{cy + 6:.1f} V{cy - 6:.1f} M{cx + 6:.1f},{cy + 6:.1f} V{cy - 2:.1f}" {line}/>'
    return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" {line}/>'


class MaterialTheme(Theme):
    id = "material"
    name = "Material"
    default_mode = "light"
    group = "corporate"
    description = ("Painel no estilo dos apps web do Google (Material 3): barra superior com wordmark colorido e busca, "
                   "scorecards nas quatro cores, rosca de linguagens e repositórios. layout=full traz tabela do top 10, "
                   "heatmap azul e dias da semana.")
    modes = ("light", "dark")
    layouts = ("compact", "full")

    width = 800

    def _pal(self, opts: RenderOptions) -> Palette:
        return LIGHT if opts.mode == "light" else DARK

    def _style(self, pal: Palette) -> str:
        return (
            f".g{{font-family:{FONT}}}.t{{fill:{pal.text}}}.sb{{fill:{pal.sub}}}.lk{{fill:{pal.link}}}"
            f".hd{{fill:{pal.sub};font-weight:500}}"
            ".ring{animation:ring 1.2s cubic-bezier(.2,0,0,1) both}@keyframes ring{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}"
            ".pop{animation:pop .5s cubic-bezier(.2,0,0,1) both}@keyframes pop{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}"
            ".fade{animation:fade .6s ease-out both}@keyframes fade{from{opacity:0}to{opacity:1}}"
            ".grow{transform-box:fill-box;transform-origin:left;animation:grow .9s cubic-bezier(.2,0,0,1) both}"
            "@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
            ".up{transform-box:fill-box;transform-origin:bottom;animation:up .8s cubic-bezier(.2,0,0,1) both}"
            "@keyframes up{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
        )

    def _card(self, pal: Palette, x: float, y: float, w: float, h: float, delay: float = 0) -> str:
        stroke = f' stroke="{pal.stroke}"' if pal.stroke != "none" else ""
        return (f'<rect class="pop" style="animation-delay:{delay:.2f}s" x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
                f'rx="16" fill="{pal.card}"{stroke}/>')

    def _title(self, x: float, y: float, text: str, size: float = 16) -> str:
        return f'<text x="{x:.1f}" y="{y:.1f}" class="g t" font-size="{size}" font-weight="500">{esc(text)}</text>'

    # ------------------------------------------------------------------ app bar

    def _wordmark(self, title: str, x: float, y: float, size: float) -> str:
        spans, k = [], 0
        for ch in _clusters(title):
            if ch.isspace():
                spans.append(" ")
                continue
            spans.append(f'<tspan fill="{WORDMARK[k % len(WORDMARK)]}">{esc(ch)}</tspan>')
            k += 1
        return (f'<text x="{x:.1f}" y="{y:.1f}" class="g" font-size="{size}" font-weight="500" '
                f'xml:space="preserve">{"".join(spans)}</text>')

    def _avatar(self, stats: UserStats, opts: RenderOptions, pal: Palette, cx: float, cy: float, r: float) -> str:
        if opts.show("avatar") and stats.avatar_b64:
            return (
                f'<clipPath id="av"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}" '
                'clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>'
                f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{pal.divider}"/>'
            )
        name = stats.display_name or stats.username
        initial = next((ch for ch in name if ch.isalnum()), "?").upper()
        color = VIVID[sum(map(ord, stats.username)) % 4]
        ink = "#202124" if color == YELLOW else "#FFFFFF"
        return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>'
                f'<text x="{cx}" y="{cy + r * 0.36:.1f}" text-anchor="middle" class="g" fill="{ink}" font-size="{r * 0.98:.1f}" '
                f'font-weight="500">{esc(initial)}</text>')

    def _app_bar(self, stats: UserStats, opts: RenderOptions, pal: Palette, tabs: list[str] | None = None) -> tuple[str, int]:
        """Top app bar (logo-like wordmark, search pill, apps grid, avatar) plus optional tab row."""
        w = self.width
        tx = pick(TEXT, opts.lang)
        bh = 64 + (48 if tabs else 0)
        out = [
            f'<path d="M0,{bh} V20 A20,20 0 0 1 20,0 H{w - 20} A20,20 0 0 1 {w},20 V{bh} Z" fill="{pal.bar}"/>',
            f'<line x1="0" y1="{bh - 0.5}" x2="{w}" y2="{bh - 0.5}" stroke="{pal.divider}"/>',
            f'<path d="M22,25 H40 M22,32 H40 M22,39 H40" stroke="{pal.sub}" stroke-width="2" stroke-linecap="round"/>',
        ]
        # wordmark: custom title (or "Developer") in the four colors, then the username in grey
        search_x = 290
        budget = search_x - 24 - 58
        title = _fit(opts.custom_title or tx["wordmark"], budget, 22, True)
        tw = _px(title, 22, True)
        out.append(self._wordmark(title, 58, 40, 22))
        rest = budget - tw - 8
        if rest > 40:
            out.append(f'<text x="{58 + tw + 7:.1f}" y="40" class="g sb"{fit_name(stats.username, rest, 20)}>{esc(stats.username)}</text>')
        # search pill
        sw = w - 120 - search_x
        out.append(
            f'<rect x="{search_x}" y="10" width="{sw}" height="44" rx="22" fill="{pal.search}"/>'
            f'<circle cx="{search_x + 25}" cy="30" r="6" fill="none" stroke="{pal.sub}" stroke-width="2"/>'
            f'<path d="M{search_x + 29.5},34.5 L{search_x + 34},39" stroke="{pal.sub}" stroke-width="2.2" stroke-linecap="round"/>'
            f'<text x="{search_x + 52}" y="37" class="g sb" font-size="15">{esc(_fit(tx["search"], sw - 100, 15))}</text>'
            f'<path d="M{search_x + sw - 34},25 H{search_x + sw - 18} M{search_x + sw - 34},32 H{search_x + sw - 18} '
            f'M{search_x + sw - 34},39 H{search_x + sw - 18}" stroke="{pal.sub}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<circle cx="{search_x + sw - 22}" cy="25" r="2.6" fill="{pal.search}" stroke="{pal.sub}" stroke-width="1.6"/>'
            f'<circle cx="{search_x + sw - 30}" cy="32" r="2.6" fill="{pal.search}" stroke="{pal.sub}" stroke-width="1.6"/>'
            f'<circle cx="{search_x + sw - 24}" cy="39" r="2.6" fill="{pal.search}" stroke="{pal.sub}" stroke-width="1.6"/>'
        )
        # apps grid + avatar
        out.append("".join(f'<circle cx="{706 + (k % 3) * 6}" cy="{26 + (k // 3) * 6}" r="2" fill="{pal.sub}"/>' for k in range(9)))
        out.append(self._avatar(stats, opts, pal, 758, 32, 18))
        if tabs:
            tx = 24.0
            for i, label in enumerate(tabs):
                lw = _px(label, 14, True)
                active = i == 0
                out.append(
                    f'<text x="{tx + 16:.1f}" y="{64 + 29}" class="g {"lk" if active else "sb"}" font-size="14" font-weight="500">{esc(label)}</text>'
                )
                if active:
                    out.append(
                        f'<path class="grow" d="M{tx + 14:.1f},{bh} V{bh - 1.5} Q{tx + 14:.1f},{bh - 3} {tx + 15.5:.1f},{bh - 3} '
                        f'H{tx + 16.5 + lw:.1f} Q{tx + 18 + lw:.1f},{bh - 3} {tx + 18 + lw:.1f},{bh - 1.5} V{bh} Z" fill="{pal.link}"/>'
                    )
                tx += lw + 32
        return "".join(out), bh

    def _profile_row(self, stats: UserStats, opts: RenderOptions, pal: Palette, y: float) -> str:
        """Display name + meta on the canvas, with an outlined chip and a round tonal icon button at right."""
        w = self.width
        tx = pick(TEXT, opts.lang)
        chip = _fit(tx["range"], 170, 13, True)
        cw = _px(chip, 13, True) + 58
        btn_cx = w - 24 - 18
        chip_x = btn_cx - 18 - 10 - cw
        out = [
            f'<rect x="{chip_x:.1f}" y="{y - 30:.1f}" width="{cw:.1f}" height="32" rx="8" fill="none" stroke="{pal.stroke if pal.stroke != "none" else pal.divider}"/>'
            f'<rect x="{chip_x + 13:.1f}" y="{y - 21:.1f}" width="13" height="13" rx="2.5" fill="none" stroke="{pal.sub}" stroke-width="1.6"/>'
            f'<path d="M{chip_x + 13:.1f},{y - 17:.1f} H{chip_x + 26:.1f}" stroke="{pal.sub}" stroke-width="1.6"/>'
            f'<text x="{chip_x + 34:.1f}" y="{y - 9.5:.1f}" class="g t" font-size="13" font-weight="500">{esc(chip)}</text>'
            f'<path d="M{chip_x + cw - 20:.1f},{y - 16:.1f} l4,4 4,-4" fill="none" stroke="{pal.sub}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="{btn_cx}" cy="{y - 14:.1f}" r="18" fill="{pal.tonal}"/>'
            f'<circle cx="{btn_cx + 5}" cy="{y - 20:.1f}" r="2.4" fill="{pal.link}"/><circle cx="{btn_cx - 5}" cy="{y - 14:.1f}" r="2.4" fill="{pal.link}"/>'
            f'<circle cx="{btn_cx + 5}" cy="{y - 8:.1f}" r="2.4" fill="{pal.link}"/>'
            f'<path d="M{btn_cx + 5},{y - 20:.1f} L{btn_cx - 5},{y - 14:.1f} L{btn_cx + 5},{y - 8:.1f}" fill="none" stroke="{pal.link}" stroke-width="1.5"/>'
        ]
        parts = [f"@{stats.username}", stats.location, stats.company]
        if opts.show("age") and stats.account_age_years:
            years = stats.account_age_years
            parts.append(tx["year_on" if years == 1 else "years_on"].format(n=years))
        meta = " · ".join(p for p in parts if p)
        room = chip_x - 24 - 28
        out.append(
            f'<text x="24" y="{y - 12:.1f}" class="g t"{fit_name(name_of(stats), room, 22)}>{esc(name_of(stats))}</text>'
            f'<text x="24" y="{y + 9:.1f}" class="g sb" font-size="13">{esc(_fit(meta, room, 13))}</text>'
        )
        return "".join(out)

    # ------------------------------------------------------------------ scorecards

    def _kpis(self, stats: UserStats, opts: RenderOptions, pal: Palette, y: float, kh: float) -> str:
        tx = pick(TEXT, opts.lang)
        candidates = [
            ("commits", tx["k_commits"], stats.total_commits),
            ("repos", tx["k_repos"], stats.public_repos),
            ("stars", tx["k_stars"], stats.total_stars),
            ("streak", tx["k_streak"], stats.streak_days),
            ("prs", tx["k_prs"], stats.total_prs),
            ("followers", tx["k_followers"], stats.followers),
        ]
        cards = [c for c in candidates if opts.show(c[0])][:4]
        if not cards:
            return ""
        gap, total = 12, self.width - 48
        cw = (total - gap * (len(cards) - 1)) / len(cards)
        out = []
        for i, (key, label, value) in enumerate(cards):
            x = 24 + i * (cw + gap)
            goal = nice_ceiling(value)
            color = pal.accents[i % 4]
            pct = value / goal
            shown = fmt_compact(value) if value >= 100_000 else fmt_int(value)
            caption = tx["of_goal"].format(pct=round(pct * 100), goal=fmt_compact(goal))
            if _px(caption, 11) > cw - 42 - _num_px(shown, 28):
                caption = f"{round(pct * 100)}%"  # long wording does not fit next to a wide number
            bar_y = y + kh - 20
            bar_w = cw - 36
            out.append(self._card(pal, x, y, cw, kh, i * 0.07))
            out.append(
                f'<g class="pop" style="animation-delay:{i * 0.07:.2f}s">'
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="4" rx="2" fill="{color}" clip-path="url(#kc{i})"/>'
                f'<clipPath id="kc{i}"><rect x="{x:.1f}" y="{y:.1f}" width="{cw:.1f}" height="{kh}" rx="16"/></clipPath>'
                f'<text x="{x + 18:.1f}" y="{y + 28:.1f}" class="g sb" font-size="13">{esc(_fit(label, cw - 70, 13))}</text>'
                f'<circle cx="{x + cw - 30:.1f}" cy="{y + 25:.1f}" r="15" fill="{color}" fill-opacity=".16"/>'
                f'{_glyph(key, x + cw - 30, y + 25, color)}'
                f'<text x="{x + 18:.1f}" y="{bar_y - 12:.1f}" class="g t" font-size="28">{esc(shown)}</text>'
                f'<text x="{x + cw - 18:.1f}" y="{bar_y - 13:.1f}" text-anchor="end" class="g sb" font-size="11">{esc(caption)}</text>'
                f'<rect x="{x + 18:.1f}" y="{bar_y:.1f}" width="{bar_w:.1f}" height="4" rx="2" fill="{pal.track}"/>'
                f'<rect class="grow" style="animation-delay:{0.2 + i * 0.1:.2f}s" x="{x + 18:.1f}" y="{bar_y:.1f}" '
                f'width="{max(4.0, bar_w * pct):.1f}" height="4" rx="2" fill="{color}"/>'
                "</g>"
            )
        return "".join(out)

    # ------------------------------------------------------------------ shared pieces

    def _empty(self, pal: Palette, cx: float, cy: float, kind: int, glyph: str, title: str, hint: str,
               w: float = 300) -> str:
        color = pal.accents[kind % 4]
        title, hint = _fit(title, w - 40, 14, True), _fit(hint, w - 40, 12)
        return (
            f'<g class="pop" style="animation-delay:.3s">'
            f'<circle cx="{cx:.1f}" cy="{cy - 26:.1f}" r="22" fill="{color}" fill-opacity=".16"/>'
            f'{_glyph(glyph, cx, cy - 26, color)}'
            f'<text x="{cx:.1f}" y="{cy + 14:.1f}" text-anchor="middle" class="g t" font-size="14" font-weight="500">{esc(title)}</text>'
            f'<text x="{cx:.1f}" y="{cy + 33:.1f}" text-anchor="middle" class="g sb" font-size="12">{esc(hint)}</text>'
            "</g>"
        )

    def _lang_colors(self, pal: Palette, n: int) -> list[str]:
        return [*pal.accents, pal.grey][:n]

    def _donut(self, stats: UserStats, pal: Palette, tx: dict, x: float, y: float, w: float, h: float,
               r: float, stroke: float, delay: float) -> str:
        out = [self._card(pal, x, y, w, h, delay), self._title(x + 20, y + 32, _fit(tx["languages"], w - 40, 16))]
        langs = stats.languages[:5]
        if not langs:
            out.append(self._empty(pal, x + w / 2, y + h / 2 + 14, 2, "code", tx["no_lang"], tx["no_lang_hint"], w))
            return "".join(out)
        colors = self._lang_colors(pal, len(langs))
        cx, cy = x + 22 + r + stroke / 2, y + 48 + (h - 48) / 2
        total = sum(lang.percentage for lang in langs) or 1
        common = f'cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="none" stroke-width="{stroke}" pathLength="100"'
        out.append(f'<circle {common} stroke="{pal.track}"/>')
        gap = 1.0 if len(langs) > 1 else 0
        offset = 0.0
        for lang, color in zip(langs, colors):
            share = lang.percentage / total * 100
            out.append(
                f'<circle class="ring" {common} stroke="{color}" stroke-dasharray="{max(0.1, share - gap):.2f} 200" '
                f'transform="rotate({offset * 3.6 - 90:.2f} {cx:.1f} {cy:.1f})"/>'
            )
            offset += share
        big = 18 if r >= 50 else 16
        out.append(
            f'<text x="{cx:.1f}" y="{cy + 3:.1f}" text-anchor="middle" class="g t" font-size="{big}" font-weight="500">{langs[0].percentage:.0f}%</text>'
            f'<text x="{cx:.1f}" y="{cy + 18:.1f}" text-anchor="middle" class="g sb" font-size="10">{esc(_fit(langs[0].name, r * 1.3, 10))}</text>'
        )
        lx = cx + r + stroke / 2 + 18
        top_y = cy - (len(langs) - 1) * 12 + 4
        for i, (lang, color) in enumerate(zip(langs, colors)):
            ly = top_y + i * 24
            out.append(
                f'<circle cx="{lx + 5:.1f}" cy="{ly - 4:.1f}" r="5" fill="{color}"/>'
                f'<text x="{lx + 17:.1f}" y="{ly:.1f}" class="g t" font-size="13">{esc(_fit(lang.name, x + w - 62 - lx, 13))}</text>'
                f'<text x="{x + w - 20:.1f}" y="{ly:.1f}" text-anchor="end" class="g sb" font-size="12">{lang.percentage:.1f}%</text>'
            )
        return "".join(out)

    def _rank_badge(self, pal: Palette, i: int, cx: float, cy: float) -> str:
        if i < 3:
            fill, ink = pal.accents[i], pal.on_accent[i]
        else:
            fill, ink = pal.chip, pal.sub
        return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="11" fill="{fill}"/>'
                f'<text x="{cx:.1f}" y="{cy + 4:.1f}" text-anchor="middle" class="g" font-size="11" font-weight="500" fill="{ink}">{i + 1}</text>')

    def _repo_list(self, stats: UserStats, pal: Palette, tx: dict, x: float, y: float, w: float, h: float) -> str:
        """Compact: top 3 repositories as list items (file-list-like rows)."""
        out = [self._card(pal, x, y, w, h, 0.3), self._title(x + 20, y + 32, _fit(tx["top_repos"], w - 40, 16))]
        if not stats.top_repos:
            out.append(self._empty(pal, x + w / 2, y + h / 2 + 14, 0, "repos", tx["no_repos"], tx["no_repos_hint"], w))
            return "".join(out)
        for i, repo in enumerate(stats.top_repos[:3]):
            ry = y + 50 + i * 54
            mid = ry + 27
            stars = f"★ {fmt_compact(repo.stars)}"
            sw = _px(stars, 12, True) + 18
            if i:
                out.append(f'<line x1="{x + 56:.1f}" y1="{ry:.1f}" x2="{x + w - 16:.1f}" y2="{ry:.1f}" stroke="{pal.divider}"/>')
            out.append(
                f'<g class="pop" style="animation-delay:{0.35 + i * 0.06:.2f}s">'
                f'{self._rank_badge(pal, i, x + 32, mid)}'
                f'<text x="{x + 56:.1f}" y="{mid - 3:.1f}" class="g lk" font-size="14" font-weight="500">{esc(_fit(repo.name, w - 90 - sw, 14, True))}</text>'
                f'<text x="{x + 56:.1f}" y="{mid + 15:.1f}" class="g sb" font-size="12">{esc(_fit(repo.description or repo.primary_language or tx["no_desc"], w - 76, 12))}</text>'
                f'<rect x="{x + w - 16 - sw:.1f}" y="{mid - 18:.1f}" width="{sw:.1f}" height="22" rx="11" fill="{pal.tonal}"/>'
                f'<text x="{x + w - 16 - sw / 2:.1f}" y="{mid - 3:.1f}" text-anchor="middle" class="g lk" font-size="12" font-weight="500">{esc(stars)}</text>'
                "</g>"
            )
        return "".join(out)

    # ------------------------------------------------------------------ compact layout

    def _render_compact(self, stats: UserStats, opts: RenderOptions) -> str:
        pal = self._pal(opts)
        tx = pick(TEXT, opts.lang)
        w = self.width
        bar, bh = self._app_bar(stats, opts, pal)
        body = ["", bar, self._profile_row(stats, opts, pal, bh + 50)]
        y = bh + 76
        kpis = self._kpis(stats, opts, pal, y, 92)
        if kpis:
            body.append(kpis)
            y += 92 + 12
        show_lang, show_repos = opts.show("languages"), opts.show("top_repos")
        panel_h = 216
        if show_lang and show_repos:
            body.append(self._donut(stats, pal, tx, 24, y, 340, panel_h, 50, 16, 0.25))
            body.append(self._repo_list(stats, pal, tx, 376, y, 400, panel_h))
        elif show_lang:
            body.append(self._donut(stats, pal, tx, 24, y, w - 48, panel_h, 50, 16, 0.25))
        elif show_repos:
            body.append(self._repo_list(stats, pal, tx, 24, y, w - 48, panel_h))
        if show_lang or show_repos:
            y += panel_h + 12
        h = y + 4
        body[0] = f'<rect width="{w}" height="{h}" rx="20" fill="{pal.canvas}"/>'
        return svg_document(w, h, "".join(body), style=self._style(pal), title=tx["svg_title"].format(user=stats.username),
                            desc=tx["desc"].format(name=stats.display_name, commits=stats.total_commits,
                                                   stars=stats.total_stars))

    # ------------------------------------------------------------------ full layout

    def _repo_table(self, stats: UserStats, pal: Palette, tx: dict, x: float, y: float, w: float, h: float) -> str:
        repos = stats.top_repos[:10]
        sort_chip = _fit(tx["sorted"], w * 0.42, 12, True)
        cw = _px(sort_chip, 12, True) + 40
        chip_x = x + w - 16 - cw
        out = [
            self._card(pal, x, y, w, h, 0.2),
            f'<g class="pop" style="animation-delay:.2s">'
            f'{self._title(x + 20, y + 33, _fit(tx["top_repos"], chip_x - x - 32, 16))}'
            f'<rect x="{chip_x:.1f}" y="{y + 15}" width="{cw:.1f}" height="28" rx="8" fill="{pal.tonal}"/>'
            f'<path d="M{chip_x + 11:.1f},{y + 29} l3.5,3.5 6.5,-7" fill="none" stroke="{pal.text}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<text x="{chip_x + 28:.1f}" y="{y + 33.5}" class="g t" font-size="12" font-weight="500">{esc(sort_chip)}</text>'
            "</g>",
        ]
        if not repos:
            out.append(self._empty(pal, x + w / 2, y + h / 2 + 10, 0, "repos", tx["no_repos"], tx["no_repos_hint"], w))
            return "".join(out)
        forks_end = x + w - 20
        stars_end = forks_end - 52
        bar_w = 96 if w > 600 else 54
        bar_x = stars_end - 40 - bar_w
        lang_x = bar_x - 112
        name_x = x + 52
        hy = y + 56
        col_stars = _fit(tx["col_stars"], stars_end - bar_x - 16, 12, True)
        stars_arrow = bar_x + _px(col_stars, 12, True) + 4
        col_repo = _fit(tx["col_repo"], lang_x - name_x - 10, 12, True)
        col_lang = _fit(tx["col_lang"], bar_x - lang_x - 8, 12, True)
        col_forks = _fit(tx["col_forks"], forks_end - stars_arrow - 14, 12, True)
        out.append(
            f'<rect x="{x + 1:.1f}" y="{hy:.1f}" width="{w - 2:.1f}" height="30" fill="{pal.chip}" fill-opacity=".7"/>'
            f'<line x1="{x + 1:.1f}" y1="{hy}" x2="{x + w - 1:.1f}" y2="{hy}" stroke="{pal.divider}"/>'
            f'<text x="{x + 30:.1f}" y="{hy + 19.5}" text-anchor="middle" class="g hd" font-size="12">#</text>'
            f'<text x="{name_x:.1f}" y="{hy + 19.5}" class="g hd" font-size="12">{esc(col_repo)}</text>'
            f'<text x="{lang_x:.1f}" y="{hy + 19.5}" class="g hd" font-size="12">{esc(col_lang)}</text>'
            f'<text x="{bar_x:.1f}" y="{hy + 19.5}" class="g hd" font-size="12">{esc(col_stars)}</text>'
            f'<path d="M{stars_arrow:.1f},{hy + 11} v8 m-3,-3 l3,3 3,-3" fill="none" stroke="{pal.sub}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<text x="{forks_end:.1f}" y="{hy + 19.5}" text-anchor="end" class="g hd" font-size="12">{esc(col_forks)}</text>'
            f'<line x1="{x + 1:.1f}" y1="{hy + 30}" x2="{x + w - 1:.1f}" y2="{hy + 30}" stroke="{pal.divider}"/>'
        )
        top = max(repo.stars for repo in repos) or 1
        outline = pal.stroke if pal.stroke != "none" else pal.divider
        for i, repo in enumerate(repos):
            ry = hy + 30 + i * 30
            mid = ry + 15
            lang = repo.primary_language
            if lang:
                label = _fit(lang, bar_x - lang_x - 40, 11)
                pw = _px(label, 11) + 26
                lang_cell = (
                    f'<rect x="{lang_x:.1f}" y="{mid - 10}" width="{pw:.1f}" height="20" rx="10" fill="none" stroke="{outline}"/>'
                    f'<circle cx="{lang_x + 10:.1f}" cy="{mid}" r="3.5" fill="{esc(repo.language_color)}"/>'
                    f'<text x="{lang_x + 18:.1f}" y="{mid + 4}" class="g t" font-size="11">{esc(label)}</text>'
                )
            else:
                lang_cell = f'<text x="{lang_x + 6:.1f}" y="{mid + 4}" class="g sb" font-size="12">—</text>'
            fill = max(4.0, bar_w * repo.stars / top) if repo.stars else 0
            out.append(
                f'<g class="pop" style="animation-delay:{0.3 + i * 0.05:.2f}s">'
                + (f'<line x1="{x + 1:.1f}" y1="{ry}" x2="{x + w - 1:.1f}" y2="{ry}" stroke="{pal.divider}"/>' if i else "")
                + self._rank_badge(pal, i, x + 30, mid)
                + f'<text x="{name_x:.1f}" y="{mid + 4.5}" class="g lk" font-size="13" font-weight="500">{esc(_fit(repo.name, lang_x - 14 - name_x, 13, True))}</text>'
                f"{lang_cell}"
                f'<rect x="{bar_x:.1f}" y="{mid - 2}" width="{bar_w}" height="4" rx="2" fill="{pal.track}"/>'
                + (f'<rect class="grow" x="{bar_x:.1f}" y="{mid - 2}" width="{fill:.1f}" height="4" rx="2" fill="{pal.accents[0]}"/>' if fill else "")
                + f'<text x="{stars_end:.1f}" y="{mid + 4}" text-anchor="end" class="g t" font-size="13" font-weight="500">{esc(fmt_compact(repo.stars))}</text>'
                f'<text x="{forks_end:.1f}" y="{mid + 4}" text-anchor="end" class="g sb" font-size="13">{esc(fmt_compact(repo.forks))}</text>'
                "</g>"
            )
        total = max(stats.public_repos, len(repos))
        fy = y + h - 16
        out.append(
            f'<line x1="{x + 1:.1f}" y1="{fy - 20}" x2="{x + w - 1:.1f}" y2="{fy - 20}" stroke="{pal.divider}"/>'
            f'<text x="{x + 20:.1f}" y="{fy}" class="g sb" font-size="12">{esc(_fit(tx["rows_page"], (w - 90) * 0.5, 12))}</text>'
            f'<text x="{x + w - 70:.1f}" y="{fy}" text-anchor="end" class="g sb" font-size="12">'
            f'{esc(_fit(tx["range_of"].format(n=len(repos), total=fmt_int(total)), (w - 90) * 0.5 - 12, 12))}</text>'
            f'<path d="M{x + w - 48:.1f},{fy - 9} l-4,4 4,4 M{x + w - 26:.1f},{fy - 9} l4,4 -4,4" fill="none" stroke="{pal.sub}" '
            'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        )
        return "".join(out)

    def _highlight_items(self, stats: UserStats, opts: RenderOptions) -> list[tuple[str, str]]:
        tx = pick(TEXT, opts.lang)
        best = stats.longest_streak_days
        items = [
            ("streak", tx["hl_best"], tx["n_day" if best == 1 else "n_days"].format(n=best)),
            ("activity", tx["hl_year"], fmt_int(stats.contributions_last_year)),
            ("prs", tx["k_prs"], fmt_int(stats.total_prs)),
            ("issues", tx["k_issues"], fmt_int(stats.total_issues)),
            ("forks", tx["k_forks"], fmt_int(stats.total_forks)),
            ("followers", tx["k_followers"], fmt_int(stats.followers)),
        ]
        return [(label, value) for key, label, value in items if opts.show(key)]

    def _highlights(self, items: list[tuple[str, str]], pal: Palette, tx: dict,
                    x: float, y: float, w: float, h: float) -> str:
        out = [self._card(pal, x, y, w, h, 0.3), self._title(x + 20, y + 32, _fit(tx["highlights"], w - 40, 16))]
        tw = (w - 36 - 10) / 2
        for i, (label, value) in enumerate(items):
            tx = x + 18 + (i % 2) * (tw + 10)
            ty = y + 48 + (i // 2) * 52
            color = pal.accents[i % 4]
            out.append(
                f'<g class="pop" style="animation-delay:{0.35 + i * 0.05:.2f}s">'
                f'<rect x="{tx:.1f}" y="{ty}" width="{tw:.1f}" height="44" rx="12" fill="{pal.chip}"/>'
                f'<circle cx="{tx + 12:.1f}" cy="{ty + 22}" r="3.5" fill="{color}"/>'
                f'<text x="{tx + 22:.1f}" y="{ty + 18}" class="g sb" font-size="11">{esc(_fit(label, tw - 24, 11))}</text>'
                f'<text x="{tx + 22:.1f}" y="{ty + 36}" class="g t" font-size="15" font-weight="500">{esc(_fit(value, tw - 28, 15, True))}</text>'
                "</g>"
            )
        return "".join(out)

    def _activity(self, stats: UserStats, pal: Palette, tx: dict, lang: str,
                  x: float, y: float, w: float, h: float) -> str:
        activity = stats.recent_activity
        split = x + 440
        has_data = bool(activity) and any(activity)
        # legend (Less ▢▢▢▢▢ More) sized from the translated words; the title takes what is left
        less, more = tx["less"], tx["more"]
        less_w, more_w = _px(less, 10) + 6, _px(more, 10) + 6
        lx = split - 20 - more_w - 5 * 14 - less_w
        title = tx["activity"]
        title_room = (lx - 12 if has_data else split - 20) - (x + 20)
        sub = _fit(tx["last_12w"], max(0.0, title_room - _px(title, 16, True) - 4), 13)
        out = [
            self._card(pal, x, y, w, h, 0.4),
            f'<text x="{x + 20:.1f}" y="{y + 32}" class="g t" font-size="16" font-weight="500">{esc(title)} '
            f'<tspan class="sb" font-size="13" font-weight="400">{esc(sub)}</tspan></text>',
        ]
        if has_data:
            cells, columns = _week_cells(stats)
            cell, gap = 14, 4
            gx, gy = x + 54, y + 52
            for row in (0, 2, 4):
                label = _fit(weekday_name(row, lang), 32, 11)
                out.append(f'<text x="{x + 20:.1f}" y="{gy + row * (cell + gap) + 11:.1f}" class="g sb" font-size="11">{esc(label)}</text>')
            peak = max(activity)
            out.append('<g class="fade" style="animation-delay:.45s">')
            for col, row, count in cells:
                level = 0 if count == 0 else min(4, 1 + int(3 * count / peak))
                out.append(
                    f'<rect x="{gx + col * (cell + gap):.1f}" y="{gy + row * (cell + gap):.1f}" width="{cell}" height="{cell}" rx="4" '
                    f'fill="{pal.heat[level]}"/>'
                )
            out.append("</g>")
            sx = gx + columns * (cell + gap) + 16
            active = sum(1 for d in activity if d > 0)
            for k, (key, value, color) in enumerate((
                ("total", fmt_int(sum(activity)), pal.accents[0]),
                ("active_days", f"{active}/{len(activity)}", pal.accents[3]),
                ("busiest", fmt_int(peak), pal.accents[2]),
            )):
                ty = gy + k * 42
                out.append(
                    f'<circle cx="{sx + 4:.1f}" cy="{ty + 6}" r="4" fill="{color}"/>'
                    f'<text x="{sx + 14:.1f}" y="{ty + 10}" class="g sb" font-size="11">{esc(_fit(tx[key], split - sx - 22, 11))}</text>'
                    f'<text x="{sx + 14:.1f}" y="{ty + 30}" class="g t" font-size="18">{esc(_fit(value, split - sx - 24, 18))}</text>'
                )
            out.append(f'<text x="{lx:.1f}" y="{y + 31}" class="g sb" font-size="10">{esc(less)}</text>')
            for k in range(5):
                out.append(f'<rect x="{lx + less_w + k * 14:.1f}" y="{y + 22}" width="11" height="11" rx="3" fill="{pal.heat[k]}"/>')
            out.append(f'<text x="{split - 20:.1f}" y="{y + 31}" text-anchor="end" class="g sb" font-size="10">{esc(more)}</text>')
        else:
            out.append(self._empty(pal, (x + split) / 2, y + h / 2 + 10, 0, "chart", tx["no_activity"],
                                   tx["no_activity_hint"], split - x))
        out.append(f'<line x1="{split:.1f}" y1="{y + 20}" x2="{split:.1f}" y2="{y + h - 20}" stroke="{pal.divider}"/>')
        # ---- weekday bars
        totals = (list(stats.weekday_totals) + [0] * 7)[:7]
        peak_i = max(range(7), key=lambda d: totals[d])
        peak = totals[peak_i]
        left, right = split + 22, x + w - 20
        pw = 0.0
        if peak:
            chip = _fit(tx["peak"].format(day=weekday_name(peak_i, lang)), (right - left) * 0.55, 11, True)
            pw = _px(chip, 11, True) + 22
            out.append(
                f'<rect x="{right - pw:.1f}" y="{y + 16}" width="{pw:.1f}" height="24" rx="8" fill="{pal.tonal}"/>'
                f'<text x="{right - pw / 2:.1f}" y="{y + 32}" text-anchor="middle" class="g lk" font-size="11" font-weight="500">{esc(chip)}</text>'
            )
        heading = _fit(tx["by_weekday"], right - left - pw - 10, 14, True)
        out.append(f'<text x="{left:.1f}" y="{y + 32}" class="g t" font-size="14" font-weight="500">{esc(heading)}</text>')
        base, top = y + h - 36, y + 66
        slot = (right - left) / 7
        bw = min(22, slot * 0.55)
        out.append(f'<line x1="{left:.1f}" y1="{base}" x2="{right:.1f}" y2="{base}" stroke="{pal.divider}"/>')
        for d, value in enumerate(totals):
            cx = left + slot * (d + 0.5)
            is_peak = bool(peak) and d == peak_i
            bh = max(bw, (base - top) * value / peak) if peak and value else 0
            if bh:
                out.append(
                    f'<rect class="up" style="animation-delay:{0.45 + d * 0.05:.2f}s" x="{cx - bw / 2:.1f}" y="{base - 1 - bh:.1f}" '
                    f'width="{bw:.1f}" height="{bh:.1f}" rx="6" fill="{pal.accents[0] if is_peak else pal.heat[2]}"/>'
                )
            out.append(
                f'<text x="{cx:.1f}" y="{base + 17}" text-anchor="middle" class="g {"lk" if is_peak else "sb"}" font-size="11"'
                f'{" font-weight=\"500\"" if is_peak else ""}>{esc(_fit(_short_day(d, lang), slot - 2, 11))}</text>'
            )
        if peak:
            cx = left + slot * (peak_i + 0.5)
            out.append(f'<text x="{cx:.1f}" y="{top - 6}" text-anchor="middle" class="g t" font-size="11" font-weight="500">{esc(fmt_compact(peak))}</text>')
        else:
            out.append(f'<text x="{(left + right) / 2:.1f}" y="{(top + base) / 2 + 4:.1f}" text-anchor="middle" class="g sb" font-size="12">'
                       f'{esc(_fit(tx["no_contrib"], right - left, 12))}</text>')
        return "".join(out)

    def _render_full(self, stats: UserStats, opts: RenderOptions) -> str:
        pal = self._pal(opts)
        tx = pick(TEXT, opts.lang)
        w = self.width
        tabs = [tx["tab_overview"]] + [tx[label] for key, label in (("top_repos", "tab_repos"), ("languages", "tab_langs"),
                                                                    ("activity", "tab_activity")) if opts.show(key)]
        bar, bh = self._app_bar(stats, opts, pal, tabs)
        body = ["", bar, self._profile_row(stats, opts, pal, bh + 50)]
        y = bh + 78
        kpis = self._kpis(stats, opts, pal, y, 100)
        if kpis:
            body.append(kpis)
            y += 100 + 14

        side = []
        if opts.show("languages"):
            side.append(("lang", 184))
        items = self._highlight_items(stats, opts)
        if items:
            side.append(("hl", 60 + 52 * ((len(items) + 1) // 2)))
        if opts.show("top_repos"):
            side_h = sum(h for _, h in side) + 12 * (len(side) - 1)
            main_h = max(side_h, 56 + 30 + 30 * max(3, len(stats.top_repos[:10])) + 44, 250)
            if side:
                body.append(self._repo_table(stats, pal, tx, 24, y, 476, main_h))
                sy, free = y, main_h - side_h
                for k, (kind, sh) in enumerate(side):
                    sh += free if k == len(side) - 1 else 0  # last card absorbs the slack
                    if kind == "lang":
                        body.append(self._donut(stats, pal, tx, 512, sy, 264, sh, 36, 12, 0.25))
                    else:
                        body.append(self._highlights(items, pal, tx, 512, sy, 264, sh))
                    sy += sh + 12
            else:
                body.append(self._repo_table(stats, pal, tx, 24, y, w - 48, main_h))
            y += main_h + 14
        elif side:
            sh = max(h for _, h in side)
            cw = (w - 48 - 12 * (len(side) - 1)) / len(side)
            for k, (kind, _) in enumerate(side):
                sx = 24 + k * (cw + 12)
                if kind == "lang":
                    body.append(self._donut(stats, pal, tx, sx, y, cw, sh, 36, 12, 0.25))
                else:
                    body.append(self._highlights(items, pal, tx, sx, y, cw, sh))
            y += sh + 14

        if opts.show("activity"):
            body.append(self._activity(stats, pal, tx, opts.lang, 24, y, w - 48, 196))
            y += 196 + 14
        h = y + 10
        body[0] = f'<rect width="{w}" height="{h}" rx="20" fill="{pal.canvas}"/>'
        desc = (tx["desc"].format(name=stats.display_name, commits=stats.total_commits, stars=stats.total_stars)
                + tx["desc_top"].format(n=min(10, len(stats.top_repos))))
        return svg_document(w, h, "".join(body), style=self._style(pal),
                            title=tx["svg_title"].format(user=stats.username), desc=desc)

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        if opts.layout == "full":
            return self._render_full(stats, opts)
        return self._render_compact(stats, opts)

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        pal = self._pal(opts)
        w, h = self.width, 128
        red = pal.accents[1]
        body = (
            f'<rect width="{w}" height="{h}" rx="20" fill="{pal.canvas}"/>'
            + self._card(pal, 24, 24, w - 48, 80)
            + "".join(f'<circle cx="{w - 66 + k * 9}" cy="64" r="3.4" fill="{c}"/>' for k, c in enumerate(VIVID))
            + f'<circle cx="64" cy="64" r="20" fill="{red}" fill-opacity=".16"/>'
            + f'<path d="M64,54 V66 M64,72.5 V73" stroke="{red}" stroke-width="3" stroke-linecap="round"/>'
            + f'<text x="98" y="59" class="g t" font-size="16" font-weight="500">{esc(_fit(title, w - 220, 16, True))}</text>'
            + f'<text x="98" y="81" class="g sb" font-size="13">{esc(_fit(detail, w - 220, 13))}</text>'
        )
        return svg_document(w, h, body, style=self._style(pal), title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        pal = self._pal(opts)
        tx = pick(TEXT, opts.lang)
        w, h = 520, 60
        text = tx["visitor"].format(label=" ".join((label or "").split()))
        stroke = pal.stroke if pal.stroke != "none" else pal.divider
        body = (
            f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="29" fill="{pal.card}" stroke="{stroke}"/>'
            + "".join(f'<circle cx="{26 + k * 9}" cy="30" r="3.6" fill="{c}"/>' for k, c in enumerate(VIVID))
            + f'<text x="72" y="35" class="g t" font-size="15" font-weight="500">{esc(_fit(text, w - 96, 15, True))}</text>'
        )
        return svg_document(w, h, body, style=self._style(pal), title=text)
