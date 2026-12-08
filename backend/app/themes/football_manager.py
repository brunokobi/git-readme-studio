"""Football player card: the GitHub profile as a collectible soccer card.

Card design follows the overall rating (black, blue or white, all framed in gold), the six classic football
attributes are mapped to developer metrics, and the right side shows the season stats, the
language "chemistry" and the top repositories as the squad.

Every text drawn here follows ``opts.lang`` (see ``TEXT``). The module-level helpers keep their
language-neutral return values (attribute codes, position codes, W/D/L, "€1.2M"); the translation
happens at draw time.
"""

import unicodedata
from datetime import date, datetime, timedelta, timezone

from ..i18n import fit, is_wide, pick, text_units, weekday_name
from ..models import UserStats
from .base import fit_name, name_of, name_width  # never cut the owner's name or login
from .base import (
    ARCHETYPES, SANS, RenderOptions, Theme, archetype, esc, fmt_compact, fmt_int, log_score, star_points, svg_document,
    truncate,
)

PITCH = "#0B1F14"
STRIPE = "#0E2619"
LINE = "rgba(255,255,255,.15)"
GREEN = "#22C55E"
GOLD = "#EAB308"
INK = "#F8FAFC"
DIM = "#9FB7A8"

POSITIONS = {
    "data": "CAM", "frontend": "LW", "backend": "CB", "systems": "CDM",
    "enterprise": "CM", "devops": "GK", "mobile": "RW", "general": "ST",
}

# (name, gradient stops top->bottom, text, accent, shine opacity)
# three card designs, all with a gold frame: black (standout), deep blue (team of the year), white (legend)
# (label, (gradient top, middle, bottom), ink, frame accent, sheen strength, shard colour)
TIERS = {
    "standout": ("STANDOUT", ("#2E2616", "#100D07", "#000000"), "#EBC66A", "#D4A73A", 0.30, "#E2B84A"),
    "year": ("TEAM OF THE YEAR", ("#2B4FD8", "#14247A", "#070D33"), "#F8E7A6", "#E8C25A", 0.45, "#F2D27A"),
    "legend": ("LEGEND", ("#FFFFFF", "#F1EFEA", "#CFCBC2"), "#3B2C0A", "#C9A227", 0.55, "#D9AE3C"),
}

# --------------------------------------------------------------------------- texts

