"""Fluent 2 theme: looks like a productivity-suite web app (suite header, command ribbon,
neutral canvas, elevated cards, data grid). Generic branding only, no real product names or logos."""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone

from ..i18n import fmt_date, pick, weekday_name
from ..models import UserStats
from .base import fit_name, name_of, name_width  # never cut the owner's name or login
from .base import (
    SANS, RenderOptions, Theme, esc, fmt_compact, fmt_int, fmt_month, star_points, svg_document,
)

TEXT: dict[str, dict[str, str]] = {
    "en": {
        "title": "Developer Overview", "search": "Search repositories",
        "tab_overview": "Overview", "tab_repos": "Repositories", "tab_activity": "Activity",
        "refresh": "Refresh", "export": "Export", "share": "Share", "updated": "Updated {date}",
        "follow": "Follow", "view_profile": "View profile",
        "k_commits": "Commits", "k_repos": "Repositories", "k_stars": "Stars", "k_streak": "Active streak",
        "k_prs": "Pull requests", "k_followers": "Followers", "k_issues": "Issues", "k_forks": "Forks",
        "h_all_time": "all time", "h_public": "public", "h_earned": "earned", "h_days": "days",
        "h_opened": "opened", "h_people": "people", "h_received": "received",
        "languages": "Languages", "by_bytes_top": "by bytes · top 5", "by_bytes": "by bytes",
        "no_lang": "No language data yet", "no_lang_hint": "Push some code to see the mix.",
        "top_repos": "Top repositories", "ranked": "ranked by stars", "ranked_top": "ranked by stars · top {n}",
        "no_repos": "No public repositories yet", "no_repos_hint": "Starred projects will be listed here.",
        "no_desc": "No description", "repo_updated": "Updated {month}",
        "col_name": "Name", "col_lang": "Language", "col_stars": "Stars", "col_forks": "Forks",
        "showing": "Showing 1–{n} of {total} public repositories",
        "insights": "Profile insights", "cur_streak": "Current streak", "long_streak": "Longest streak",
        "contrib_12": "Contributions (12 mo)", "account_age": "Account age",
        "n_day": "{n} day", "n_days": "{n} days", "n_year": "{n} year", "n_years": "{n} years",
        "activity": "Activity", "last_12w": "· last 12 weeks", "no_activity": "No recent activity",
        "no_activity_hint": "Nothing contributed in the last 12 weeks.",
        "total": "Total", "active_days": "Active days", "busiest": "Busiest day", "less": "Less", "more": "More",
        "by_weekday": "Contributions by weekday", "peak": "peak", "no_contrib": "No contributions recorded yet",
        "svg_title": "GitHub stats of @{user}", "desc": "{name}: {commits} commits, {stars} stars",
        "desc_top": ", top {n} repositories", "visitor": "Visitor from: {label}", "live": "LIVE",
    },
    "pt": {
        "title": "Painel do desenvolvedor", "search": "Pesquisar repositórios",
        "tab_overview": "Visão geral", "tab_repos": "Repositórios", "tab_activity": "Atividade",
        "refresh": "Atualizar", "export": "Exportar", "share": "Compartilhar", "updated": "Atualizado em {date}",
        "follow": "Seguir", "view_profile": "Ver perfil",
        "k_commits": "Commits", "k_repos": "Repositórios", "k_stars": "Estrelas", "k_streak": "Sequência ativa",
        "k_prs": "Pull requests", "k_followers": "Seguidores", "k_issues": "Issues", "k_forks": "Forks",
        "h_all_time": "no total", "h_public": "públicos", "h_earned": "recebidas", "h_days": "dias",
        "h_opened": "abertos", "h_people": "pessoas", "h_received": "recebidos",
        "languages": "Linguagens", "by_bytes_top": "por bytes · top 5", "by_bytes": "por bytes",
        "no_lang": "Sem dados de linguagens", "no_lang_hint": "Envie algum código para ver a mistura.",
        "top_repos": "Principais repositórios", "ranked": "por estrelas", "ranked_top": "por estrelas · top {n}",
        "no_repos": "Nenhum repositório público", "no_repos_hint": "Os projetos com estrelas aparecerão aqui.",
        "no_desc": "Sem descrição", "repo_updated": "Atualizado em {month}",
        "col_name": "Nome", "col_lang": "Linguagem", "col_stars": "Estrelas", "col_forks": "Forks",
        "showing": "Mostrando 1–{n} de {total} repositórios públicos",
        "insights": "Insights do perfil", "cur_streak": "Sequência atual", "long_streak": "Maior sequência",
        "contrib_12": "Contribuições (12 meses)", "account_age": "Idade da conta",
        "n_day": "{n} dia", "n_days": "{n} dias", "n_year": "{n} ano", "n_years": "{n} anos",
        "activity": "Atividade", "last_12w": "· últimas 12 semanas", "no_activity": "Nenhuma atividade recente",
        "no_activity_hint": "Nenhuma contribuição nas últimas 12 semanas.",
        "total": "Total", "active_days": "Dias ativos", "busiest": "Dia de pico", "less": "Menos", "more": "Mais",
        "by_weekday": "Contribuições por dia da semana", "peak": "pico", "no_contrib": "Nenhuma contribuição registrada",
        "svg_title": "Estatísticas do GitHub de @{user}", "desc": "{name}: {commits} commits, {stars} estrelas",
        "desc_top": ", top {n} repositórios", "visitor": "Visitante de: {label}", "live": "AO VIVO",
    },
    "de": {
        "title": "Entwicklerübersicht", "search": "Repositories durchsuchen",
        "tab_overview": "Übersicht", "tab_repos": "Repositories", "tab_activity": "Aktivität",
        "refresh": "Aktualisieren", "export": "Exportieren", "share": "Teilen", "updated": "Aktualisiert: {date}",
        "follow": "Folgen", "view_profile": "Profil anzeigen",
        "k_commits": "Commits", "k_repos": "Repositories", "k_stars": "Sterne", "k_streak": "Aktive Serie",
        "k_prs": "Pull Requests", "k_followers": "Follower", "k_issues": "Issues", "k_forks": "Forks",
        "h_all_time": "insgesamt", "h_public": "öffentlich", "h_earned": "erhalten", "h_days": "Tage",
        "h_opened": "erstellt", "h_people": "Personen", "h_received": "erhalten",
        "languages": "Sprachen", "by_bytes_top": "nach Bytes · Top 5", "by_bytes": "nach Bytes",
        "no_lang": "Noch keine Sprachdaten", "no_lang_hint": "Lade Code hoch, um die Verteilung zu sehen.",
        "top_repos": "Top-Repositories", "ranked": "nach Sternen", "ranked_top": "nach Sternen · Top {n}",
        "no_repos": "Noch keine öffentlichen Repositories", "no_repos_hint": "Projekte mit Sternen erscheinen hier.",
        "no_desc": "Keine Beschreibung", "repo_updated": "Aktualisiert {month}",
        "col_name": "Name", "col_lang": "Sprache", "col_stars": "Sterne", "col_forks": "Forks",
        "showing": "1–{n} von {total} öffentlichen Repositories",
        "insights": "Profil-Insights", "cur_streak": "Aktuelle Serie", "long_streak": "Längste Serie",
        "contrib_12": "Beiträge (12 Mon.)", "account_age": "Kontoalter",
        "n_day": "{n} Tag", "n_days": "{n} Tage", "n_year": "{n} Jahr", "n_years": "{n} Jahre",
        "activity": "Aktivität", "last_12w": "· letzte 12 Wochen", "no_activity": "Keine aktuelle Aktivität",
        "no_activity_hint": "Keine Beiträge in den letzten 12 Wochen.",
        "total": "Gesamt", "active_days": "Aktive Tage", "busiest": "Spitzentag", "less": "Weniger", "more": "Mehr",
        "by_weekday": "Beiträge nach Wochentag", "peak": "Spitze", "no_contrib": "Noch keine Beiträge erfasst",
        "svg_title": "GitHub-Statistiken von @{user}", "desc": "{name}: {commits} Commits, {stars} Sterne",
        "desc_top": ", Top {n} Repositories", "visitor": "Besucher aus: {label}", "live": "LIVE",
    },
    "hi": {
        "title": "डेवलपर अवलोकन", "search": "रिपॉज़िटरी खोजें",
        "tab_overview": "अवलोकन", "tab_repos": "रिपॉज़िटरी", "tab_activity": "गतिविधि",
        "refresh": "रीफ़्रेश", "export": "एक्सपोर्ट", "share": "शेयर करें", "updated": "अपडेट: {date}",
        "follow": "फ़ॉलो करें", "view_profile": "प्रोफ़ाइल देखें",
        "k_commits": "कमिट", "k_repos": "रिपॉज़िटरी", "k_stars": "स्टार", "k_streak": "सक्रिय स्ट्रीक",
        "k_prs": "पुल रिक्वेस्ट", "k_followers": "फ़ॉलोअर", "k_issues": "इश्यू", "k_forks": "फ़ोर्क",
        "h_all_time": "कुल", "h_public": "सार्वजनिक", "h_earned": "मिले", "h_days": "दिन",
        "h_opened": "खोले गए", "h_people": "लोग", "h_received": "मिले",
        "languages": "भाषाएँ", "by_bytes_top": "बाइट्स के अनुसार · टॉप 5", "by_bytes": "बाइट्स के अनुसार",
        "no_lang": "अभी भाषा का डेटा नहीं", "no_lang_hint": "मिश्रण देखने के लिए कुछ कोड पुश करें।",
        "top_repos": "टॉप रिपॉज़िटरी", "ranked": "स्टार के अनुसार", "ranked_top": "स्टार के अनुसार · टॉप {n}",
        "no_repos": "अभी कोई सार्वजनिक रिपॉज़िटरी नहीं", "no_repos_hint": "स्टार वाले प्रोजेक्ट यहाँ दिखेंगे।",
        "no_desc": "कोई विवरण नहीं", "repo_updated": "अपडेट: {month}",
        "col_name": "नाम", "col_lang": "भाषा", "col_stars": "स्टार", "col_forks": "फ़ोर्क",
        "showing": "{total} में से 1–{n} सार्वजनिक रिपॉज़िटरी",
        "insights": "प्रोफ़ाइल इनसाइट", "cur_streak": "मौजूदा स्ट्रीक", "long_streak": "सबसे लंबी स्ट्रीक",
        "contrib_12": "योगदान (12 महीने)", "account_age": "अकाउंट की उम्र",
        "n_day": "{n} दिन", "n_days": "{n} दिन", "n_year": "{n} साल", "n_years": "{n} साल",
        "activity": "गतिविधि", "last_12w": "· पिछले 12 हफ़्ते", "no_activity": "हाल में कोई गतिविधि नहीं",
        "no_activity_hint": "पिछले 12 हफ़्तों में कोई योगदान नहीं।",
        "total": "कुल", "active_days": "सक्रिय दिन", "busiest": "सबसे व्यस्त दिन", "less": "कम", "more": "ज़्यादा",
        "by_weekday": "सप्ताह के दिन के अनुसार योगदान", "peak": "शिखर", "no_contrib": "अभी कोई योगदान दर्ज नहीं",
        "svg_title": "@{user} के GitHub आँकड़े", "desc": "{name}: {commits} कमिट, {stars} स्टार",
        "desc_top": ", टॉप {n} रिपॉज़िटरी", "visitor": "विज़िटर का स्थान: {label}", "live": "लाइव",
    },
    "zh": {
        "title": "开发者概览", "search": "搜索仓库",
        "tab_overview": "概览", "tab_repos": "仓库", "tab_activity": "活动",
        "refresh": "刷新", "export": "导出", "share": "共享", "updated": "更新于 {date}",
        "follow": "关注", "view_profile": "查看资料",
        "k_commits": "提交", "k_repos": "仓库", "k_stars": "星标", "k_streak": "连续活跃",
        "k_prs": "拉取请求", "k_followers": "关注者", "k_issues": "议题", "k_forks": "复刻",
        "h_all_time": "累计", "h_public": "公开", "h_earned": "获得", "h_days": "天",
        "h_opened": "已创建", "h_people": "人", "h_received": "获得",
        "languages": "语言", "by_bytes_top": "按字节 · 前 5", "by_bytes": "按字节",
        "no_lang": "暂无语言数据", "no_lang_hint": "推送一些代码即可查看构成。",
        "top_repos": "热门仓库", "ranked": "按星标排序", "ranked_top": "按星标排序 · 前 {n}",
        "no_repos": "暂无公开仓库", "no_repos_hint": "获得星标的项目会显示在这里。",
        "no_desc": "暂无描述", "repo_updated": "更新于 {month}",
        "col_name": "名称", "col_lang": "语言", "col_stars": "星标", "col_forks": "复刻",
        "showing": "显示第 1–{n} 个，共 {total} 个公开仓库",
        "insights": "资料洞察", "cur_streak": "当前连续", "long_streak": "最长连续",
        "contrib_12": "贡献（12 个月）", "account_age": "账号年龄",
        "n_day": "{n} 天", "n_days": "{n} 天", "n_year": "{n} 年", "n_years": "{n} 年",
        "activity": "活动", "last_12w": "· 最近 12 周", "no_activity": "近期无活动",
        "no_activity_hint": "最近 12 周没有任何贡献。",
        "total": "总计", "active_days": "活跃天数", "busiest": "最忙一天", "less": "少", "more": "多",
        "by_weekday": "按星期统计的贡献", "peak": "峰值", "no_contrib": "尚无贡献记录",
        "svg_title": "@{user} 的 GitHub 统计", "desc": "{name}：{commits} 次提交，{stars} 个星标",
        "desc_top": "，前 {n} 个仓库", "visitor": "访客来自：{label}", "live": "实时",
    },
    "ja": {
        "title": "開発者の概要", "search": "リポジトリを検索",
        "tab_overview": "概要", "tab_repos": "リポジトリ", "tab_activity": "アクティビティ",
        "refresh": "更新", "export": "エクスポート", "share": "共有", "updated": "更新日: {date}",
        "follow": "フォロー", "view_profile": "プロフィール",
        "k_commits": "コミット", "k_repos": "リポジトリ", "k_stars": "スター", "k_streak": "連続記録",
        "k_prs": "プルリク", "k_followers": "フォロワー", "k_issues": "Issue", "k_forks": "フォーク",
        "h_all_time": "累計", "h_public": "公開", "h_earned": "獲得", "h_days": "日",
        "h_opened": "作成", "h_people": "人", "h_received": "獲得",
        "languages": "言語", "by_bytes_top": "バイト数順 · 上位 5", "by_bytes": "バイト数順",
        "no_lang": "言語データはまだありません", "no_lang_hint": "コードをプッシュすると構成が表示されます。",
        "top_repos": "人気のリポジトリ", "ranked": "スター順", "ranked_top": "スター順 · 上位 {n}",
        "no_repos": "公開リポジトリはまだありません", "no_repos_hint": "スター付きのプロジェクトがここに表示されます。",
        "no_desc": "説明なし", "repo_updated": "更新: {month}",
        "col_name": "名前", "col_lang": "言語", "col_stars": "スター", "col_forks": "フォーク",
        "showing": "公開リポジトリ {total} 件中 1–{n} 件を表示",
        "insights": "プロフィール分析", "cur_streak": "現在の連続記録", "long_streak": "最長の連続記録",
        "contrib_12": "過去 12 か月の貢献", "account_age": "アカウント歴",
        "n_day": "{n} 日", "n_days": "{n} 日", "n_year": "{n} 年", "n_years": "{n} 年",
        "activity": "アクティビティ", "last_12w": "· 過去 12 週間", "no_activity": "最近のアクティビティなし",
        "no_activity_hint": "過去 12 週間のコントリビューションはありません。",
        "total": "合計", "active_days": "活動日数", "busiest": "最多の日", "less": "少", "more": "多",
        "by_weekday": "曜日別コントリビューション", "peak": "ピーク", "no_contrib": "コントリビューションの記録なし",
        "svg_title": "@{user} の GitHub 統計", "desc": "{name}: コミット {commits} 件、スター {stars} 個",
        "desc_top": "、上位 {n} リポジトリ", "visitor": "訪問者の場所: {label}", "live": "ライブ",
    },
}


@dataclass(frozen=True)
class Palette:
    canvas: str
    card: str
    stroke: str
    text: str
    sub: str
    brand: str        # fills: tab underline, bars, accents
    link: str         # link-colored text
    button: str       # primary button fill
    track: str
    shadow: str
    error: str
    error_bg: str
    error_stroke: str
    suite: str        # suite header bar
    suite_fg: str
    search: str
    search_fg: str
    ribbon: str
    hover: str        # selected / hovered grid row
    grid_head: str
    heat: tuple[str, str, str, str]
    bar_soft: str
    persona: str
    persona_fg: str
    success: str


LIGHT = Palette(
    canvas="#F5F5F5", card="#FFFFFF", stroke="#E0E0E0", text="#242424", sub="#616161",
    brand="#0F6CBD", link="#0F6CBD", button="#0F6CBD", track="#EBEBEB", shadow=".14",
    error="#C50F1F", error_bg="#FDF3F4", error_stroke="#EEACB2",
    suite="#0F6CBD", suite_fg="#FFFFFF", search="#FFFFFF", search_fg="#616161",
    ribbon="#FFFFFF", hover="#EBF3FC", grid_head="#FAFAFA",
    heat=("#CFE4FA", "#77B7F7", "#2886DE", "#0F548C"), bar_soft="#B4D6FA",
    persona="#CFE4FA", persona_fg="#0F548C", success="#107C10",
)
DARK = Palette(
    canvas="#1F1F1F", card="#292929", stroke="#3D3D3D", text="#FFFFFF", sub="#ADADAD",
    brand="#479EF5", link="#62ABF5", button="#115EA3", track="#3D3D3D", shadow=".5",
    error="#DC626D", error_bg="#3F1011", error_stroke="#751D1F",
    suite="#0F548C", suite_fg="#FFFFFF", search="#1F1F1F", search_fg="#ADADAD",
    ribbon="#292929", hover="#0A2E4A", grid_head="#2E2E2E",
    heat=("#0C3B5E", "#115EA3", "#2886DE", "#77B7F7"), bar_soft="#1C4A75",
    persona="#0C3B5E", persona_fg="#96C6FA", success="#54B054",
)