TEXT = {
    "en": {
        "player_card": "PLAYER CARD",
        "svg_title": "GitHub stats of @{user}",
        "desc": "{ovr_label} {ovr} {pos}: {commits} commits, {stars} stars",
        "desc_squad": ", squad of {n} repositories",
        "season_year": "SEASON {year}",
        "season_stats": "SEASON STATS",
        "chemistry": "CHEMISTRY STYLES",
        "xi_top": "STARTING XI · TOP REPOS",
        "no_squad_compact": "No squad selected yet",
        "embargo": "Season stats are under embargo",
        "tactics_secret": "Tactics kept secret",
        "no_chemistry": "No chemistry yet: the squad has not trained together",
        "calendar": "SEASON CALENDAR", "weeks12": "12 weeks",
        "no_fixtures": "Fixture list not published",
        "off_season": "Off-season: no matches",
        "form": "FORM",
        "matchdays": "MATCHDAYS",
        "peak": "PEAK {day}",
        "matches_year": "{n} matches this year",
        "squad_list": "SQUAD LIST",
        "top10": "TOP 10 REPOSITORIES",
        "xi": "STARTING XI",
        "bench": "BENCH",
        "confidential": "The squad list is confidential",
        "no_squad": "No squad registered yet",
        "sign_first": "Publish a repository to sign your first player.",
        "vacant": "VACANT",
        "col_pos": "POS", "col_player": "PLAYER", "col_style": "STYLE", "col_rtg": "RTG",
        "code_fallback": "CODE",
        "utility": "Utility",
        "market": "MARKET VALUE {v}",
        "supporters": "{n} SUPPORTERS",
        "season_one": "{n} SEASON", "season_many": "{n} SEASONS",
        "club_one": "{n} SEASON AT THE CLUB", "club_many": "{n} SEASONS AT THE CLUB",
        "ovr": "OVR",
        "live": "LIVE",
        "visitor": "Supporter from {label}",
        "money_m": "€{v}M", "money_b": "€{v}B",
        "attrs": {"PAC": "PAC", "SHO": "SHO", "PAS": "PAS", "DRI": "DRI", "DEF": "DEF", "PHY": "PHY"},
        "pos": {"CAM": "CAM", "LW": "LW", "CB": "CB", "CDM": "CDM", "CM": "CM", "GK": "GK", "RW": "RW", "ST": "ST"},
        "tiers": {"standout": "STANDOUT", "year": "TEAM OF THE YEAR", "legend": "LEGEND"},
        "results": {"W": "W", "D": "D", "L": "L"},
        "stats": {"goals": "GOALS", "assists": "ASSISTS", "fans": "FANS", "caps": "CAPS", "win_streak": "WIN STREAK",
                  "tackles": "TACKLES", "transfers": "TRANSFERS", "supporters": "SUPPORTERS", "matches": "MATCHES",
                  "best_run": "BEST RUN"},
    },
    "pt": {
        "player_card": "CARTA DO JOGADOR",
        "svg_title": "Estatísticas do GitHub de @{user}",
        "desc": "{ovr_label} {ovr} {pos}: {commits} commits, {stars} estrelas",
        "desc_squad": ", elenco de {n} repositórios",
        "season_year": "TEMPORADA {year}",
        "season_stats": "ESTATÍSTICAS DA TEMPORADA",
        "chemistry": "ESTILOS DE ENTROSAMENTO",
        "xi_top": "TITULARES · TOP REPOS",
        "no_squad_compact": "Nenhum elenco escalado ainda",
        "embargo": "Estatísticas da temporada sob sigilo",
        "tactics_secret": "Tática mantida em segredo",
        "no_chemistry": "Sem entrosamento ainda: o elenco nunca treinou junto",
        "calendar": "CALENDÁRIO", "weeks12": "12 semanas",
        "no_fixtures": "Tabela de jogos não divulgada",
        "off_season": "Férias: sem jogos",
        "form": "FASE",
        "matchdays": "RODADAS",
        "peak": "PICO {day}",
        "matches_year": "{n} jogos este ano",
        "squad_list": "ELENCO",
        "top10": "TOP 10 REPOSITÓRIOS",
        "xi": "TITULARES",
        "bench": "RESERVAS",
        "confidential": "A lista do elenco é confidencial",
        "no_squad": "Nenhum elenco inscrito ainda",
        "sign_first": "Publique um repositório para contratar seu primeiro jogador.",
        "vacant": "VAGO",
        "col_pos": "POS", "col_player": "JOGADOR", "col_style": "ESTILO", "col_rtg": "NOTA",
        "code_fallback": "CÓDIGO",
        "utility": "Coringa",
        "market": "VALOR DE MERCADO {v}",
        "supporters": "{n} TORCEDORES",
        "season_one": "{n} TEMPORADA", "season_many": "{n} TEMPORADAS",
        "club_one": "{n} TEMPORADA NO CLUBE", "club_many": "{n} TEMPORADAS NO CLUBE",
        "ovr": "GER",
        "live": "AO VIVO",
        "visitor": "Torcedor de {label}",
        "money_m": "€ {v} mi", "money_b": "€ {v} bi",
        "attrs": {"PAC": "RIT", "SHO": "FIN", "PAS": "PAS", "DRI": "DRI", "DEF": "DEF", "PHY": "FÍS"},
        "pos": {"CAM": "MEI", "LW": "PE", "CB": "ZAG", "CDM": "VOL", "CM": "MC", "GK": "GOL", "RW": "PD", "ST": "ATA"},
        "tiers": {"standout": "DESTAQUE", "year": "SELEÇÃO DO ANO", "legend": "LENDA"},
        "results": {"W": "V", "D": "E", "L": "D"},
        "stats": {"goals": "GOLS", "assists": "ASSIST.", "fans": "FÃS", "caps": "JOGOS", "win_streak": "SEQUÊNCIA",
                  "tackles": "DESARMES", "transfers": "EMPRÉSTIMOS", "supporters": "TORCEDORES", "matches": "PARTIDAS",
                  "best_run": "MELHOR SÉRIE"},
    },
    "de": {
        "player_card": "SPIELERKARTE",
        "svg_title": "GitHub-Statistiken von @{user}",
        "desc": "{ovr_label} {ovr} {pos}: {commits} Commits, {stars} Sterne",
        "desc_squad": ", Kader aus {n} Repositories",
        "season_year": "SAISON {year}",
        "season_stats": "SAISONSTATISTIK",
        "chemistry": "CHEMIE-STILE",
        "xi_top": "STARTELF · TOP-REPOS",
        "no_squad_compact": "Noch kein Kader nominiert",
        "embargo": "Saisonstatistik unter Verschluss",
        "tactics_secret": "Taktik bleibt geheim",
        "no_chemistry": "Noch keine Chemie: der Kader hat nie zusammen trainiert",
        "calendar": "SPIELPLAN", "weeks12": "12 Wochen",
        "no_fixtures": "Spielplan nicht veröffentlicht",
        "off_season": "Sommerpause: keine Spiele",
        "form": "FORM",
        "matchdays": "SPIELTAGE",
        "peak": "SPITZE {day}",
        "matches_year": "{n} Spiele dieses Jahr",
        "squad_list": "KADER",
        "top10": "TOP-10-REPOSITORIES",
        "xi": "STARTELF",
        "bench": "BANK",
        "confidential": "Die Kaderliste ist vertraulich",
        "no_squad": "Noch kein Kader gemeldet",
        "sign_first": "Veröffentliche ein Repository, um deinen ersten Spieler zu verpflichten.",
        "vacant": "UNBESETZT",
        "col_pos": "POS", "col_player": "SPIELER", "col_style": "STIL", "col_rtg": "WERT",
        "code_fallback": "CODE",
        "utility": "Allrounder",
        "market": "MARKTWERT {v}",
        "supporters": "{n} ANHÄNGER",
        "season_one": "{n} SAISON", "season_many": "{n} SAISONS",
        "club_one": "{n} SAISON IM VEREIN", "club_many": "{n} SAISONS IM VEREIN",
        "ovr": "GES",
        "live": "LIVE",
        "visitor": "Fan aus {label}",
        "money_m": "{v} Mio. €", "money_b": "{v} Mrd. €",
        "attrs": {"PAC": "TEM", "SHO": "SCH", "PAS": "PAS", "DRI": "DRI", "DEF": "DEF", "PHY": "PHY"},
        "pos": {"CAM": "ZOM", "LW": "LF", "CB": "IV", "CDM": "ZDM", "CM": "ZM", "GK": "TW", "RW": "RF", "ST": "ST"},
        "tiers": {"standout": "SPITZENFORM", "year": "MANNSCHAFT DES JAHRES", "legend": "LEGENDE"},
        "results": {"W": "S", "D": "U", "L": "N"},
        "stats": {"goals": "TORE", "assists": "VORLAGEN", "fans": "FANS", "caps": "EINSÄTZE", "win_streak": "SIEGESSERIE",
                  "tackles": "ZWEIKÄMPFE", "transfers": "TRANSFERS", "supporters": "ANHÄNGER", "matches": "SPIELE",
                  "best_run": "BESTE SERIE"},
    },
    "hi": {
        "player_card": "खिलाड़ी कार्ड",
        "svg_title": "@{user} के GitHub आँकड़े",
        "desc": "{ovr_label} {ovr} {pos}: {commits} कमिट, {stars} स्टार",
        "desc_squad": ", {n} रिपॉज़िटरी की टीम",
        "season_year": "सीज़न {year}",
        "season_stats": "सीज़न के आँकड़े",
        "chemistry": "तालमेल शैलियाँ",
        "xi_top": "प्लेइंग XI · टॉप रिपो",
        "no_squad_compact": "अभी तक कोई टीम नहीं चुनी गई",
        "embargo": "सीज़न के आँकड़े अभी गोपनीय हैं",
        "tactics_secret": "रणनीति गुप्त रखी गई है",
        "no_chemistry": "अभी तालमेल नहीं: टीम ने साथ अभ्यास नहीं किया",
        "calendar": "सीज़न कैलेंडर", "weeks12": "12 हफ़्ते",
        "no_fixtures": "मैच कार्यक्रम जारी नहीं हुआ",
        "off_season": "ऑफ़-सीज़न: कोई मैच नहीं",
        "form": "फ़ॉर्म",
        "matchdays": "मैच के दिन",
        "peak": "शिखर {day}",
        "matches_year": "इस साल {n} मैच",
        "squad_list": "टीम सूची",
        "top10": "टॉप 10 रिपॉज़िटरी",
        "xi": "प्लेइंग XI",
        "bench": "बेंच",
        "confidential": "टीम सूची गोपनीय है",
        "no_squad": "अभी तक कोई टीम पंजीकृत नहीं",
        "sign_first": "पहला खिलाड़ी साइन करने के लिए एक रिपॉज़िटरी प्रकाशित करें।",
        "vacant": "खाली",
        "col_pos": "पोज़ीशन", "col_player": "खिलाड़ी", "col_style": "शैली", "col_rtg": "रेटिंग",
        "code_fallback": "कोड",
        "utility": "ऑलराउंडर",
        "market": "बाज़ार मूल्य {v}",
        "supporters": "{n} समर्थक",
        "season_one": "{n} सीज़न", "season_many": "{n} सीज़न",
        "club_one": "क्लब में {n} सीज़न", "club_many": "क्लब में {n} सीज़न",
        "ovr": "कुल",
        "live": "लाइव",
        "visitor": "{label} से समर्थक",
        "money_m": "€{v} मिलियन", "money_b": "€{v} अरब",
        "attrs": {"PAC": "गति", "SHO": "शॉट", "PAS": "पास", "DRI": "ड्रिबल", "DEF": "रक्षा", "PHY": "ताक़त"},
        # Indian football broadcasts and games keep the English position codes.
        "pos": {"CAM": "CAM", "LW": "LW", "CB": "CB", "CDM": "CDM", "CM": "CM", "GK": "GK", "RW": "RW", "ST": "ST"},
        "tiers": {"standout": "सितारा", "year": "साल की टीम", "legend": "दिग्गज"},
        "results": {"W": "ज", "D": "ड्र", "L": "हा"},
        "stats": {"goals": "गोल", "assists": "असिस्ट", "fans": "फ़ैन", "caps": "कैप्स", "win_streak": "लगातार जीत",
                  "tackles": "टैकल", "transfers": "ट्रांसफ़र", "supporters": "समर्थक", "matches": "मैच",
                  "best_run": "सबसे लंबी लय"},
    },
    "zh": {
        "player_card": "球员卡",
        "svg_title": "@{user} 的 GitHub 数据",
        "desc": "{ovr_label} {ovr} {pos}：{commits} 次提交，{stars} 个星标",
        "desc_squad": "，{n} 个仓库组成的阵容",
        "season_year": "{year} 赛季",
        "season_stats": "赛季数据",
        "chemistry": "默契风格",
        "xi_top": "首发阵容 · 热门仓库",
        "no_squad_compact": "尚未选定阵容",
        "embargo": "赛季数据暂不公开",
        "tactics_secret": "战术保密",
        "no_chemistry": "还没有默契：球队尚未一起训练",
        "calendar": "赛程", "weeks12": "12 周",
        "no_fixtures": "赛程尚未公布",
        "off_season": "休赛期：没有比赛",
        "form": "近况",
        "matchdays": "比赛日",
        "peak": "高峰 {day}",
        "matches_year": "今年 {n} 场比赛",
        "squad_list": "球队名单",
        "top10": "前 10 个仓库",
        "xi": "首发",
        "bench": "替补",
        "confidential": "球队名单保密",
        "no_squad": "尚未注册球队",
        "sign_first": "发布一个仓库，签下你的第一位球员。",
        "vacant": "空缺",
        "col_pos": "位置", "col_player": "球员", "col_style": "风格", "col_rtg": "评分",
        "code_fallback": "代码",
        "utility": "多面手",
        "market": "身价 {v}",
        "supporters": "{n} 名球迷",
        "season_one": "{n} 个赛季", "season_many": "{n} 个赛季",
        "club_one": "效力 {n} 个赛季", "club_many": "效力 {n} 个赛季",
        "ovr": "总评",
        "live": "直播",
        "visitor": "来自 {label} 的球迷",
        "money_m": "{v}万欧元", "money_b": "{v}亿欧元",
        "attrs": {"PAC": "速度", "SHO": "射门", "PAS": "传球", "DRI": "盘带", "DEF": "防守", "PHY": "身体"},
        "pos": {"CAM": "前腰", "LW": "左锋", "CB": "中卫", "CDM": "后腰", "CM": "中场", "GK": "门将", "RW": "右锋", "ST": "中锋"},
        "tiers": {"standout": "高光球星", "year": "年度最佳阵容", "legend": "传奇"},
        "results": {"W": "胜", "D": "平", "L": "负"},
        "stats": {"goals": "进球", "assists": "助攻", "fans": "粉丝", "caps": "出场", "win_streak": "连胜",
                  "tackles": "抢断", "transfers": "转会", "supporters": "球迷", "matches": "比赛",
                  "best_run": "最长连胜"},
    },
    "ja": {
        "player_card": "選手カード",
        "svg_title": "@{user} の GitHub 統計",
        "desc": "{ovr_label} {ovr} {pos}：コミット {commits}、スター {stars}",
        "desc_squad": "、リポジトリ {n} 件のメンバー",
        "season_year": "{year} シーズン",
        "season_stats": "シーズン成績",
        "chemistry": "連携スタイル",
        "xi_top": "スタメン · 人気リポジトリ",
        "no_squad_compact": "まだメンバーが決まっていません",
        "embargo": "シーズン成績は非公開です",
        "tactics_secret": "戦術は秘密です",
        "no_chemistry": "まだ連携なし：チームは一緒に練習していません",
        "calendar": "日程", "weeks12": "12 週間",
        "no_fixtures": "日程は未発表です",
        "off_season": "オフシーズン：試合なし",
        "form": "調子",
        "matchdays": "試合日",
        "peak": "ピーク {day}",
        "matches_year": "今年 {n} 試合",
        "squad_list": "選手名鑑",
        "top10": "トップ 10 リポジトリ",
        "xi": "スタメン",
        "bench": "ベンチ",
        "confidential": "メンバーリストは非公開です",
        "no_squad": "まだ選手登録がありません",
        "sign_first": "リポジトリを公開して最初の選手と契約しよう。",
        "vacant": "空き",
        "col_pos": "位置", "col_player": "選手", "col_style": "スタイル", "col_rtg": "評価",
        "code_fallback": "コード",
        "utility": "万能型",
        "market": "市場価値 {v}",
        "supporters": "サポーター {n} 人",
        "season_one": "{n} シーズン", "season_many": "{n} シーズン",
        "club_one": "在籍 {n} シーズン", "club_many": "在籍 {n} シーズン",
        "ovr": "総合",
        "live": "ライブ",
        "visitor": "{label} のサポーター",
        "money_m": "{v}万ユーロ", "money_b": "{v}億ユーロ",
        "attrs": {"PAC": "速度", "SHO": "決定力", "PAS": "パス", "DRI": "ドリブル", "DEF": "守備", "PHY": "体力"},
        # The usual Japanese football-game abbreviations (OMF, DMF, CF...).
        "pos": {"CAM": "OMF", "LW": "LWG", "CB": "CB", "CDM": "DMF", "CM": "CMF", "GK": "GK", "RW": "RWG", "ST": "CF"},
        "tiers": {"standout": "ハイライト", "year": "年間ベストイレブン", "legend": "レジェンド"},
        "results": {"W": "勝", "D": "分", "L": "敗"},
        "stats": {"goals": "ゴール", "assists": "アシスト", "fans": "ファン", "caps": "出場", "win_streak": "連勝",
                  "tackles": "タックル", "transfers": "移籍", "supporters": "サポーター", "matches": "試合",
                  "best_run": "最長連勝"},
    },
}

NO_SPACING = {"hi", "zh", "ja"}  # letter-spacing breaks Devanagari conjuncts and looks wrong in CJK


def _ls(value: float, lang: str) -> str:
    """letter-spacing attribute, dropped for scripts where tracking hurts."""
    return "" if lang in NO_SPACING else f' letter-spacing="{value}"'


STYLE = (
    f".s{{font-family:{SANS}}}.ink{{fill:{INK}}}.dim{{fill:{DIM}}}.gr{{fill:{GREEN}}}.gd{{fill:{GOLD}}}"
    ".shine{animation:shine 4.5s ease-in-out infinite}"
    "@keyframes shine{0%,55%{transform:translateX(-320px)}100%{transform:translateX(320px)}}"
    ".pop{transform-box:fill-box;transform-origin:center;animation:pop .7s cubic-bezier(.2,1.6,.4,1) both}"
    "@keyframes pop{from{transform:scale(.6);opacity:0}to{transform:scale(1);opacity:1}}"
    ".grow{transform-box:fill-box;transform-origin:left;animation:grow 1s ease-out both}"
    "@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
    ".live{animation:live 1.4s ease-in-out infinite}@keyframes live{50%{opacity:.25}}"
    ".beam{animation:beam 6s ease-in-out infinite alternate}@keyframes beam{from{opacity:.05}to{opacity:.16}}"
    # the player card turns over once as the image loads: back narrows away, then the face opens out
    # turning in place round its centre, the near edge growing and the far edge shrinking like a card in 3D
    ".flipb,.flipf{transform-box:view-box}"
    ".flipb{animation:flipb 1.6s ease-in both}"
    "@keyframes flipb{0%,30%{transform:scale(1) skewY(0);opacity:1;filter:brightness(1)}"
    "62%{transform:scale(0,1.04) skewY(10deg);opacity:1;filter:brightness(.55)}62.1%,100%{transform:scale(0,1.04);opacity:0}}"
    ".flipf{animation:flipf 1.6s ease-out both}"
    "@keyframes flipf{0%,62%{transform:scale(0,1.04) skewY(-10deg);filter:brightness(.55)}"
    "86%{transform:scale(1.04,1.01) skewY(0);filter:brightness(1.12)}100%{transform:scale(1) skewY(0);filter:brightness(1)}}"
)


def _curve(norm: float) -> float:
    """log_score is generous in the middle; this keeps 90+ for the truly exceptional."""
    return max(0.0, min(1.0, norm)) ** 1.8


def attributes(stats: UserStats) -> list[tuple[str, float]]:
    """The six card attributes, 0..1, in card order (left column then right column)."""
    return [(code, _curve(v)) for code, v in _raw_attributes(stats)]


def _raw_attributes(stats: UserStats) -> list[tuple[str, float]]:
    dri = min(1.0, len(stats.languages) / 5) * 0.6 + log_score(stats.total_code_bytes, 5_000_000) * 0.4
    phy = min(1.0, stats.account_age_years / 12) * 0.5 + log_score(stats.longest_streak_days, 120) * 0.5
    return [
        ("PAC", log_score(stats.contributions_last_year, 1500)),  # pace: how active this year
        ("SHO", log_score(stats.total_commits, 5000)),  # shooting: commits are goals
        ("PAS", log_score(stats.total_prs, 500)),  # passing: pull requests
        ("DRI", dri),  # dribbling: languages and code volume
        ("DEF", log_score(stats.total_issues, 300)),  # defending: issues opened
        ("PHY", phy),  # physical: account age and longest streak
    ]


def rating(norm: float) -> int:
    return max(30, min(99, round(32 + 67 * norm)))


def overall(attrs: list[tuple[str, float]]) -> int:
    weights = (1.2, 1.4, 1.1, 1.0, 0.7, 0.9)
    avg = sum(v * w for (_, v), w in zip(attrs, weights)) / sum(weights)
    return max(40, min(99, round(42 + 57 * avg)))


def tier_of(ovr: int) -> str:
    if ovr >= 85:
        return "legend"
    if ovr >= 75:
        return "year"
    return "standout"


def _millions(stats: UserStats) -> float:
    return 0.4 + stats.total_stars * 0.03 + stats.followers * 0.06 + stats.total_commits * 0.002


def market_value(stats: UserStats) -> str:
    millions = _millions(stats)
    if millions >= 1000:
        return f"€{millions / 1000:.1f}B"
    return f"€{millions:.1f}M"


def market_value_text(stats: UserStats, lang: str) -> str:
    """market_value written the way each language writes money (decimal comma, 万/亿 in CJK)."""
    tx = pick(TEXT, lang)
    millions = _millions(stats)
    if lang in ("zh", "ja"):  # counted in 万 (10k) and 亿/億 (100M)
        if millions >= 100:
            return tx["money_b"].format(v=f"{millions / 100:.1f}")
        return tx["money_m"].format(v=f"{millions * 100:.0f}")
    big = millions >= 1000
    number = f"{millions / 1000 if big else millions:.1f}"
    if lang in ("pt", "de"):
        number = number.replace(".", ",")
    return tx["money_b" if big else "money_m"].format(v=number)


def _card_path(x: float, y: float, w: float, h: float) -> str:
    """Shield-like collectible card silhouette."""
    m = w / 2
    return (
        f"M{x + 26},{y + 14} Q{x + m},{y - 8} {x + w - 26},{y + 14} "
        f"L{x + w - 4},{y + 30} Q{x + w},{y + 34} {x + w},{y + 42} "
        f"L{x + w},{y + h - 70} Q{x + w},{y + h - 50} {x + w - 22},{y + h - 38} "
        f"L{x + m + 18},{y + h - 6} Q{x + m},{y + h + 4} {x + m - 18},{y + h - 6} "
        f"L{x + 22},{y + h - 38} Q{x},{y + h - 50} {x},{y + h - 70} "
        f"L{x},{y + 42} Q{x},{y + 34} {x + 4},{y + 30} Z"
    )


def _stadium(width: int, height: int, pitch: int = 120) -> str:
    """Checkered dark frame with a green outline around a dark panel lit by two stadium beams."""
    inner_w, inner_h = width - 28, height - 28
    return (
        '<defs><pattern id="chk" width="16" height="16" patternUnits="userSpaceOnUse">'
        '<rect width="16" height="16" fill="#0A0F0C"/><rect width="8" height="8" fill="#121A15"/>'
        '<rect x="8" y="8" width="8" height="8" fill="#121A15"/></pattern>'
        '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#0B1410"/><stop offset=".6" stop-color="#08110C"/>'
        f'<stop offset="1" stop-color="{PITCH}"/></linearGradient>'
        '<radialGradient id="flood" cx=".5" cy="0" r=".9"><stop offset="0" stop-color="#fff" stop-opacity=".9"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>'
        f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="16" fill="url(#chk)" stroke="{GREEN}" '
        'stroke-opacity=".55" stroke-width="2"/>'
        f'<rect x="14" y="14" width="{inner_w}" height="{inner_h}" rx="12" fill="url(#sky)" stroke="#000" stroke-opacity=".6"/>'
        f'<clipPath id="frame"><rect x="14" y="14" width="{inner_w}" height="{inner_h}" rx="12"/></clipPath>'
        f'<g clip-path="url(#frame)">'
        f'<polygon class="beam" opacity=".1" points="120,0 200,0 420,{height} 60,{height}" fill="url(#flood)"/>'
        f'<polygon class="beam" opacity=".1" style="animation-delay:-3s" points="600,0 680,0 760,{height} 380,{height}" fill="url(#flood)"/>'
        f'<line x1="14" y1="{height - pitch}" x2="{width - 14}" y2="{height - pitch}" stroke="{LINE}"/></g>'
    )