def _icon(kind: str, cx: float, cy: float, color: str) -> str:
    """Small 16px line icons drawn around (cx, cy)."""
    stroke = f'fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "commits":
        return (f'<circle cx="{cx}" cy="{cy}" r="3.6" {stroke}/>'
                f'<path d="M{cx - 8},{cy} H{cx - 3.6} M{cx + 3.6},{cy} H{cx + 8}" {stroke}/>')
    if kind == "repos":
        return (f'<path d="M{cx - 6},{cy + 6} V{cy - 6} a2,2 0 0 1 2,-2 H{cx + 6} V{cy + 4} H{cx - 4} '
                f'a2,2 0 0 0 -2,2" {stroke}/>')
    if kind == "stars":
        return f'<polygon points="{star_points(cx, cy + 0.5, 7.5, 3.2)}" {stroke}/>'
    if kind == "streak":
        return f'<path d="M{cx + 1},{cy - 8} L{cx - 5},{cy + 1} H{cx} L{cx - 1},{cy + 8} L{cx + 5},{cy - 1} H{cx} Z" {stroke}/>'
    if kind == "prs":
        return (f'<circle cx="{cx - 4}" cy="{cy - 5}" r="2" {stroke}/><circle cx="{cx - 4}" cy="{cy + 5}" r="2" {stroke}/>'
                f'<circle cx="{cx + 4}" cy="{cy + 5}" r="2" {stroke}/>'
                f'<path d="M{cx - 4},{cy - 3} V{cy + 3} M{cx + 4},{cy + 3} V{cy - 2} a2,2 0 0 0 -2,-2 H{cx}" {stroke}/>')
    if kind == "code":
        return f'<path d="M{cx - 3},{cy - 6} L{cx - 9},{cy} L{cx - 3},{cy + 6} M{cx + 3},{cy - 6} L{cx + 9},{cy} L{cx + 3},{cy + 6}" {stroke}/>'
    if kind == "issues":
        return (f'<circle cx="{cx}" cy="{cy}" r="7" {stroke}/>'
                f'<circle cx="{cx}" cy="{cy}" r="1.4" fill="{color}"/>')
    if kind == "forks":
        return (f'<circle cx="{cx - 4.5}" cy="{cy - 5.5}" r="2" {stroke}/><circle cx="{cx + 4.5}" cy="{cy - 5.5}" r="2" {stroke}/>'
                f'<circle cx="{cx}" cy="{cy + 6}" r="2" {stroke}/>'
                f'<path d="M{cx - 4.5},{cy - 3.5} V{cy - 2} a2,2 0 0 0 2,2 H{cx + 2.5} a2,2 0 0 0 2,-2 V{cy - 3.5} M{cx},{cy} V{cy + 4}" {stroke}/>')
    if kind == "search":
        return f'<circle cx="{cx - 1.5}" cy="{cy - 1.5}" r="4.8" {stroke}/><path d="M{cx + 2},{cy + 2} L{cx + 6},{cy + 6}" {stroke}/>'
    if kind == "bell":
        return (f'<path d="M{cx - 6},{cy + 4} H{cx + 6} L{cx + 4.5},{cy + 2} V{cy - 2} a4.5,4.5 0 0 0 -9,0 V{cy + 2} Z" {stroke}/>'
                f'<path d="M{cx - 2},{cy + 6.5} a2,2 0 0 0 4,0" {stroke}/>')
    if kind == "gear":
        return (f'<circle cx="{cx}" cy="{cy}" r="2.6" {stroke}/>'
                f'<circle cx="{cx}" cy="{cy}" r="6.4" {stroke} stroke-dasharray="3.1 1.9"/>')
    if kind == "help":
        return (f'<circle cx="{cx}" cy="{cy}" r="7" {stroke}/>'
                f'<path d="M{cx - 2.2},{cy - 2} a2.3,2.3 0 1 1 3.2,2.1 c-.7,.3 -1,.8 -1,1.5" {stroke}/>'
                f'<circle cx="{cx}" cy="{cy + 4.2}" r=".9" fill="{color}"/>')
    if kind == "refresh":
        return (f'<path d="M{cx + 5.5},{cy - 2} a6,6 0 1 0 .5,4" {stroke}/>'
                f'<path d="M{cx + 6},{cy - 6.5} V{cy - 1.5} H{cx + 1}" {stroke}/>')
    if kind == "export":
        return (f'<path d="M{cx},{cy - 6.5} V{cy + 3} M{cx - 4},{cy - 1} L{cx},{cy + 3} L{cx + 4},{cy - 1}" {stroke}/>'
                f'<path d="M{cx - 6.5},{cy + 6.5} H{cx + 6.5}" {stroke}/>')
    if kind == "share":
        return (f'<path d="M{cx - 5},{cy - 1} V{cy + 6} H{cx + 5} V{cy - 1}" {stroke}/>'
                f'<path d="M{cx},{cy + 2} V{cy - 7} M{cx - 3.5},{cy - 3.5} L{cx},{cy - 7} L{cx + 3.5},{cy - 3.5}" {stroke}/>')
    if kind == "filter":
        return f'<path d="M{cx - 6.5},{cy - 5} H{cx + 6.5} L{cx + 1.5},{cy + 1} V{cy + 6} L{cx - 1.5},{cy + 4.5} V{cy + 1} Z" {stroke}/>'
    if kind == "pin":
        return (f'<path d="M{cx},{cy - 8} a6,6 0 0 1 6,6 c0,4.5 -6,10 -6,10 c0,0 -6,-5.5 -6,-10 a6,6 0 0 1 6,-6 z" {stroke}/>'
                f'<circle cx="{cx}" cy="{cy - 2}" r="2" {stroke}/>')
    # followers / generic person
    return (f'<circle cx="{cx}" cy="{cy - 3}" r="3.4" {stroke}/>'
            f'<path d="M{cx - 6},{cy + 7} a6,5 0 0 1 12,0" {stroke}/>')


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


def _text_w(text: str, size: float, bold: bool = False) -> float:
    return sum(_glyph(ch) for ch in text) * size * (1.06 if bold else 1.0)


def _fit(text: str | None, max_px: float, size: float, bold: bool = False) -> str:
    """truncate() by estimated rendered width, so wide glyphs (W, M, CJK) never overflow a column."""
    width = _glyph
    text = " ".join((text or "").split())
    budget = max_px / (size * (1.06 if bold else 1.0))
    used = 0.0
    for i, ch in enumerate(text):
        used += width(ch)
        if used > budget:
            return text[: max(1, i - 1)].rstrip() + "…"
    return text


def _initials(stats: UserStats) -> str:
    words = [w for w in (stats.display_name or "").split() if w[:1].isalnum()]
    letters = "".join(w[0] for w in words[:2]) or (stats.username or "?")[:1]
    return letters.upper()[:2]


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