def _pitch(width: int, height: int) -> str:
    stripes = "".join(f'<rect x="{x}" y="0" width="50" height="{height}" fill="{STRIPE}"/>' for x in range(0, width, 100))
    return (
        f'<rect width="{width}" height="{height}" rx="14" fill="{PITCH}"/>{stripes}'
        f'<g fill="none" stroke="{LINE}" stroke-width="1.5"><rect x="14" y="14" width="{width - 28}" height="{height - 28}"/>'
        f'<line x1="{width / 2}" y1="14" x2="{width / 2}" y2="{height - 14}"/>'
        f'<circle cx="{width / 2}" cy="{height / 2}" r="40"/></g>'
    )


FULL_STYLE = STYLE + (
    ".rise{transform-box:fill-box;transform-origin:bottom;animation:rise .9s ease-out both}"
    "@keyframes rise{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
)
# Crystal facets of the card: (ax, ay, bx, by, cx, cy, opacity); negative opacity = darker shard.
SHARDS = (
    (0.0, 0.10, 0.34, 0.0, 0.16, 0.42, 0.10), (0.30, 0.0, 0.62, 0.0, 0.42, 0.30, -0.12),
    (0.62, 0.0, 1.0, 0.18, 0.78, 0.40, 0.08), (0.0, 0.42, 0.22, 0.30, 0.10, 0.72, -0.14),
    (1.0, 0.30, 1.0, 0.70, 0.80, 0.52, 0.12), (0.18, 0.62, 0.44, 0.88, 0.0, 0.92, 0.07),
    (0.56, 0.80, 1.0, 0.66, 0.84, 1.0, -0.12), (0.40, 0.42, 0.66, 0.50, 0.50, 0.66, 0.05),
    (0.70, 0.20, 0.92, 0.04, 0.88, 0.30, 0.14),
)
# Gold streaks: quads in card units, from the top-right corner towards the middle-left.
BEAMS = (
    (0.86, 0.0, 0.96, 0.0, 0.40, 0.50, 0.33, 0.50),
    (1.0, 0.10, 1.0, 0.16, 0.52, 0.56, 0.47, 0.55),
    (1.0, 0.34, 1.0, 0.38, 0.70, 0.60, 0.66, 0.60),
)
# Shirt numbers handed out to the squad list, in rank order.
SHIRTS = (10, 9, 7, 11, 8, 4, 6, 5, 3, 1)
HEAT = ("#13241A", "#14532D", "#15803D", "#22C55E", "#86EFAC")
WEEKDAYS = ("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN")
POS_GROUP = {  # position -> badge colour (goalkeeper / defence / midfield / attack)
    "GK": "#CA8A04", "CB": "#2563EB", "CDM": "#16A34A", "CM": "#16A34A", "CAM": "#16A34A",
    "LW": "#DC2626", "RW": "#DC2626", "ST": "#DC2626",
}
TIER_BADGE = {"standout": ("#14110A", "#EBC66A"), "year": ("#2B4FD8", "#F8E7A6"), "legend": ("#F4F1EA", "#3B2C0A")}

# Chemistry style glyphs (24x24 box), handed to the languages in order.
CHEM_ICONS = (
    "M3,15 L12,6 L21,15 L17,15 L12,10 L7,15 Z M3,20 L12,11 L21,20 L17,20 L12,15 L7,20 Z",  # chevrons
    "M13,2 L5,13 L11,13 L9,22 L19,9 L13,9 Z",  # bolt
    "M12,2 L14.6,9 L22,9 L16,13.6 L18.3,21 L12,16.5 L5.7,21 L8,13.6 L2,9 L9.4,9 Z",  # star
    "M12,2 L20,5 V11 C20,16 16.5,20 12,22 C7.5,20 4,16 4,11 V5 Z",  # shield
    "M12,2 L21,12 L12,22 L3,12 Z M12,7 L16.5,12 L12,17 L7.5,12 Z",  # diamond
    "M7,3 H17 L22,12 L17,21 H7 L2,12 Z",  # hexagon
)


def repo_rating(stars: int, forks: int) -> int:
    return max(40, min(99, round(40 + 59 * log_score(stars + forks * 2, 5000))))


def repo_position(language: str) -> str:
    group = next((key for key, langs in ARCHETYPES.items() if language in langs), "general")
    return POSITIONS[group]


def form_guide(activity: list[int]) -> list[str]:
    """W/D/L for the last five full weeks, compared with the 12-week weekly average."""
    weeks = [sum(activity[max(0, i - 7):i]) for i in range(len(activity), 0, -7)][:12]
    if not weeks:
        return []
    avg = sum(weeks) / len(weeks)
    result = []
    for total in reversed(weeks[:5]):
        if total == 0 or total < avg * 0.6:
            result.append("L")
        elif total >= avg * 1.1:
            result.append("W")
        else:
            result.append("D")
    return result


def _text_px(text: str, size: float, spacing: float = 0.0) -> float:
    """Rough rendered width of `text` at `size` px (bold UI font); errs on the wide side.

    CJK glyphs are a full em, Devanagari letters a bit wider than Latin, combining marks take no room.
    """
    wide, narrow = "MWmw@%#&", "iljI.,:;'|!() "
    em, count = 0.0, 0
    for ch in text:
        if unicodedata.combining(ch) or unicodedata.category(ch) == "Mn":
            continue
        count += 1
        if is_wide(ch):
            em += 1.0
        elif "ऀ" <= ch <= "ॿ":
            em += 0.66
        elif ch in wide:
            em += 0.95
        elif ch in narrow:
            em += 0.32
        elif ch.isupper() or ch.isdigit():
            em += 0.67
        else:
            em += 0.6
    return em * size + spacing * count


def _fit(text: str | None, max_px: float, size: float, spacing: float = 0.0) -> str:
    """Truncate so the text stays within `max_px` at font size `size`."""
    text = truncate(text, 200)
    if _text_px(text, size, spacing) <= max_px:
        return text
    while len(text) > 1 and _text_px(text + "…", size, spacing) > max_px:
        text = text[:-1]
    return text.rstrip() + "…"


def _sized(text: str, size: float, max_px: float, spacing: float = 0.0, floor: float = 0.72) -> tuple[str, float]:
    """Shrink the font (down to `floor` of it) so a label fits, then truncate as a last resort."""
    current = size
    while current > size * floor and _text_px(text, current, spacing) > max_px:
        current = round(current - 0.25, 2)
    return _fit(text, max_px, current, spacing), current


def _shirt(cx: float, cy: float, color: str, number: str, vacant: bool = False) -> str:
    path = (f"M{cx - 6},{cy - 10} L{cx - 13},{cy - 6} L{cx - 15},{cy - 1} L{cx - 10},{cy + 1} L{cx - 10},{cy + 10} "
            f"L{cx + 10},{cy + 10} L{cx + 10},{cy + 1} L{cx + 15},{cy - 1} L{cx + 13},{cy - 6} L{cx + 6},{cy - 10} "
            f"Q{cx},{cy - 6} {cx - 6},{cy - 10} Z")
    if vacant:
        return f'<path d="{path}" fill="none" stroke="{DIM}" stroke-opacity=".4" stroke-dasharray="2 2"/>'
    return (f'<path d="{path}" fill="{esc(color)}" stroke="#000" stroke-opacity=".35"/>'
            f'<text x="{cx}" y="{cy + 6}" text-anchor="middle" class="s" font-size="10" font-weight="800" fill="#fff" '
            f'stroke="#000" stroke-opacity=".45" stroke-width="2" paint-order="stroke">{number}</text>')