class FluentTheme(Theme):
    id = "fluent"
    name = "Fluent"
    default_mode = "light"
    group = "corporate"
    description = ("Visual de app corporativo de produtividade (Fluent 2): barra de suíte azul, ribbon com abas, "
                   "cards elevados e data grid. layout=full traz o top 10, KPIs, heatmap e dias da semana.")
    modes = ("light", "dark")
    layouts = ("compact", "full")

    width = 800

    def _palette(self, opts: RenderOptions) -> Palette:
        return LIGHT if opts.mode == "light" else DARK

    def _style(self, pal: Palette) -> str:
        return (
            f".f{{font-family:{SANS}}}.t{{fill:{pal.text}}}.sb{{fill:{pal.sub}}}.a{{fill:{pal.link}}}"
            f".w{{fill:{pal.suite_fg}}}.hd{{fill:{pal.sub};font-weight:600}}"
            ".in{animation:in .5s ease-out both}@keyframes in{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}"
            ".grow{transform-box:fill-box;transform-origin:left;animation:grow .9s ease-out both}"
            "@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
            ".up{transform-box:fill-box;transform-origin:bottom;animation:up .8s ease-out both}"
            "@keyframes up{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
        )

    def _defs(self, pal: Palette, stats: UserStats | None = None, opts: RenderOptions | None = None) -> str:
        avatar = ""
        if stats is not None and opts is not None and opts.show("avatar") and stats.avatar_b64:
            # declared once, reused by the suite-bar "me" control and the page header persona
            avatar = (f'<symbol id="avs" viewBox="0 0 1 1"><image href="{esc(stats.avatar_b64)}" width="1" height="1" '
                      'preserveAspectRatio="xMidYMid slice"/></symbol>')
        return (
            '<defs><filter id="sh" x="-10%" y="-10%" width="120%" height="140%">'
            f'<feDropShadow dx="0" dy="0" stdDeviation="1" flood-color="#000" flood-opacity="{float(pal.shadow) * .85:.2f}"/>'
            f'<feDropShadow dx="0" dy="2" stdDeviation="2" flood-color="#000" flood-opacity="{pal.shadow}"/></filter>'
            f"{avatar}</defs>"
        )

    def _card(self, pal: Palette, x: float, y: float, w: float, h: float, delay: float = 0) -> str:
        return (f'<rect class="in" style="animation-delay:{delay:.2f}s" x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="8" '
                f'fill="{pal.card}" stroke="{pal.stroke}" stroke-opacity=".6" filter="url(#sh)"/>')

    def _card_title(self, pal: Palette, x: float, y: float, w: float, title: str, caption: str = "") -> str:
        cap_w = 0.0
        if caption:
            caption = _fit(caption, (w - 36) * 0.5, 11)
            cap_w = _text_w(caption, 11) + 12
        title = _fit(title, w - 36 - cap_w, 14, True)
        out = f'<text x="{x + 18:.1f}" y="{y + 30}" class="f t" font-size="14" font-weight="600">{esc(title)}</text>'
        if caption:
            out += f'<text x="{x + w - 18:.1f}" y="{y + 30}" text-anchor="end" class="f sb" font-size="11">{esc(caption)}</text>'
        return out

    # ------------------------------------------------------------------ chrome

    def _persona(self, stats: UserStats, opts: RenderOptions, pal: Palette, cx: float, cy: float, r: float,
                 clip_id: str, ring: str) -> str:
        """Round avatar (shared <symbol>) or initials, like the suite 'me' control."""
        if opts.show("avatar") and stats.avatar_b64:
            return (f'<clipPath id="{clip_id}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
                    f'<g clip-path="url(#{clip_id})"><use href="#avs" x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}"/></g>'
                    f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{ring}" stroke-opacity=".5"/>')
        if not opts.show("avatar"):
            return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{pal.persona}"/>'
                    + f'<g transform="translate({cx},{cy + r * 0.06:.1f}) scale({r / 13:.2f})">'
                    + _icon("followers", 0, 0, pal.persona_fg) + "</g>")
        return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{pal.persona}"/>'
                f'<text x="{cx}" y="{cy + r * 0.36:.1f}" text-anchor="middle" class="f" font-size="{r * 0.9:.1f}" '
                f'font-weight="600" fill="{pal.persona_fg}">{esc(_initials(stats))}</text>')

    def _suite_bar(self, stats: UserStats, opts: RenderOptions, pal: Palette, h: int = 48) -> str:
        w, mid = self.width, h / 2
        dots = "".join(
            f'<circle cx="{18 + c * 6}" cy="{mid - 6 + r * 6}" r="1.6" fill="{pal.suite_fg}"/>'
            for r in range(3) for c in range(3)
        )
        tx = pick(TEXT, opts.lang)
        title = _fit(opts.custom_title or tx["title"], 196, 15, True)
        sx, sw, sh = 260, 280, 30
        return (
            f'<rect width="{w}" height="{h}" fill="{pal.suite}"/>'
            f"{dots}"
            f'<line x1="46" y1="{mid - 11}" x2="46" y2="{mid + 11}" stroke="{pal.suite_fg}" stroke-opacity=".35"/>'
            f'<text x="58" y="{mid + 5}" class="f w" font-size="15" font-weight="600">{esc(title)}</text>'
            f'<rect x="{sx}" y="{mid - sh / 2}" width="{sw}" height="{sh}" rx="4" fill="{pal.search}" fill-opacity=".94"/>'
            + _icon("search", sx + 18, mid, pal.search_fg)
            + f'<text x="{sx + 34}" y="{mid + 4.5}" class="f" font-size="13" fill="{pal.search_fg}">{esc(_fit(tx["search"], sw - 46, 13))}</text>'
            + _icon("help", w - 128, mid, pal.suite_fg)
            + _icon("gear", w - 96, mid, pal.suite_fg)
            + _icon("bell", w - 64, mid, pal.suite_fg)
            + f'<circle cx="{w - 58}" cy="{mid - 7}" r="3" fill="#C50F1F" stroke="{pal.suite}" stroke-width="1.5"/>'
            + self._persona(stats, opts, pal, w - 28, mid, 14, "avs1", pal.suite_fg)
        )

    def _ribbon(self, opts: RenderOptions, pal: Palette, y: int = 48, h: int = 44) -> str:
        w = self.width
        tx = pick(TEXT, opts.lang)
        tabs = [tx["tab_overview"]]
        if opts.show("top_repos"):
            tabs.append(tx["tab_repos"])
        if opts.show("activity"):
            tabs.append(tx["tab_activity"])
        out = [f'<rect y="{y}" width="{w}" height="{h}" fill="{pal.ribbon}"/>',
               f'<line x1="0" y1="{y + h - .5}" x2="{w}" y2="{y + h - .5}" stroke="{pal.stroke}"/>']
        x = 24.0
        for i, tab in enumerate(tabs):
            tw = _text_w(tab, 13, i == 0)
            if i == 0:
                out.append(f'<text x="{x:.1f}" y="{y + 27}" class="f t" font-size="13" font-weight="600">{esc(tab)}</text>'
                           f'<rect x="{x:.1f}" y="{y + h - 4}" width="{tw:.1f}" height="3" rx="1.5" fill="{pal.brand}"/>')
            else:
                out.append(f'<text x="{x:.1f}" y="{y + 27}" class="f sb" font-size="13">{esc(tab)}</text>')
            x += tw + 22
        x += 2
        out.append(f'<line x1="{x:.1f}" y1="{y + 12}" x2="{x:.1f}" y2="{y + h - 12}" stroke="{pal.stroke}"/>')
        x += 16
        for icon, key in (("refresh", "refresh"), ("export", "export"), ("share", "share")):
            label = tx[key]
            out.append(_icon(icon, x + 7, y + 22, pal.brand)
                       + f'<text x="{x + 20:.1f}" y="{y + 26.5}" class="f t" font-size="12.5">{esc(label)}</text>')
            x += 20 + _text_w(label, 12.5) + 16
        today = fmt_date(datetime.now(timezone.utc), opts.lang)
        room = w - 24 - x - 4
        stamp = tx["updated"].format(date=today)
        if _text_w(stamp, 11.5) > room:
            stamp = today  # no room for the label in long languages: keep the date only
        out.append(f'<text x="{w - 24}" y="{y + 26.5}" text-anchor="end" class="f sb" font-size="11.5">'
                   f'{esc(_fit(stamp, room, 11.5))}</text>')
        return "".join(out)

    def _page_header(self, stats: UserStats, opts: RenderOptions, pal: Palette, y: int, size: int,
                     name_px: int) -> str:
        """Persona + display name + meta line, plus primary/secondary buttons at the right."""
        tx = pick(TEXT, opts.lang)
        r = size / 2
        cy = y + r
        out = [self._persona(stats, opts, pal, 24 + r, cy, r, "avs2", pal.stroke)]
        name_x = 24 + size + 14
        # buttons: secondary (outline) + primary (brand fill), sized from the translated labels
        follow, view = _fit(tx["follow"], 110, 13, True), _fit(tx["view_profile"], 130, 13, True)
        w1 = max(84.0, 32 + _text_w(follow, 13, True) + 14)
        w2 = max(96.0, _text_w(view, 13, True) + 30)
        bx2 = self.width - 24 - w2
        bx1 = bx2 - 8 - w1
        by = cy - 16
        meta = " · ".join(p for p in (f"@{stats.username}", stats.location, stats.company) if p)
        budget = bx1 - 16 - name_x
        out.append(
            f'<text x="{name_x}" y="{cy - 3:.1f}" class="f t"{fit_name(name_of(stats), budget, name_px, bold=True)} font-weight="600">'
            f'{esc(name_of(stats))}</text>'
            f'<text x="{name_x}" y="{cy + 16:.1f}" class="f sb" font-size="12">{esc(_fit(meta, budget, 12))}</text>'
        )
        out.append(
            f'<rect x="{bx1:.1f}" y="{by:.1f}" width="{w1:.1f}" height="32" rx="4" fill="{pal.card}" stroke="{pal.stroke}"/>'
            + _icon("followers", bx1 + 20, cy, pal.text)
            + f'<text x="{bx1 + 32:.1f}" y="{cy + 4.5:.1f}" class="f t" font-size="13" font-weight="600">{esc(follow)}</text>'
            f'<rect x="{bx2:.1f}" y="{by:.1f}" width="{w2:.1f}" height="32" rx="4" fill="{pal.button}"/>'
            f'<text x="{bx2 + w2 / 2:.1f}" y="{cy + 4.5:.1f}" text-anchor="middle" class="f" fill="#FFFFFF" font-size="13" '
            f'font-weight="600">{esc(view)}</text>'
        )
        return "".join(out)

    # ------------------------------------------------------------------ compact layout

    def _kpis(self, stats: UserStats, opts: RenderOptions, pal: Palette, y: int, h: int) -> str:
        tx = pick(TEXT, opts.lang)
        candidates = [
            ("commits", tx["k_commits"], fmt_int(stats.total_commits), tx["h_all_time"]),
            ("repos", tx["k_repos"], fmt_int(stats.public_repos), tx["h_public"]),
            ("stars", tx["k_stars"], fmt_int(stats.total_stars), tx["h_earned"]),
            ("streak", tx["k_streak"], str(stats.streak_days), tx["h_days"]),
            ("prs", tx["k_prs"], fmt_int(stats.total_prs), tx["h_opened"]),
            ("followers", tx["k_followers"], fmt_int(stats.followers), tx["h_people"]),
        ]
        cards = [c for c in candidates if opts.show(c[0])][:4]
        if not cards:
            return ""
        gap, x0, total = 12, 24, self.width - 48
        cw = (total - gap * (len(cards) - 1)) / len(cards)
        out = []
        for i, (key, label, value, hint) in enumerate(cards):
            x = x0 + i * (cw + gap)
            out.append(self._card(pal, x, y, cw, h, i * 0.08))
            hint_room = cw - 32 - _text_w(value, 26, True) - 8
            out.append(
                f'<g class="in" style="animation-delay:{i * 0.08:.2f}s">'
                f'<text x="{x + 16:.1f}" y="{y + 26}" class="f t" font-size="12.5" font-weight="600">'
                f'{esc(_fit(label, cw - 60, 12.5, True))}</text>'
                f'<circle cx="{x + cw - 28:.1f}" cy="{y + 22}" r="13" fill="{pal.hover}"/>'
                f'{_icon(key, x + cw - 28, y + 22, pal.brand)}'
                f'<text x="{x + 16:.1f}" y="{y + h - 18}" class="f t" font-size="26" font-weight="600">{esc(value)}</text>'
                f'<text x="{x + cw - 16:.1f}" y="{y + h - 19}" text-anchor="end" class="f sb" font-size="11">'
                f'{esc(_fit(hint, hint_room, 11))}</text>'
                "</g>"
            )
        return "".join(out)

    def _languages(self, stats: UserStats, pal: Palette, tx: dict, x: float, y: int, w: float, h: int) -> str:
        out = [self._card(pal, x, y, w, h, 0.3), self._card_title(pal, x, y, w, tx["languages"], tx["by_bytes_top"])]
        langs = stats.languages[:5]
        if not langs:
            out.append(self._empty(pal, x + w / 2, y + h / 2 + 12, "code", tx["no_lang"], tx["no_lang_hint"], w))
            return "".join(out)
        bar_w = w - 36
        total = sum(lang.percentage for lang in langs) or 1
        out.append(f'<clipPath id="lb"><rect x="{x + 18:.1f}" y="{y + 46}" width="{bar_w:.1f}" height="8" rx="4"/></clipPath>')
        out.append(f'<g clip-path="url(#lb)"><rect x="{x + 18:.1f}" y="{y + 46}" width="{bar_w:.1f}" height="8" fill="{pal.track}"/>')
        cursor = x + 18
        for lang in langs:
            seg = bar_w * lang.percentage / total
            out.append(f'<rect class="grow" x="{cursor:.1f}" y="{y + 46}" width="{seg:.1f}" height="8" fill="{esc(lang.color)}"/>')
            cursor += seg
        out.append("</g>")
        for i, lang in enumerate(langs):
            ry = y + 86 + i * 28
            track_x, track_w = x + w * 0.46, w * 0.32
            out.append(
                f'<circle cx="{x + 23:.1f}" cy="{ry - 4}" r="4.5" fill="{esc(lang.color)}"/>'
                f'<text x="{x + 36:.1f}" y="{ry}" class="f t" font-size="12.5">{esc(_fit(lang.name, track_x - x - 46, 12.5))}</text>'
                f'<rect x="{track_x:.1f}" y="{ry - 6}" width="{track_w:.1f}" height="4" rx="2" fill="{pal.track}"/>'
                f'<rect class="grow" x="{track_x:.1f}" y="{ry - 6}" width="{max(2, track_w * lang.percentage / 100):.1f}" '
                f'height="4" rx="2" fill="{pal.brand}"/>'
                f'<text x="{x + w - 18:.1f}" y="{ry}" text-anchor="end" class="f sb" font-size="12">{lang.percentage:.1f}%</text>'
            )
        return "".join(out)

    def _deliverables(self, stats: UserStats, pal: Palette, tx: dict, ui_lang: str,
                      x: float, y: int, w: float, h: int) -> str:
        out = [self._card(pal, x, y, w, h, 0.4), self._card_title(pal, x, y, w, tx["top_repos"], tx["ranked"])]
        if not stats.top_repos:
            out.append(self._empty(pal, x + w / 2, y + h / 2 + 12, "repos", tx["no_repos"], tx["no_repos_hint"], w))
            return "".join(out)
        for i, repo in enumerate(stats.top_repos[:3]):
            ry = y + 64 + i * 56
            if i:
                out.append(f'<line x1="{x + 18:.1f}" y1="{ry - 19}" x2="{x + w - 18:.1f}" y2="{ry - 19}" stroke="{pal.stroke}" stroke-opacity=".8"/>')
            else:
                out.append(f'<rect x="{x + 1:.1f}" y="{ry - 18}" width="{w - 2:.1f}" height="54" fill="{pal.hover}"/>'
                           f'<rect x="{x + 1:.1f}" y="{ry - 14}" width="3" height="46" rx="1.5" fill="{pal.brand}"/>')
            stars = f"★ {fmt_compact(repo.stars)}"
            meta_x = x + 18
            badge = ""
            if repo.primary_language:
                lang = _fit(repo.primary_language, 90, 11)
                bw = _text_w(lang, 11) + 24
                badge = (
                    f'<rect x="{meta_x:.1f}" y="{ry + 22}" width="{bw:.1f}" height="17" rx="4" fill="{pal.canvas}" stroke="{pal.stroke}"/>'
                    f'<circle cx="{meta_x + 10:.1f}" cy="{ry + 30.5}" r="3.5" fill="{esc(repo.language_color)}"/>'
                    f'<text x="{meta_x + 18:.1f}" y="{ry + 34.5}" class="f t" font-size="11">{esc(lang)}</text>'
                )
                meta_x += bw + 10
            updated = fmt_month(repo.updated_at, ui_lang)
            stamp = _fit(tx["repo_updated"].format(month=updated), x + w - 18 - meta_x, 11) if updated else ""
            out.append(
                f'<text x="{x + 18:.1f}" y="{ry}" class="f a" font-size="13.5" font-weight="600">'
                f'{esc(_fit(repo.name, w - 110, 13.5, True))}</text>'
                f'<text x="{x + w - 18:.1f}" y="{ry}" text-anchor="end" class="f t" font-size="12" font-weight="600">{esc(stars)}</text>'
                f'<text x="{x + 18:.1f}" y="{ry + 16}" class="f sb" font-size="11.5">'
                f'{esc(_fit(repo.description or tx["no_desc"], w - 36, 11.5))}</text>'
                f"{badge}"
                + (f'<text x="{meta_x:.1f}" y="{ry + 34.5}" class="f sb" font-size="11">{esc(stamp)}</text>' if stamp else "")
            )
        return "".join(out)

    def _render_compact(self, stats: UserStats, opts: RenderOptions) -> str:
        pal = self._palette(opts)
        tx = pick(TEXT, opts.lang)
        w = self.width
        body = [self._defs(pal, stats, opts), "", self._suite_bar(stats, opts, pal, 44)]
        body.append(self._page_header(stats, opts, pal, 58, 40, 18))
        y = 114
        kpis = self._kpis(stats, opts, pal, y, 80)
        if kpis:
            body.append(kpis)
            y += 80 + 14
        show_lang, show_repos = opts.show("languages"), opts.show("top_repos")
        panel_h = 228
        if show_lang and show_repos:
            body.append(self._languages(stats, pal, tx, 24, y, 340, panel_h))
            body.append(self._deliverables(stats, pal, tx, opts.lang, 376, y, 400, panel_h))
        elif show_lang:
            body.append(self._languages(stats, pal, tx, 24, y, w - 48, panel_h))
        elif show_repos:
            body.append(self._deliverables(stats, pal, tx, opts.lang, 24, y, w - 48, panel_h))
        if show_lang or show_repos:
            y += panel_h
        h = y + 20
        body[1] = f'<rect width="{w}" height="{h}" fill="{pal.canvas}"/>'
        desc = tx["desc"].format(name=stats.display_name, commits=stats.total_commits, stars=stats.total_stars)
        return self._document(w, h, body, pal, stats, tx, desc)

    def _document(self, w: int, h: int, body: list[str], pal: Palette, stats: UserStats, tx: dict, desc: str) -> str:
        # clip everything to a rounded window so the suite bar gets rounded top corners
        content = (f'<clipPath id="win"><rect width="{w}" height="{h}" rx="8"/></clipPath>'
                   f'<g clip-path="url(#win)">{"".join(body[1:])}</g>'
                   f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="8" fill="none" stroke="{pal.stroke}"/>')
        return svg_document(w, h, body[0] + content, style=self._style(pal),
                            title=tx["svg_title"].format(user=stats.username), desc=desc)

    # ------------------------------------------------------------------ full layout

    def _empty(self, pal: Palette, cx: float, cy: float, icon: str, title: str, hint: str, w: float = 300) -> str:
        title, hint = _fit(title, w - 36, 13, True), _fit(hint, w - 36, 11.5)
        return (
            f'<g class="in" style="animation-delay:.3s">'
            f'<circle cx="{cx:.1f}" cy="{cy - 24:.1f}" r="20" fill="{pal.hover}"/>'
            f'{_icon(icon, cx, cy - 24, pal.brand)}'
            f'<text x="{cx:.1f}" y="{cy + 14:.1f}" text-anchor="middle" class="f t" font-size="13" font-weight="600">{esc(title)}</text>'
            f'<text x="{cx:.1f}" y="{cy + 32:.1f}" text-anchor="middle" class="f sb" font-size="11.5">{esc(hint)}</text>'
            "</g>"
        )

    def _full_kpis(self, stats: UserStats, opts: RenderOptions, pal: Palette, y: int) -> str:
        tx = pick(TEXT, opts.lang)
        candidates = [
            ("commits", tx["k_commits"], stats.total_commits, tx["h_all_time"]),
            ("prs", tx["k_prs"], stats.total_prs, tx["h_opened"]),
            ("issues", tx["k_issues"], stats.total_issues, tx["h_opened"]),
            ("stars", tx["k_stars"], stats.total_stars, tx["h_earned"]),
            ("forks", tx["k_forks"], stats.total_forks, tx["h_received"]),
            ("followers", tx["k_followers"], stats.followers, tx["h_people"]),
        ]
        tiles = [c for c in candidates if opts.show(c[0])]
        if not tiles:
            return ""
        gap, total = 12, self.width - 48
        cw = (total - gap * (len(tiles) - 1)) / len(tiles)
        out = []
        for i, (key, label, value, hint) in enumerate(tiles):
            x = 24 + i * (cw + gap)
            shown = fmt_compact(value) if value >= 100_000 else fmt_int(value)
            out.append(self._card(pal, x, y, cw, 96, i * 0.06))
            out.append(
                f'<g class="in" style="animation-delay:{i * 0.06:.2f}s">'
                f'<text x="{x + 14:.1f}" y="{y + 25}" class="f t" font-size="12" font-weight="600">{esc(_fit(label, cw - 28, 12, True))}</text>'
                f'<circle cx="{x + cw - 25:.1f}" cy="{y + 76}" r="12" fill="{pal.hover}"/>'
                f'{_icon(key, x + cw - 25, y + 76, pal.brand)}'
                f'<text x="{x + 14:.1f}" y="{y + 64}" class="f t" font-size="24" font-weight="600">{esc(shown)}</text>'
                f'<text x="{x + 14:.1f}" y="{y + 83}" class="f sb" font-size="11">{esc(_fit(hint, cw - 54, 11))}</text>'
                "</g>"
            )
        return "".join(out)

    def _repo_grid(self, stats: UserStats, pal: Palette, tx: dict, x: float, y: int, w: float, h: int) -> str:
        repos = stats.top_repos[:10]
        out = [
            self._card(pal, x, y, w, h, 0.2),
            f'<g class="in" style="animation-delay:.2s">'
            + self._card_title(pal, x, y, w, tx["top_repos"], tx["ranked_top"].format(n=len(repos) or 10))
            + "</g>",
        ]
        if not repos:
            out.append(self._empty(pal, x + w / 2, y + h / 2 + 10, "repos", tx["no_repos"], tx["no_repos_hint"], w))
            return "".join(out)
        forks_end = x + w - 18
        stars_end = forks_end - 56
        bar_w = 110 if w > 600 else 56
        bar_x = stars_end - 44 - bar_w
        lang_x = bar_x - 104
        name_x = x + 64
        hy = y + 44
        col_name = _fit(tx["col_name"], lang_x - name_x - 30, 12, True)
        col_lang = _fit(tx["col_lang"], bar_x - lang_x - 8, 12, True)
        col_stars = _fit(tx["col_stars"], stars_end - bar_x - 14, 12, True)
        name_arrow = name_x + _text_w(col_name, 12, True) + 6
        stars_arrow = bar_x + _text_w(col_stars, 12, True) + 5
        col_forks = _fit(tx["col_forks"], forks_end - stars_arrow - 16, 12, True)  # header row: may use the stars gap
        out.append(
            f'<rect x="{x + 1:.1f}" y="{hy}" width="{w - 2:.1f}" height="30" fill="{pal.grid_head}"/>'
            f'<line x1="{x + 1:.1f}" y1="{hy}" x2="{x + w - 1:.1f}" y2="{hy}" stroke="{pal.stroke}"/>'
            f'<line x1="{x + 1:.1f}" y1="{hy + 30}" x2="{x + w - 1:.1f}" y2="{hy + 30}" stroke="{pal.stroke}"/>'
            f'<circle cx="{x + 24:.1f}" cy="{hy + 15}" r="6.5" fill="none" stroke="{pal.sub}" stroke-opacity=".7"/>'
            f'<text x="{x + 50:.1f}" y="{hy + 19.5}" text-anchor="end" class="f hd" font-size="12">#</text>'
            f'<text x="{name_x:.1f}" y="{hy + 19.5}" class="f hd" font-size="12">{esc(col_name)}</text>'
            f'<path d="M{name_arrow:.1f},{hy + 12} l3.5,4 l3.5,-4" fill="none" stroke="{pal.sub}" stroke-width="1.3"/>'
            f'<text x="{lang_x:.1f}" y="{hy + 19.5}" class="f hd" font-size="12">{esc(col_lang)}</text>'
            f'<text x="{bar_x:.1f}" y="{hy + 19.5}" class="f hd" font-size="12">{esc(col_stars)}</text>'
            f'<path d="M{stars_arrow:.1f},{hy + 16} l3.5,-4 l3.5,4" fill="none" stroke="{pal.brand}" stroke-width="1.3"/>'
            f'<text x="{forks_end:.1f}" y="{hy + 19.5}" text-anchor="end" class="f hd" font-size="12">{esc(col_forks)}</text>'
        )
        top = max(repo.stars for repo in repos) or 1
        for i, repo in enumerate(repos):
            ry = hy + 30 + i * 30
            mid = ry + 19.5
            lang = repo.primary_language
            lang_cell = (
                f'<circle cx="{lang_x + 4:.1f}" cy="{mid - 4}" r="4" fill="{esc(repo.language_color)}"/>'
                f'<text x="{lang_x + 14:.1f}" y="{mid}" class="f t" font-size="12">{esc(_fit(lang, bar_x - lang_x - 26, 12))}</text>'
                if lang else f'<text x="{lang_x:.1f}" y="{mid}" class="f sb" font-size="12">—</text>'
            )
            fill = max(2.0, bar_w * repo.stars / top) if repo.stars else 0
            selected = i == 0
            check = (
                f'<circle cx="{x + 24:.1f}" cy="{mid - 4.5}" r="6.5" fill="{pal.brand}"/>'
                f'<path d="M{x + 21:.1f},{mid - 4.5} l2,2 l4,-4" fill="none" stroke="{pal.card}" stroke-width="1.5" '
                'stroke-linecap="round" stroke-linejoin="round"/>'
                if selected else
                f'<circle cx="{x + 24:.1f}" cy="{mid - 4.5}" r="6.5" fill="none" stroke="{pal.sub}" stroke-opacity=".45"/>'
            )
            out.append(
                f'<g class="in" style="animation-delay:{0.3 + i * 0.05:.2f}s">'
                + (f'<rect x="{x + 1:.1f}" y="{ry + .5}" width="{w - 2:.1f}" height="29" fill="{pal.hover}"/>' if selected else "")
                + (f'<line x1="{x + 1:.1f}" y1="{ry + 30}" x2="{x + w - 1:.1f}" y2="{ry + 30}" stroke="{pal.stroke}" stroke-opacity=".7"/>'
                   if i < len(repos) - 1 else "")
                + check
                + f'<text x="{x + 50:.1f}" y="{mid}" text-anchor="end" class="f sb" font-size="12">{i + 1}</text>'
                f'<text x="{name_x:.1f}" y="{mid}" class="f a" font-size="13"{" font-weight=\"600\"" if selected else ""}>'
                f'{esc(_fit(repo.name, lang_x - 16 - name_x, 13, True))}</text>'
                f"{lang_cell}"
                f'<rect x="{bar_x:.1f}" y="{mid - 7}" width="{bar_w}" height="6" rx="3" fill="{pal.track}"/>'
                + (f'<rect class="grow" x="{bar_x:.1f}" y="{mid - 7}" width="{fill:.1f}" height="6" rx="3" fill="{pal.brand}"/>' if fill else "")
                + f'<text x="{stars_end:.1f}" y="{mid}" text-anchor="end" class="f t" font-size="12.5" font-weight="600">{esc(fmt_compact(repo.stars))}</text>'
                f'<text x="{forks_end:.1f}" y="{mid}" text-anchor="end" class="f sb" font-size="12.5">{esc(fmt_compact(repo.forks))}</text>'
                "</g>"
            )
        total = max(stats.public_repos, len(repos))
        fy = y + h - 15
        out.append(
            f'<line x1="{x + 1:.1f}" y1="{y + h - 36}" x2="{x + w - 1:.1f}" y2="{y + h - 36}" stroke="{pal.stroke}" stroke-opacity=".7"/>'
            f'<text x="{x + 18:.1f}" y="{fy}" class="f sb" font-size="11.5">'
            f'{esc(_fit(tx["showing"].format(n=len(repos), total=fmt_int(total)), w - 110, 11.5))}</text>'
            f'<path d="M{x + w - 66:.1f},{fy - 8} l-4,4 l4,4" fill="none" stroke="{pal.sub}" stroke-width="1.4" stroke-opacity=".6"/>'
            f'<rect x="{x + w - 56:.1f}" y="{fy - 15}" width="20" height="20" rx="4" fill="{pal.hover}"/>'
            f'<text x="{x + w - 46:.1f}" y="{fy - 0.5}" text-anchor="middle" class="f a" font-size="11.5" font-weight="600">1</text>'
            f'<path d="M{x + w - 26:.1f},{fy - 8} l4,4 l-4,4" fill="none" stroke="{pal.sub}" stroke-width="1.4"/>'
        )
        return "".join(out)

    def _languages_full(self, stats: UserStats, pal: Palette, tx: dict, x: float, y: int, w: float, h: int) -> str:
        out = [self._card(pal, x, y, w, h, 0.25), self._card_title(pal, x, y, w, tx["languages"], tx["by_bytes"])]
        langs = stats.languages[:5]
        if not langs:
            out.append(self._empty(pal, x + w / 2, y + h / 2 + 12, "code", tx["no_lang"], tx["no_lang_hint"], w))
            return "".join(out)
        bar_w = w - 36
        total = sum(lang.percentage for lang in langs) or 1
        out.append(f'<clipPath id="lbf"><rect x="{x + 18:.1f}" y="{y + 46}" width="{bar_w:.1f}" height="8" rx="4"/></clipPath>')
        out.append(f'<g clip-path="url(#lbf)"><rect x="{x + 18:.1f}" y="{y + 46}" width="{bar_w:.1f}" height="8" fill="{pal.track}"/>')
        cursor = x + 18
        for lang in langs:
            seg = bar_w * lang.percentage / total
            out.append(f'<rect class="grow" x="{cursor:.1f}" y="{y + 46}" width="{seg:.1f}" height="8" fill="{esc(lang.color)}"/>')
            cursor += seg
        out.append("</g>")
        for i, lang in enumerate(langs):
            ry = y + 82 + i * 24
            out.append(
                f'<circle cx="{x + 23:.1f}" cy="{ry - 4}" r="4.5" fill="{esc(lang.color)}"/>'
                f'<text x="{x + 36:.1f}" y="{ry}" class="f t" font-size="12.5">{esc(_fit(lang.name, w - 112, 12.5))}</text>'
                f'<text x="{x + w - 18:.1f}" y="{ry}" text-anchor="end" class="f sb" font-size="12">{lang.percentage:.1f}%</text>'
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
            ("repos", tx["k_repos"], fmt_int(stats.public_repos)),
            ("age", tx["account_age"], tx["n_year" if years == 1 else "n_years"].format(n=years)),
        ]
        return [(label, value) for key, label, value in rows if opts.show(key)]

    def _insights(self, rows: list[tuple[str, str]], pal: Palette, tx: dict,
                  x: float, y: int, w: float, h: int) -> str:
        out = [self._card(pal, x, y, w, h, 0.3), self._card_title(pal, x, y, w, tx["insights"])]
        for i, (label, value) in enumerate(rows):
            ry = y + 62 + i * 24
            if i:
                out.append(f'<line x1="{x + 18:.1f}" y1="{ry - 16}" x2="{x + w - 18:.1f}" y2="{ry - 16}" stroke="{pal.stroke}" stroke-opacity=".7"/>')
            label = _fit(label, w - 36 - _text_w(value, 12.5, True) - 10, 12)
            out.append(
                f'<text x="{x + 18:.1f}" y="{ry}" class="f sb" font-size="12">{esc(label)}</text>'
                f'<text x="{x + w - 18:.1f}" y="{ry}" text-anchor="end" class="f t" font-size="12.5" font-weight="600">{esc(value)}</text>'
            )
        return "".join(out)

    def _heat_fill(self, pal: Palette, level: int) -> str:
        return pal.track if level == 0 else pal.heat[level - 1]

    def _heatmap_card(self, stats: UserStats, pal: Palette, tx: dict, lang: str,
                      x: float, y: int, w: float, h: int) -> str:
        activity = stats.recent_activity
        active = sum(1 for d in activity if d > 0)
        has_data = bool(activity) and any(activity)
        # legend (Less ▢▢▢▢▢ More) sized from the translated words, title gets the rest
        less, more = tx["less"], tx["more"]
        more_w, less_w = _text_w(more, 10) + 5, _text_w(less, 10) + 5
        lx = x + w - 18 - more_w - 5 * 12 - less_w
        title_room = (lx - 12 if has_data else x + w - 18) - (x + 18)
        title = tx["activity"]
        sub = _fit(tx["last_12w"], max(0.0, title_room - _text_w(title, 14, True) - 4), 11)
        out = [
            self._card(pal, x, y, w, h, 0.35),
            f'<text x="{x + 18:.1f}" y="{y + 30}" class="f t" font-size="14" font-weight="600">{esc(title)} '
            f'<tspan class="sb" font-size="11" font-weight="400">{esc(sub)}</tspan></text>',
        ]
        if not has_data:
            out.append(self._empty(pal, x + w / 2, y + h / 2 + 12, "streak", tx["no_activity"], tx["no_activity_hint"], w))
            return "".join(out)
        cells, columns = _week_cells(stats)
        cell, gap = 13, 3
        gx, gy = x + 50, y + 50
        for row in (0, 2, 4):
            label = _fit(weekday_name(row, lang), 30, 10)
            out.append(f'<text x="{x + 18:.1f}" y="{gy + row * (cell + gap) + 10:.1f}" class="f sb" font-size="10">{esc(label)}</text>')
        peak = max(activity) or 1
        out.append('<g class="in" style="animation-delay:.4s">')
        for col, row, count in cells:
            level = 0 if count == 0 else min(4, 1 + int(3 * count / peak))
            out.append(
                f'<rect x="{gx + col * (cell + gap):.1f}" y="{gy + row * (cell + gap):.1f}" width="{cell}" height="{cell}" rx="2" '
                f'fill="{self._heat_fill(pal, level)}"/>'
            )
        out.append("</g>")
        sx = gx + columns * (cell + gap) + 14
        room = x + w - 12 - sx

        def cap(key: str) -> str:
            return esc(_fit(tx[key], room, 11))

        out.append(
            f'<line x1="{sx - 7:.1f}" y1="{gy - 2}" x2="{sx - 7:.1f}" y2="{gy + 116}" stroke="{pal.stroke}"/>'
            f'<text x="{sx:.1f}" y="{gy + 10}" class="f sb" font-size="11">{cap("total")}</text>'
            f'<text x="{sx:.1f}" y="{gy + 30}" class="f t" font-size="17" font-weight="600">{esc(fmt_int(sum(activity)))}</text>'
            f'<text x="{sx:.1f}" y="{gy + 52}" class="f sb" font-size="11">{cap("active_days")}</text>'
            f'<text x="{sx:.1f}" y="{gy + 72}" class="f t" font-size="17" font-weight="600">{active}<tspan class="sb" font-size="11" font-weight="400"> / {len(activity)}</tspan></text>'
            f'<text x="{sx:.1f}" y="{gy + 94}" class="f sb" font-size="11">{cap("busiest")}</text>'
            f'<text x="{sx:.1f}" y="{gy + 112}" class="f t" font-size="17" font-weight="600">{esc(fmt_int(peak))}</text>'
        )
        out.append(f'<text x="{lx:.1f}" y="{y + 30}" class="f sb" font-size="10">{esc(less)}</text>')
        for k in range(5):
            out.append(f'<rect x="{lx + less_w + k * 12:.1f}" y="{y + 21}" width="10" height="10" rx="2" fill="{self._heat_fill(pal, k)}"/>')
        out.append(f'<text x="{x + w - 18:.1f}" y="{y + 30}" text-anchor="end" class="f sb" font-size="10">{esc(more)}</text>')
        return "".join(out)

    def _weekday_card(self, stats: UserStats, pal: Palette, tx: dict, lang: str,
                      x: float, y: int, w: float, h: int) -> str:
        totals = (list(stats.weekday_totals) + [0] * 7)[:7]
        peak_i = max(range(7), key=lambda d: totals[d])
        peak = totals[peak_i]
        out = [self._card(pal, x, y, w, h, 0.4)]
        cap_w = 0.0
        if peak:
            day = weekday_name(peak_i, lang)
            cap_w = _text_w(f'{tx["peak"]} {day}', 11, True) + 12
            out.append(f'<text x="{x + w - 18:.1f}" y="{y + 30}" text-anchor="end" class="f sb" font-size="11">'
                       f'{esc(tx["peak"])} <tspan class="a" font-weight="600">{esc(day)}</tspan></text>')
        out.append(f'<text x="{x + 18:.1f}" y="{y + 30}" class="f t" font-size="14" font-weight="600">'
                   f'{esc(_fit(tx["by_weekday"], w - 36 - cap_w, 14, True))}</text>')
        base, top = y + h - 34, y + 62
        left, right = x + 18, x + w - 18
        for frac in (0.5, 1.0):
            gy = base - (base - top) * frac
            out.append(f'<line x1="{left:.1f}" y1="{gy:.1f}" x2="{right:.1f}" y2="{gy:.1f}" stroke="{pal.stroke}" stroke-dasharray="3 3"/>')
        out.append(f'<line x1="{left:.1f}" y1="{base}" x2="{right:.1f}" y2="{base}" stroke="{pal.stroke}"/>')
        slot = (right - left) / 7
        bw = min(28, slot * 0.56)
        for d, value in enumerate(totals):
            cx = left + slot * (d + 0.5)
            bh = (base - top) * value / peak if peak else 0
            is_peak = peak and d == peak_i
            if bh:
                out.append(
                    f'<rect class="up" style="animation-delay:{0.4 + d * 0.05:.2f}s" x="{cx - bw / 2:.1f}" y="{base - bh:.1f}" '
                    f'width="{bw:.1f}" height="{bh:.1f}" rx="2" fill="{pal.brand if is_peak else pal.bar_soft}"/>'
                    f'<text x="{cx:.1f}" y="{base - bh - 5:.1f}" text-anchor="middle" class="f {"t" if is_peak else "sb"}" font-size="10"'
                    f'{" font-weight=\"600\"" if is_peak else ""}>{esc(fmt_compact(value))}</text>'
                )
            out.append(f'<text x="{cx:.1f}" y="{base + 17}" text-anchor="middle" class="f {"a" if is_peak else "sb"}" font-size="11"'
                       f'{" font-weight=\"600\"" if is_peak else ""}>{esc(_fit(weekday_name(d, lang), slot - 4, 11))}</text>')
        if not peak:
            out.append(f'<text x="{x + w / 2:.1f}" y="{top + (base - top) * 0.75 + 4:.1f}" text-anchor="middle" class="f sb" font-size="12">{esc(_fit(tx["no_contrib"], w - 36, 12))}</text>')
        return "".join(out)

    def _render_full(self, stats: UserStats, opts: RenderOptions) -> str:
        pal = self._palette(opts)
        tx = pick(TEXT, opts.lang)
        w = self.width
        body = [self._defs(pal, stats, opts), "", self._suite_bar(stats, opts, pal), self._ribbon(opts, pal)]
        body.append(self._page_header(stats, opts, pal, 108, 48, 20))
        y = 172
        kpis = self._full_kpis(stats, opts, pal, y)
        if kpis:
            body.append(kpis)
            y += 96 + 16

        side = []
        if opts.show("languages"):
            side.append(("lang", 190))
        rows = self._insight_rows(stats, opts)
        if rows:
            side.append(("ins", 58 + 24 * len(rows)))
        if opts.show("top_repos"):
            side_h = sum(h for _, h in side) + 12 * (len(side) - 1)
            main_h = max(side_h, 74 + 30 * max(2, len(stats.top_repos[:10])) + 46, 240)
            if side:
                body.append(self._repo_grid(stats, pal, tx, 24, y, 492, main_h))
                sy, free = y, main_h - sum(h for _, h in side) - 12 * (len(side) - 1)
                for k, (kind, sh) in enumerate(side):
                    sh += free if k == len(side) - 1 else 0  # last card absorbs the slack
                    if kind == "lang":
                        body.append(self._languages_full(stats, pal, tx, 528, sy, 248, sh))
                    else:
                        body.append(self._insights(rows, pal, tx, 528, sy, 248, sh))
                    sy += sh + 12
            else:
                body.append(self._repo_grid(stats, pal, tx, 24, y, w - 48, main_h))
            y += main_h + 16
        elif side:
            sh = max(h for _, h in side)
            cw = (w - 48 - 12 * (len(side) - 1)) / len(side)
            for k, (kind, _) in enumerate(side):
                sx = 24 + k * (cw + 12)
                if kind == "lang":
                    body.append(self._languages_full(stats, pal, tx, sx, y, cw, sh))
                else:
                    body.append(self._insights(rows, pal, tx, sx, y, cw, sh))
            y += sh + 16

        if opts.show("activity"):
            cw = (w - 48 - 12) / 2
            body.append(self._heatmap_card(stats, pal, tx, opts.lang, 24, y, cw, 188))
            body.append(self._weekday_card(stats, pal, tx, opts.lang, 24 + cw + 12, y, cw, 188))
            y += 188 + 16
        h = max(y + 8, 180)
        body[1] = f'<rect width="{w}" height="{h}" fill="{pal.canvas}"/>'
        desc = (tx["desc"].format(name=stats.display_name, commits=stats.total_commits, stars=stats.total_stars)
                + tx["desc_top"].format(n=min(10, len(stats.top_repos))))
        return self._document(w, h, body, pal, stats, tx, desc)

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        if opts.layout == "full":
            return self._render_full(stats, opts)
        return self._render_compact(stats, opts)

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        pal = self._palette(opts)
        tx = pick(TEXT, opts.lang)
        w, h = self.width, 128
        dots = "".join(f'<circle cx="{18 + c * 6}" cy="{14 + r * 6}" r="1.5" fill="{pal.suite_fg}"/>'
                       for r in range(3) for c in range(3))
        body = (
            self._defs(pal)
            + f'<clipPath id="win"><rect width="{w}" height="{h}" rx="8"/></clipPath><g clip-path="url(#win)">'
            + f'<rect width="{w}" height="{h}" fill="{pal.canvas}"/>'
            + f'<rect width="{w}" height="40" fill="{pal.suite}"/>{dots}'
            + f'<text x="52" y="25" class="f w" font-size="14" font-weight="600">{esc(tx["title"])}</text>'
            + f'<rect x="24" y="56" width="{w - 48}" height="52" rx="4" fill="{pal.error_bg}" stroke="{pal.error_stroke}"/>'
            + f'<circle cx="46" cy="82" r="8" fill="{pal.error}"/>'
            + f'<path d="M43,79 L49,85 M49,79 L43,85" stroke="{pal.error_bg}" stroke-width="1.6" stroke-linecap="round"/>'
            + f'<text x="64" y="78" class="f t" font-size="13" font-weight="600">{esc(_fit(title, w - 130, 13, True))}</text>'
            + f'<text x="64" y="96" class="f sb" font-size="12">{esc(_fit(detail, w - 130, 12))}</text>'
            + "</g>"
            + f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="8" fill="none" stroke="{pal.stroke}"/>'
        )
        return svg_document(w, h, body, style=self._style(pal), title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        pal = self._palette(opts)
        tx = pick(TEXT, opts.lang)
        w, h = 520, 64
        live = _fit(tx["live"], 60, 11, True)
        pill_w = _text_w(live, 11, True) + 34
        pill_x = w - 24 - pill_w
        text = tx["visitor"].format(label=" ".join((label or "").split()))
        body = (
            self._defs(pal)
            + self._card(pal, 6, 6, w - 12, h - 14)
            + f'<rect x="18" y="16" width="30" height="30" rx="6" fill="{pal.suite}"/>'
            + _icon("pin", 33, 32, "#FFFFFF")
            + f'<text x="60" y="36" class="f t" font-size="14" font-weight="600">{esc(_fit(text, pill_x - 72, 14, True))}</text>'
            + f'<rect x="{pill_x:.1f}" y="20" width="{pill_w:.1f}" height="22" rx="11" fill="{pal.hover}"/>'
            + f'<circle cx="{pill_x + 14:.1f}" cy="31" r="4" fill="{pal.success}"/>'
            + f'<text x="{pill_x + 24:.1f}" y="35" class="f a" font-size="11" font-weight="600">{esc(live)}</text>'
        )
        return svg_document(w, h, body, style=self._style(pal), title=text)