class FootballManagerTheme(Theme):
    id = "football_manager"
    name = "Football Card"
    group = "games"
    description = "Carta de jogador colecionável: nota geral, posição, 6 atributos e carta preta, azul ou branca, todas com moldura dourada."

    width = 800
    height = 440
    layouts = ("compact", "full")
    full_height = 820

    def _heading(self, x: float, y: float, text: str, lang: str, anchor: str = "start", cls: str = "dim",
                 size: float = 10, max_px: float = 432) -> str:
        spacing = 0 if lang in NO_SPACING else 2
        if lang in NO_SPACING:  # no tracking: one size up keeps the headings as visible as the Latin ones
            size += 1
        text = _fit(text, max_px, size, spacing)
        anchor_attr = f' text-anchor="{anchor}"' if anchor != "start" else ""
        return (f'<text x="{x}" y="{y}"{anchor_attr} class="s {cls}" font-size="{size}" font-weight="700"'
                f'{_ls(2, lang)}>{esc(text)}</text>')

    def _card(self, stats: UserStats, opts: RenderOptions, attrs: list[tuple[str, float]], ovr: int, tx: dict) -> str:
        lang = opts.lang
        x, y, w, h = 34, 26, 262, 392
        tier = tier_of(ovr)
        _, (c1, c2, c3), ink, accent, shine, shard = TIERS[tier]
        tier_name = tx["tiers"][tier]
        path = _card_path(x, y, w, h)
        out = [
            '<defs>'
            f'<linearGradient id="cardbg" x1="0" y1="0" x2=".35" y2="1"><stop offset="0" stop-color="{c1}"/>'
            f'<stop offset=".5" stop-color="{c2}"/><stop offset="1" stop-color="{c3}"/></linearGradient>'
            '<linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="#fff" stop-opacity="{shine}"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            '<radialGradient id="fade" cx=".5" cy=".46" r=".52"><stop offset=".55" stop-color="#fff"/>'
            '<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            f'<mask id="photofade"><rect x="{x + 100}" y="{y + 30}" width="150" height="150" fill="url(#fade)"/></mask>'
            f'<clipPath id="cardclip"><path d="{path}"/></clipPath></defs>',
            f'<path d="{path}" fill="#000" opacity=".45" transform="translate(5 7)"/>',
            f'<path d="{path}" fill="url(#cardbg)"/>',
            f'<g clip-path="url(#cardclip)">',
        ]
        # crystal shards: fixed triangles in card units (0..1), lighter and darker than the base
        for (ax, ay, bx2, by2, cx2, cy2, op) in SHARDS:
            out.append(f'<polygon points="{x + ax * w:.1f},{y + ay * h:.1f} {x + bx2 * w:.1f},{y + by2 * h:.1f} '
                       f'{x + cx2 * w:.1f},{y + cy2 * h:.1f}" fill="{shard if op > 0 else "#000"}" opacity="{min(.6, abs(op) * 1.8) if op > 0 else abs(op)}"/>')
        # gold light streaks cutting across the card, as on the special editions
        out.append(
            '<linearGradient id="beam" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF6D0" stop-opacity=".95"/>'
            f'<stop offset=".45" stop-color="{shard}" stop-opacity=".8"/><stop offset="1" stop-color="{shard}" stop-opacity="0"/></linearGradient>'
        )
        for (ax, ay, bx2, by2, cx2, cy2, dx2, dy2) in BEAMS:
            out.append(f'<polygon points="{x + ax * w:.1f},{y + ay * h:.1f} {x + bx2 * w:.1f},{y + by2 * h:.1f} '
                       f'{x + cx2 * w:.1f},{y + cy2 * h:.1f} {x + dx2 * w:.1f},{y + dy2 * h:.1f}" fill="url(#beam)"/>')
        out.append(f'<rect class="shine" x="{x - 40}" y="{y}" width="120" height="{h}" fill="url(#sheen)" transform="skewX(-12)"/>')
        out.append("</g>")
        out.append(f'<path d="{path}" fill="none" stroke="{accent}" stroke-width="4" stroke-opacity=".95"/>'
                   f'<path d="{path}" fill="none" stroke="#fff" stroke-width="1" stroke-opacity=".35"/>')
        inner = _card_path(x + 9, y + 10, w - 18, h - 20)
        out.append(f'<path d="{inner}" fill="none" stroke="{accent}" stroke-width="1.2" stroke-opacity=".6"/>')
        # crest on the top edge: a small shield with a star
        cx, cy = x + w / 2, y + 6
        out.append(f'<path d="M{cx - 13},{cy - 9} h26 v11 q0,10 -13,15 q-13,-5 -13,-15 Z" fill="{c3}" stroke="{accent}" '
                   f'stroke-width="1.5"/><polygon points="{star_points(cx, cy + 3, 6, 2.6)}" fill="{accent}"/>')

        # rating block
        pos, pos_size = _sized(tx["pos"][POSITIONS[archetype(stats)]], 19, 60)
        out.append(
            f'<g class="pop"><text x="{x + 52}" y="{y + 84}" text-anchor="middle" class="s" font-size="50" font-weight="800" fill="{ink}">{ovr}</text>'
            f'<text x="{x + 52}" y="{y + 108}" text-anchor="middle" class="s" font-size="{pos_size}" font-weight="700" fill="{ink}">'
            f'{esc(pos)}</text></g>'
            f'<line x1="{x + 34}" y1="{y + 118}" x2="{x + 70}" y2="{y + 118}" stroke="{ink}" stroke-opacity=".4"/>'
        )
        # "nation" = main language, "club" = GitHub mark-free crest with the initial
        if opts.show("languages") and stats.languages:
            main = stats.languages[0]
            out.append(
                f'<rect x="{x + 36}" y="{y + 126}" width="32" height="20" rx="3" fill="{esc(main.color)}" stroke="{ink}" stroke-opacity=".5"/>'
                f'<text x="{x + 52}" y="{y + 140}" text-anchor="middle" class="s" font-size="9" font-weight="800" fill="#fff">'
                f'{esc(main.name[:3].upper())}</text>'
            )
        crest_y = y + 156
        out.append(
            f'<path d="M{x + 40},{crest_y} h24 v14 q0,10 -12,15 q-12,-5 -12,-15 Z" fill="{ink}" fill-opacity=".85"/>'
            f'<text x="{x + 52}" y="{crest_y + 17}" text-anchor="middle" class="s" font-size="12" font-weight="800" fill="{c2}">'
            f'{esc((stats.username[:1] or "?").upper())}</text>'
        )
        if opts.show("avatar") and stats.avatar_b64:
            out.append(
                f'<image href="{esc(stats.avatar_b64)}" x="{x + 100}" y="{y + 30}" width="150" height="150" '
                'preserveAspectRatio="xMidYMid slice" mask="url(#photofade)"/>'
            )
        else:  # player silhouette
            cx = x + 175
            out.append(
                f'<g fill="{ink}" fill-opacity=".22" mask="url(#photofade)">'
                f'<circle cx="{cx}" cy="{y + 82}" r="30"/>'
                f'<path d="M{cx - 64},{y + 186} Q{cx - 60},{y + 124} {cx},{y + 120} Q{cx + 60},{y + 124} {cx + 64},{y + 186} Z"/></g>'
            )
        name = name_of(stats).upper()
        units = text_units(name)
        size = 22 if units <= 12 else 18 if units <= 16 else 14
        name_attrs = fit_name(name, w - 36, size, bold=True)  # whole name, smaller or squeezed if long
        out.append(
            f'<text x="{x + w / 2}" y="{y + 214}" text-anchor="middle" class="s"{name_attrs} font-weight="800"'
            f'{_ls(.5, lang)} fill="{ink}">{esc(name)}</text>'
            f'<line x1="{x + 30}" y1="{y + 228}" x2="{x + w - 30}" y2="{y + 228}" stroke="{ink}" stroke-opacity=".35"/>'
            f'<line x1="{x + w / 2}" y1="{y + 238}" x2="{x + w / 2}" y2="{y + 320}" stroke="{ink}" stroke-opacity=".35"/>'
        )
        for i, (code, norm) in enumerate(attrs):
            col, row = i // 3, i % 3
            ax = x + 66 + col * 110
            ay = y + 258 + row * 27
            label, label_size = _sized(tx["attrs"][code], 16, 66)
            out.append(
                f'<text x="{ax}" y="{ay}" text-anchor="end" class="s" font-size="20" font-weight="800" fill="{ink}">{rating(norm)}</text>'
                f'<text x="{ax + 8}" y="{ay}" class="s" font-size="{label_size}" font-weight="500" fill="{ink}">{esc(label)}</text>'
            )
        tier_size = 9 if lang not in NO_SPACING else 10
        out.append(
            f'<text x="{x + w / 2}" y="{y + 346}" text-anchor="middle" class="s" font-size="{tier_size}" font-weight="700"'
            f'{_ls(2, lang)} fill="{ink}" fill-opacity=".75">{esc(_fit(tier_name, w - 60, tier_size, 0 if lang in NO_SPACING else 2))}</text>'
        )
        return self._flip(x, y, w, h, path, c3, accent, "".join(out))

    @staticmethod
    def _flip(x: float, y: float, w: float, h: float, path: str, base: str, accent: str, front: str) -> str:
        """The card is dealt face down and turns over as the image loads: its back (a dark pitch-green shield with
        a ball emblem) narrows to nothing, then the face opens out. It plays once. With motion off only the face
        shows."""
        cx, cy = x + w / 2, y + h / 2
        stripes = "".join(f'<rect x="{x + i * 22}" y="{y - 10}" width="11" height="{h + 20}" fill="#FFFFFF" fill-opacity=".04"/>'
                          for i in range(0, int(w / 22) + 1))
        ball = (f'<circle cx="{cx}" cy="{cy - 10}" r="34" fill="#F8FAFC" stroke="{accent}" stroke-width="3"/>'
                f'<path d="M{cx},{cy - 26} l15,11 -6,18 h-18 l-6,-18z" fill="#0F172A"/>'
                + "".join(f'<path d="M{cx + 34 * dx:.1f},{cy - 10 + 34 * dy:.1f} l{-9 * dx:.1f},{-9 * dy:.1f}" stroke="#0F172A" '
                          'stroke-width="2.5"/>' for dx, dy in ((0, -1), (.95, -.31), (.59, .81), (-.59, .81), (-.95, -.31))))
        back = ('<defs><linearGradient id="cardback" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#14532D"/>'
                f'<stop offset="1" stop-color="#052E16"/></linearGradient><clipPath id="backclip"><path d="{path}"/></clipPath></defs>'
                f'<path d="{path}" fill="url(#cardback)" stroke="{accent}" stroke-width="3"/>'
                f'<g clip-path="url(#backclip)">{stripes}'
                f'<circle cx="{cx}" cy="{cy - 10}" r="64" fill="none" stroke="#F8FAFC" stroke-opacity=".5" stroke-width="2"/>'
                f'<path d="M{x},{cy - 10} H{x + w}" stroke="#F8FAFC" stroke-opacity=".5" stroke-width="2"/></g>' + ball)
        # turn round the card's own centre (not the box of everything drawn on it, which leans right)
        pivot = f'style="transform-origin:{cx:g}px {cy:g}px"'
        return (f'<g class="flipb" opacity="0" {pivot}>{back}</g>'
                f'<g class="flipf" {pivot}>{front}</g>')

    def _stat_box(self, bx: float, by: float, bh: float, label: str, value: int, size: float, lang: str) -> str:
        spacing = 0 if lang in NO_SPACING else 0.8
        text, label_size = _sized(label, size if lang not in NO_SPACING else size + 1, 74, spacing)
        return (
            f'<rect x="{bx}" y="{by}" width="80" height="{bh}" rx="8" fill="#fff" fill-opacity=".05" stroke="{LINE}"/>'
            f'<text x="{bx + 40}" y="{by + bh * 0.56:.1f}" text-anchor="middle" class="s ink" font-size="{20 if bh < 54 else 21}" font-weight="800">'
            f'{esc(fmt_compact(value))}</text>'
            f'<text x="{bx + 40}" y="{by + bh - 8}" text-anchor="middle" class="s gd" font-size="{label_size}" font-weight="700"'
            f'{_ls(0.8, lang)}>{esc(text)}</text>'
        )

    def _season(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        x, y = 330, 98
        st = tx["stats"]
        items = [("commits", st["goals"], stats.total_commits), ("prs", st["assists"], stats.total_prs),
                 ("stars", st["fans"], stats.total_stars), ("repos", st["caps"], stats.public_repos),
                 ("streak", st["win_streak"], stats.streak_days)]
        items = [i for i in items if opts.show(i[0])][:5]
        out = [self._heading(x, y, tx["season_stats"], opts.lang)]
        for i, (_, label, value) in enumerate(items):
            out.append(self._stat_box(x + i * 88, y + 10, 54, label, value, 8.5, opts.lang))
        return "".join(out)

    def _chemistry(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        if not opts.show("languages") or not stats.languages:
            return ""
        x, y, w = 330, 186, 432
        return self._heading(x, y, tx["chemistry"], opts.lang) + self._chem_icons(stats, x - 6, y + 8, w + 12, 6)

    def _chem_icons(self, stats: UserStats, x: float, y: float, w: float, count: int) -> str:
        """One gold style glyph per language, with the name and share on one line under it."""
        langs = stats.languages[:count]
        slot = w / max(4, len(langs))
        out = []
        for i, lng in enumerate(langs):
            cx = x + slot * i + slot / 2
            pct = f" {lng.percentage:.0f}%"
            name = _fit(lng.name, slot - 8 - _text_px(pct, 9), 9.5)
            out.append(
                f'<g class="pop" style="animation-delay:{0.08 * i + 0.2:.2f}s">'
                f'<rect x="{cx - 13:.1f}" y="{y}" width="26" height="26" rx="6" fill="#fff" fill-opacity=".05" stroke="{GOLD}" '
                'stroke-opacity=".35"/>'
                f'<path transform="translate({cx - 7.8:.1f} {y + 5.2:.1f}) scale(.65)" d="{CHEM_ICONS[i % len(CHEM_ICONS)]}" '
                f'fill="{GOLD}" fill-rule="evenodd"/>'
                f'<circle cx="{cx + 11:.1f}" cy="{y + 2}" r="3.5" fill="{esc(lng.color)}" stroke="#08110C" stroke-width="1.5"/>'
                f'<text x="{cx:.1f}" y="{y + 39}" text-anchor="middle" class="s ink" font-size="9.5" font-weight="700">'
                f'{esc(name)}<tspan class="gd" font-size="9">{pct}</tspan></text></g>'
            )
        return "".join(out)

    def _squad(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        x, y = 330, 262
        out = [self._heading(x, y, tx["xi_top"], opts.lang)]
        if not opts.show("top_repos") or not stats.top_repos:
            out.append(f'<text x="{x}" y="{y + 40}" class="s dim" font-size="12">{esc(_fit(tx["no_squad_compact"], 432, 12))}</text>')
            return "".join(out)
        for i, repo in enumerate(stats.top_repos[:3]):
            bx = x + i * 146
            score = max(40, min(99, round(40 + 59 * log_score(repo.stars + repo.forks * 2, 5000))))
            language = repo.primary_language or tx["code_fallback"]
            out.append(
                f'<g class="pop" style="animation-delay:{0.15 * i + 0.3:.2f}s">'
                f'<rect x="{bx}" y="{y + 10}" width="136" height="76" rx="9" fill="#fff" fill-opacity=".06" stroke="{GOLD}" stroke-opacity=".45"/>'
                f'<rect x="{bx}" y="{y + 10}" width="5" height="76" rx="2" fill="{esc(repo.language_color)}"/>'
                f'<text x="{bx + 16}" y="{y + 38}" class="s gd" font-size="22" font-weight="800">{score}</text>'
                f'<text x="{bx + 50}" y="{y + 30}" class="s dim" font-size="9" font-weight="700">{esc(_fit(language.upper(), 80, 9))}</text>'
                f'<text x="{bx + 50}" y="{y + 42}" class="s ink" font-size="10">★ {esc(fmt_compact(repo.stars))} · ⑂ {esc(fmt_compact(repo.forks))}</text>'
                f'<text x="{bx + 16}" y="{y + 70}" class="s ink" font-size="12" font-weight="700">{esc(truncate(repo.name, 18))}</text></g>'
            )
        return "".join(out)

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        if opts.layout == "full":
            return self._render_full(stats, opts, tx)
        return self._render_compact(stats, opts, tx)

    def _header(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        """Title, @user · location and the live SEASON badge (right-aligned, sized to its text)."""
        lang, w = opts.lang, self.width
        season = datetime.now(timezone.utc).year
        badge = tx["season_year"].format(year=season)
        badge_px = _text_px(badge, 10, 0 if lang in NO_SPACING else 1.5)
        title = (opts.custom_title or tx["player_card"]).upper()[:22]
        room = (w - 34) - badge_px - 30 - 330
        title = _fit(title, min(room, 280), 21.5, 0 if lang in NO_SPACING else 1.5)
        where = f" · {fit(stats.location, 26)}" if stats.location else ""
        return (
            f'<text x="330" y="52" class="s ink" font-size="20" font-weight="800"{_ls(1.5, lang)}>{esc(title)}</text>'
            f'<text x="330" y="72" class="s dim"{fit_name(f"@{stats.username}{where}", (w - 34) - badge_px - 40 - 330, 12)}>'
            f'@{esc(stats.username)}{esc(where)}</text>'
            f'<circle class="live" cx="{w - 34 - badge_px - 10:.1f}" cy="47" r="4" fill="{GREEN}"/>'
            f'<text x="{w - 34}" y="51" text-anchor="end" class="s gr" font-size="10" font-weight="700"{_ls(1.5, lang)}>{esc(badge)}</text>'
        )

    def _desc(self, stats: UserStats, tx: dict, ovr: int, squad: int | None = None) -> str:
        text = tx["desc"].format(ovr_label=tx["ovr"], ovr=ovr, pos=tx["pos"][POSITIONS[archetype(stats)]],
                                 commits=stats.total_commits, stars=stats.total_stars)
        if squad is not None:
            text += tx["desc_squad"].format(n=squad)
        return text

    def _seasons(self, tx: dict, years: int, key: str) -> str:
        return tx[f"{key}_one" if years == 1 else f"{key}_many"].format(n=years)

    def _render_compact(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        w, h = self.width, self.height
        lang = opts.lang
        attrs = attributes(stats)
        ovr = overall(attrs)
        parts = [_stadium(w, h), self._card(stats, opts, attrs, ovr, tx), self._header(stats, opts, tx)]
        parts.append(self._season(stats, opts, tx))
        parts.append(self._chemistry(stats, opts, tx))
        parts.append(self._squad(stats, opts, tx))
        foot = [tx["market"].format(v=market_value_text(stats, lang))]
        if opts.show("followers"):
            foot.append(tx["supporters"].format(n=fmt_compact(stats.followers)))
        if opts.show("age"):
            foot.append(self._seasons(tx, stats.account_age_years, "season"))
        spacing = 0 if lang in NO_SPACING else 1
        left = _fit(foot[0], 300, 12, spacing)
        right = _fit(" · ".join(foot[1:]), (w - 34 - 330) - _text_px(left, 12, spacing) - 16, 11, spacing)
        parts.append(
            f'<text x="330" y="392" class="s gd" font-size="12" font-weight="800"{_ls(1, lang)}>{esc(left)}</text>'
            f'<text x="{w - 34}" y="392" text-anchor="end" class="s dim" font-size="11" font-weight="700"{_ls(1, lang)}>'
            f'{esc(right)}</text>'
        )
        return svg_document(w, h, "".join(parts), style=STYLE, title=tx["svg_title"].format(user=stats.username),
                            desc=self._desc(stats, tx, ovr))

    # ------------------------------------------------------------------ full layout

    def _render_full(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        w, h = self.width, self.full_height
        lang = opts.lang
        attrs = attributes(stats)
        ovr = overall(attrs)
        parts = [_stadium(w, h, pitch=370), self._card(stats, opts, attrs, ovr, tx), self._header(stats, opts, tx)]
        parts.append(self._season_full(stats, opts, tx))
        parts.append(self._chemistry_full(stats, opts, tx))
        parts.append(self._form(stats, opts, tx))
        parts.append(self._squad_list(stats, opts, 446, tx))
        foot = [tx["market"].format(v=market_value_text(stats, lang))]
        if opts.show("age"):
            foot.append(self._seasons(tx, stats.account_age_years, "club"))
        foot.append(f"{tx['ovr']} {ovr} · {tx['pos'][POSITIONS[archetype(stats)]]}")
        spacing = 0 if lang in NO_SPACING else 1
        left = _fit(foot[0], 340, 12, spacing)
        right = _fit(" · ".join(foot[1:]), (w - 68) - _text_px(left, 12, spacing) - 20, 11, spacing)
        parts.append(
            f'<text x="34" y="{h - 22}" class="s gd" font-size="12" font-weight="800"{_ls(1, lang)}>{esc(left)}</text>'
            f'<text x="{w - 34}" y="{h - 22}" text-anchor="end" class="s dim" font-size="11" font-weight="700"{_ls(1, lang)}>'
            f'{esc(right)}</text>'
        )
        shown = min(10, len(stats.top_repos))
        return svg_document(w, h, "".join(parts), style=FULL_STYLE, title=tx["svg_title"].format(user=stats.username),
                            desc=self._desc(stats, tx, ovr, shown))

    def _season_full(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        x, y = 330, 98
        st = tx["stats"]
        items = [("commits", st["goals"], stats.total_commits), ("prs", st["assists"], stats.total_prs),
                 ("issues", st["tackles"], stats.total_issues), ("stars", st["fans"], stats.total_stars),
                 ("forks", st["transfers"], stats.total_forks), ("repos", st["caps"], stats.public_repos),
                 ("followers", st["supporters"], stats.followers),
                 ("activity", st["matches"], stats.contributions_last_year),
                 ("streak", st["win_streak"], stats.streak_days), ("streak", st["best_run"], stats.longest_streak_days)]
        items = [i for i in items if opts.show(i[0])]
        out = [self._heading(x, y, tx["season_stats"], opts.lang)]
        if not items:
            out.append(f'<text x="{x}" y="{y + 40}" class="s dim" font-size="12">{esc(_fit(tx["embargo"], 432, 12))}</text>')
        for i, (_, label, value) in enumerate(items):
            out.append(self._stat_box(x + (i % 5) * 88, y + 10 + (i // 5) * 58, 52, label, value, 8, opts.lang))
        return "".join(out)

    def _chemistry_full(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        x, y, w = 330, 240, 432
        out = [self._heading(x, y, tx["chemistry"], opts.lang)]
        if not opts.show("languages"):
            out.append(f'<text x="{x}" y="{y + 24}" class="s dim" font-size="11">{esc(_fit(tx["tactics_secret"], w, 11))}</text>')
            return "".join(out)
        if not stats.languages:
            out.append(f'<rect x="{x}" y="{y + 10}" width="{w}" height="10" rx="2" fill="#fff" fill-opacity=".06"/>'
                       f'<text x="{x}" y="{y + 38}" class="s dim" font-size="11">{esc(_fit(tx["no_chemistry"], w, 11))}</text>')
            return "".join(out)
        out.append(self._chem_icons(stats, x - 6, y + 6, w + 12, 6))
        return "".join(out)

    def _form(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        lang = opts.lang
        x, y = 330, 300
        head_px = min(140.0, _text_px(tx["calendar"], 10 if lang not in NO_SPACING else 11, 0 if lang in NO_SPACING else 2))
        pill = _fit(tx["weeks12"], 70, 9.5)
        pill_w = _text_px(pill, 9.5) + 18
        px = x + head_px + 10
        out = [self._heading(x, y, tx["calendar"], lang, max_px=140),
               '<defs><linearGradient id="wk" x1="0" x2="1"><stop offset="0" stop-color="#16A34A"/>'
               f'<stop offset="1" stop-color="{GOLD}"/></linearGradient></defs>'
               f'<rect class="grow" x="{px:.1f}" y="{y - 11}" width="{pill_w:.1f}" height="15" rx="7.5" fill="url(#wk)"/>'
               f'<text x="{px + 9:.1f}" y="{y}" class="s" font-size="9.5" font-weight="800" fill="#06200F">{esc(pill)}</text>']
        if not opts.show("activity"):
            out.append(f'<text x="{x}" y="{y + 40}" class="s dim" font-size="12">{esc(_fit(tx["no_fixtures"], 432, 12))}</text>')
            return "".join(out)
        day_names = [weekday_name(d, lang).upper() for d in range(7)]
        cell, gap = 11, 3
        gx, gy = x + 22, y + 12
        for d in range(7):
            label, label_size = _sized(day_names[d], 7.5, 20)
            out.append(f'<text x="{x}" y="{gy + d * (cell + gap) + 9}" class="s dim" font-size="{label_size}" font-weight="700">{esc(label)}</text>')
            for c in range(13):
                out.append(f'<rect x="{gx + c * (cell + gap)}" y="{gy + d * (cell + gap)}" width="{cell}" height="{cell}" rx="2" fill="#fff" fill-opacity=".04"/>')
        activity = stats.recent_activity[-84:]
        if activity and any(activity):
            try:
                end = date.fromisoformat(stats.recent_activity_end) if stats.recent_activity_end else date.today()
            except ValueError:
                end = date.today()
            start = end - timedelta(days=len(activity) - 1)
            first_monday = start - timedelta(days=start.weekday())
            peak = max(activity)
            for i, count in enumerate(activity):
                day = start + timedelta(days=i)
                col = (day - first_monday).days // 7
                if count == 0 or col > 12:
                    continue
                level = min(4, 1 + int(3 * count / peak))
                out.append(f'<rect x="{gx + col * (cell + gap)}" y="{gy + day.weekday() * (cell + gap)}" width="{cell}" height="{cell}" '
                           f'rx="2" fill="{HEAT[level]}"/>')
        else:
            msg = _fit(tx["off_season"], 170, 11)
            box = min(178, max(120, _text_px(msg, 11) * 0.92 + 16))
            cx = gx + 91
            out.append(f'<rect x="{cx - box / 2:.1f}" y="{gy + 37}" width="{box:.1f}" height="22" rx="6" fill="{PITCH}" fill-opacity=".95"/>'
                       f'<text x="{cx}" y="{gy + 52}" text-anchor="middle" class="s ink" font-size="11">{esc(msg)}</text>')
        # form guide (last five weeks)
        form = form_guide(activity) if any(activity) else []
        fy = gy + 7 * (cell + gap) + 14
        form_label = _fit(tx["form"], 60, 9, 0 if lang in NO_SPACING else 1.5)
        form_px = _text_px(form_label, 9, 0 if lang in NO_SPACING else 1.5)
        out.append(f'<text x="{x}" y="{fy + 4}" class="s dim" font-size="9" font-weight="700"{_ls(1.5, lang)}>{esc(form_label)}</text>')
        colors = {"W": GREEN, "D": "#A3A3A3", "L": "#EF4444"}
        first = x + max(52, form_px + 16)
        for i, res in enumerate(form):
            cx = first + i * 21
            out.append(f'<circle class="pop" style="animation-delay:{0.1 * i + 0.4:.1f}s" cx="{cx}" cy="{fy}" r="8.5" fill="{colors[res]}"/>'
                       f'<text x="{cx}" y="{fy + 3.5}" text-anchor="middle" class="s" font-size="9.5" font-weight="800" fill="#0B1F14">'
                       f'{esc(tx["results"][res])}</text>')
        if not form:
            out.append(f'<text x="{first - 8}" y="{fy + 4}" class="s dim" font-size="10">— — — — —</text>')

        # matchday load: weekday totals as vertical bars
        mx, base = 560, gy + 84
        totals = (list(stats.weekday_totals) + [0] * 7)[:7]
        top = max(totals)
        peak_day = day_names[totals.index(top)] if top else "—"
        peak = tx["peak"].format(day=peak_day)
        spacing = 0 if lang in NO_SPACING else 1
        peak_px = _text_px(peak, 10, spacing)
        out.append(self._heading(mx, y, tx["matchdays"], lang, max_px=766 - mx - peak_px - 10)
                   + f'<text x="766" y="{y}" text-anchor="end" class="s gd" font-size="10" font-weight="800"{_ls(1, lang)}>{esc(peak)}</text>')
        for d, total in enumerate(totals):
            bx = mx + d * 30
            bh = 70 * total / top if top else 0
            is_peak = top and total == top
            out.append(f'<rect x="{bx}" y="{base - 70}" width="20" height="70" rx="3" fill="#fff" fill-opacity=".05"/>')
            if bh:
                out.append(f'<rect class="rise" x="{bx}" y="{base - bh:.1f}" width="20" height="{bh:.1f}" rx="3" '
                           f'fill="{GOLD if is_peak else GREEN}" fill-opacity="{1 if is_peak else .75}"/>')
            label, label_size = _sized(day_names[d], 8, 28)
            out.append(f'<text x="{bx + 10}" y="{base + 13}" text-anchor="middle" class="s {"gd" if is_peak else "dim"}" '
                       f'font-size="{label_size}" font-weight="700">{esc(label)}</text>')
        matches = tx["matches_year"].format(n=fmt_int(stats.contributions_last_year))
        out.append(f'<text x="{mx}" y="{fy + 4}" class="s dim" font-size="10">{esc(_fit(matches, 206, 10))}</text>')
        return "".join(out)

    def _squad_list(self, stats: UserStats, opts: RenderOptions, y: float, tx: dict) -> str:
        lang = opts.lang
        x, w = 34, 732
        rh = 26
        top = y + 52
        title_spacing = 0 if lang in NO_SPACING else 2
        title_px = _text_px(tx["squad_list"], 12, title_spacing)
        out = [
            f'<rect x="{x}" y="{y}" width="{w}" height="{52 + rh * 10 + 10}" rx="12" fill="#04100A" fill-opacity=".8" stroke="{GREEN}" stroke-opacity=".35"/>',
            f'<text x="{x + 16}" y="{y + 22}" class="s ink" font-size="12" font-weight="800"{_ls(2, lang)}>{esc(tx["squad_list"])}</text>'
            f'<text x="{x + 16 + title_px + 14:.1f}" y="{y + 22}" class="s dim" font-size="10" font-weight="700"{_ls(1.5, lang)}>'
            f'{esc(tx["top10"])}</text>',
        ]
        if not opts.show("top_repos"):
            out.append(f'<text x="{x + w / 2}" y="{top + 130}" text-anchor="middle" class="s dim" font-size="13">'
                       f'{esc(_fit(tx["confidential"], w - 40, 13))}</text>')
            return "".join(out)
        repos = stats.top_repos[:10]
        if not repos:
            out.append(
                f'<text x="{x + w / 2}" y="{top + 120}" text-anchor="middle" class="s ink" font-size="15" font-weight="700">'
                f'{esc(_fit(tx["no_squad"], w - 40, 15))}</text>'
                f'<text x="{x + w / 2}" y="{top + 142}" text-anchor="middle" class="s dim" font-size="11">'
                f'{esc(_fit(tx["sign_first"], w - 40, 11))}</text>'
            )
            return "".join(out)
        cols = ((x + 92, "middle", tx["col_pos"], 40), (x + 122, "start", tx["col_player"], 300),
                (x + 486, "start", tx["col_style"], 100), (x + 616, "middle", tx["col_rtg"], 50),
                (x + 676, "end", "★", 20), (x + w - 16, "end", "⑂", 20))
        out.append(f'<text x="{x + w - 16}" y="{y + 22}" text-anchor="end" class="s dim" font-size="9" font-weight="700"{_ls(1, lang)}>'
                   f'<tspan class="gr">▌</tspan> {esc(tx["xi"])}   <tspan fill="#5B6B60">▌</tspan> {esc(tx["bench"])}</text>'
                   f'<line x1="{x + 12}" y1="{y + 32}" x2="{x + w - 12}" y2="{y + 32}" stroke="{LINE}"/>')
        head_spacing = 0 if lang in NO_SPACING else 1
        out.append("".join(f'<text x="{cx}" y="{y + 45}" text-anchor="{anchor}" class="s dim" font-size="9" font-weight="700"'
                           f'{_ls(1, lang)}>{esc(_fit(label, room, 9, head_spacing))}</text>'
                           for cx, anchor, label, room in cols))
        vacant = esc(tx["vacant"])
        for i in range(10):
            ry = top + i * rh
            mid = ry + rh / 2
            if i % 2 == 0:
                out.append(f'<rect x="{x + 8}" y="{ry}" width="{w - 16}" height="{rh}" rx="4" fill="#fff" fill-opacity=".035"/>')
            if i >= len(repos):
                out.append(_shirt(x + 52, mid, DIM, "", vacant=True)
                           + f'<text x="{x + 122}" y="{mid + 4}" class="s dim" font-size="11"{_ls(2, lang)} fill-opacity=".6">{vacant}</text>')
                continue
            repo = repos[i]
            pos = repo_position(repo.primary_language)
            pos_label, pos_size = _sized(tx["pos"][pos], 9, 27)
            rtg = repo_rating(repo.stars, repo.forks)
            badge_bg, badge_ink = TIER_BADGE[tier_of(rtg)]
            zone = GREEN if i < 3 else "#3B4A40"
            name = _fit(repo.name, 300, 12.5)
            # rough text widths (bold 12.5px name, 10px description) so the row never runs into STYLE
            name_px = _text_px(name, 12.5)
            room = 476 - 140 - name_px
            desc = _fit(repo.description, room, 10) if room >= 50 and repo.description.strip() else ""
            out.append(
                f'<g class="pop" style="animation-delay:{0.05 * i + 0.2:.2f}s">'
                f'<rect x="{x + 8}" y="{ry + 3}" width="3" height="{rh - 6}" rx="1.5" fill="{zone}"/>'
                f'<text x="{x + 24}" y="{mid + 4}" text-anchor="middle" class="s dim" font-size="10" font-weight="700">{i + 1}</text>'
                + _shirt(x + 52, mid, repo.language_color, str(SHIRTS[i]))
                + f'<rect x="{x + 77}" y="{mid - 8}" width="30" height="16" rx="3" fill="{POS_GROUP[pos]}"/>'
                f'<text x="{x + 92}" y="{mid + 3.5}" text-anchor="middle" class="s" font-size="{pos_size}" font-weight="800" fill="#fff">'
                f'{esc(pos_label)}</text>'
                f'<text x="{x + 122}" y="{mid + 4.5}" class="s ink" font-size="12.5" font-weight="700">{esc(name)}'
                + (f'<tspan class="dim" font-size="10" font-weight="400" dx="8">{esc(desc)}</tspan>' if desc else "")
                + '</text>'
                f'<circle cx="{x + 490}" cy="{mid}" r="4" fill="{esc(repo.language_color)}"/>'
                f'<text x="{x + 500}" y="{mid + 4}" class="s ink" font-size="10.5">'
                f'{esc(_fit(repo.primary_language or tx["utility"], 88, 10.5))}</text>'
                f'<rect x="{x + 600}" y="{mid - 9}" width="32" height="18" rx="4" fill="{badge_bg}"/>'
                f'<text x="{x + 616}" y="{mid + 4.5}" text-anchor="middle" class="s" font-size="11.5" font-weight="800" fill="{badge_ink}">{rtg}</text>'
                f'<text x="{x + 676}" y="{mid + 4}" text-anchor="end" class="s gd" font-size="11.5" font-weight="700">{esc(fmt_compact(repo.stars))}</text>'
                f'<text x="{x + w - 16}" y="{mid + 4}" text-anchor="end" class="s dim" font-size="11">{esc(fmt_compact(repo.forks))}</text></g>'
            )
        return "".join(out)

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        w, h = self.width, 200
        body = (
            _pitch(w, h)
            + f'<rect x="{w / 2 - 22}" y="34" width="44" height="58" rx="5" fill="#DC2626" transform="rotate(10 {w / 2} 63)"/>'
            + f'<text x="{w / 2}" y="132" text-anchor="middle" class="s ink" font-size="26" font-weight="800">'
            f'{esc(_fit(title, w - 60, 26))}</text>'
            + f'<text x="{w / 2}" y="160" text-anchor="middle" class="s dim" font-size="13">{esc(_fit(detail, w - 60, 13))}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = 540, 64
        live_spacing = 0 if opts.lang in NO_SPACING else 1.5
        live_px = _text_px(tx["live"], 11, live_spacing)
        text_x = 46 + live_px + 14
        text = tx["visitor"].format(label=fit(label, 32))
        shown = _fit(text, w - text_x - 18, 15)
        body = (
            f'<rect width="{w}" height="{h}" rx="12" fill="{PITCH}" stroke="{GREEN}" stroke-opacity=".6" stroke-width="2"/>'
            + f'<circle class="live" cx="28" cy="32" r="6" fill="{GREEN}"/>'
            + f'<text x="46" y="37" class="s gr" font-size="11" font-weight="800"{_ls(1.5, opts.lang)}>{esc(tx["live"])}</text>'
            + f'<text x="{text_x:.1f}" y="38" class="s ink" font-size="15" font-weight="700">{esc(shown)}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=text)
