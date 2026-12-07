import unicodedata
from datetime import date, timedelta

from ..i18n import fit, is_wide, pick, text_units, weekday_name
from ..models import UserStats
from .base import fit_name, name_of  # never cut the owner's name or login
from .base import (
    MONO, RenderOptions, Theme, esc, fmt_compact, fmt_int, log_score, pixel_frame, seeded_rng, segments,
    svg_document, truncate,
)

GREEN = "#00FF41"
DARK = "#003B00"
MID = "#008F11"
LIGHT = "#D1FFD6"
BG = "#050505"

TEXT = {
    "en": {
        "title": "GitHub stats of @{user}",
        "desc": "{name}: {commits} commits, {stars} stars",
        "desc_top": ", top {n} repositories",
        "sys_user": "SYS.USER",
        "uptime": "UPTIME", "commits": "COMMITS", "prs": "PULL_REQS", "issues": "ISSUES", "stars": "STARS",
        "forks": "FORKS", "repos": "REPOS", "followers": "FOLLOWERS", "streak": "STREAK", "max_streak": "MAX_STREAK",
        "st_ok": "[ OK ]", "st_online": "[ONLINE]", "st_idle": "[IDLE]", "st_best": "[BEST]",
        "years": "{n}y", "days": "{n}d",
        "h_boot": "[ BOOT_TELEMETRY ]", "h_lang": "[ LANG_MODULES ]", "h_repos": "[ TOP_REPOS ]",
        "no_modules": "NO_MODULES_FOUND", "muted": "ALL_SENSORS_MUTED",
        "mod_loaded": "MODULES_LOADED: ", "size": "SIZE: ",
        "total0": "total 0",
        "no_repos": "> no public repositories yet. run `git init` and come back soon :)",
        "eof": "-- EOF: {n} repos listed --", "eof_one": "-- EOF: 1 repo listed --",
        "col_perms": "PERMS", "col_stars": "STARS", "col_forks": "FORKS", "col_load": "LOAD",
        "col_lang": "LANG", "col_name": "NAME",
        "h_activity": "[ ACTIVITY_MAP // 12W ]", "no_signal": "NO_SIGNAL",
        "contrib": "CONTRIB_1Y", "active_days": "ACTIVE_DAYS", "avg": "AVG_PER_DAY", "peak": "PEAK_DAY",
        "less": "LESS", "more": "MORE", "h_cron": "[ CRON // WEEKDAYS ]",
        "src": "SRC", "top": "TOP {n}", "exit": "EXIT 0", "err": "ERR",
        "visitor": "RADAR ON // VISITOR FROM: ",
    },
    "pt": {
        "title": "Estatísticas do GitHub de @{user}",
        "desc": "{name}: {commits} commits, {stars} estrelas",
        "desc_top": ", top {n} repositórios",
        "sys_user": "SYS.USUÁRIO",
        "uptime": "TEMPO_ATIVO", "commits": "COMMITS", "prs": "PULL_REQS", "issues": "ISSUES", "stars": "ESTRELAS",
        "forks": "FORKS", "repos": "REPOS", "followers": "SEGUIDORES", "streak": "SEQUÊNCIA", "max_streak": "SEQ_MÁXIMA",
        "st_ok": "[ OK ]", "st_online": "[ATIVO]", "st_idle": "[OCIOSO]", "st_best": "[RECORDE]",
        "years": "{n}a", "days": "{n}d",
        "h_boot": "[ TELEMETRIA_DE_BOOT ]", "h_lang": "[ MÓDULOS_DE_LINGUAGEM ]", "h_repos": "[ REPOS_EM_DESTAQUE ]",
        "no_modules": "NENHUM_MÓDULO_ENCONTRADO", "muted": "TODOS_OS_SENSORES_MUDOS",
        "mod_loaded": "MÓDULOS_CARREGADOS: ", "size": "TAMANHO: ",
        "total0": "total 0",
        "no_repos": "> nenhum repositório público ainda. rode `git init` e volte logo :)",
        "eof": "-- EOF: {n} repos listados --", "eof_one": "-- EOF: 1 repo listado --",
        "col_perms": "PERMS", "col_stars": "ESTRELAS", "col_forks": "FORKS", "col_load": "CARGA",
        "col_lang": "LING", "col_name": "NOME",
        "h_activity": "[ MAPA_DE_ATIVIDADE // 12S ]", "no_signal": "SEM_SINAL",
        "contrib": "CONTRIB_1A", "active_days": "DIAS_ATIVOS", "avg": "MÉDIA_DIA", "peak": "DIA_PICO",
        "less": "MENOS", "more": "MAIS", "h_cron": "[ CRON // DIAS_DA_SEMANA ]",
        "src": "FONTE", "top": "TOP {n}", "exit": "SAÍDA 0", "err": "ERRO",
        "visitor": "RADAR ATIVO // VISITANTE DE: ",
    },
    "de": {
        "title": "GitHub-Statistiken von @{user}",
        "desc": "{name}: {commits} Commits, {stars} Sterne",
        "desc_top": ", Top {n} Repositories",
        "sys_user": "SYS.NUTZER",
        "uptime": "LAUFZEIT", "commits": "COMMITS", "prs": "PULL_REQS", "issues": "ISSUES", "stars": "STERNE",
        "forks": "FORKS", "repos": "REPOS", "followers": "FOLLOWER", "streak": "SERIE", "max_streak": "MAX_SERIE",
        "st_ok": "[ OK ]", "st_online": "[ONLINE]", "st_idle": "[LEERLAUF]", "st_best": "[REKORD]",
        "years": "{n}J", "days": "{n}T",
        "h_boot": "[ BOOT_TELEMETRIE ]", "h_lang": "[ SPRACHMODULE ]", "h_repos": "[ TOP_REPOS ]",
        "no_modules": "KEINE_MODULE_GEFUNDEN", "muted": "ALLE_SENSOREN_STUMM",
        "mod_loaded": "MODULE_GELADEN: ", "size": "GRÖSSE: ",
        "total0": "insgesamt 0",
        "no_repos": "> noch keine öffentlichen Repos. führ `git init` aus und komm bald wieder :)",
        "eof": "-- EOF: {n} Repos gelistet --", "eof_one": "-- EOF: 1 Repo gelistet --",
        "col_perms": "RECHTE", "col_stars": "STERNE", "col_forks": "FORKS", "col_load": "LAST",
        "col_lang": "SPRACHE", "col_name": "NAME",
        "h_activity": "[ AKTIVITÄT // 12W ]", "no_signal": "KEIN_SIGNAL",
        "contrib": "BEITR_1J", "active_days": "AKTIVE_TAGE", "avg": "SCHNITT_TAG", "peak": "TOP_TAG",
        "less": "WENIG", "more": "VIEL", "h_cron": "[ CRON // WOCHENTAGE ]",
        "src": "QUELLE", "top": "TOP {n}", "exit": "EXIT 0", "err": "FEHLER",
        "visitor": "RADAR AN // BESUCHER AUS: ",
    },
    "hi": {
        "title": "@{user} के GitHub आँकड़े",
        "desc": "{name}: {commits} कमिट, {stars} स्टार",
        "desc_top": ", शीर्ष {n} रिपॉज़िटरी",
        "sys_user": "सिस.यूज़र",
        "uptime": "अपटाइम", "commits": "कमिट", "prs": "पुल_रिक्वेस्ट", "issues": "इश्यू", "stars": "स्टार",
        "forks": "फ़ोर्क", "repos": "रिपो", "followers": "फ़ॉलोअर", "streak": "स्ट्रीक", "max_streak": "अधिकतम_स्ट्रीक",
        "st_ok": "[ ठीक ]", "st_online": "[ऑनलाइन]", "st_idle": "[निष्क्रिय]", "st_best": "[सर्वश्रेष्ठ]",
        "years": "{n} वर्ष", "days": "{n} दिन",
        "h_boot": "[ बूट_टेलीमेट्री ]", "h_lang": "[ भाषा_मॉड्यूल ]", "h_repos": "[ शीर्ष_रिपो ]",
        "no_modules": "कोई_मॉड्यूल_नहीं_मिला", "muted": "सभी_सेंसर_म्यूट",
        "mod_loaded": "लोड_मॉड्यूल: ", "size": "आकार: ",
        "total0": "कुल 0",
        "no_repos": "> अभी कोई सार्वजनिक रिपॉज़िटरी नहीं। `git init` चलाएँ और जल्द लौटें :)",
        "eof": "-- EOF: {n} रिपो सूचीबद्ध --", "eof_one": "-- EOF: 1 रिपो सूचीबद्ध --",
        "col_perms": "अनुमति", "col_stars": "स्टार", "col_forks": "फ़ोर्क", "col_load": "लोड",
        "col_lang": "भाषा", "col_name": "नाम",
        "h_activity": "[ गतिविधि // 12 सप्ताह ]", "no_signal": "सिग्नल_नहीं",
        "contrib": "योगदान_1वर्ष", "active_days": "सक्रिय_दिन", "avg": "औसत/दिन", "peak": "शीर्ष_दिन",
        "less": "कम", "more": "अधिक", "h_cron": "[ CRON // सप्ताह_के_दिन ]",
        "src": "स्रोत", "top": "शीर्ष {n}", "exit": "निकास 0", "err": "त्रुटि",
        "visitor": "रडार चालू // आगंतुक: ",
    },
    "zh": {
        "title": "@{user} 的 GitHub 统计",
        "desc": "{name}：{commits} 次提交，{stars} 个星标",
        "desc_top": "，前 {n} 个仓库",
        "sys_user": "系统.用户",
        "uptime": "运行时间", "commits": "提交", "prs": "拉取请求", "issues": "议题", "stars": "星标",
        "forks": "复刻", "repos": "仓库", "followers": "关注者", "streak": "连续天数", "max_streak": "最长连续",
        "st_ok": "[正常]", "st_online": "[在线]", "st_idle": "[空闲]", "st_best": "[最佳]",
        "years": "{n}年", "days": "{n}天",
        "h_boot": "[ 启动遥测 ]", "h_lang": "[ 语言模块 ]", "h_repos": "[ 热门仓库 ]",
        "no_modules": "未找到模块", "muted": "所有传感器已静音",
        "mod_loaded": "已加载模块: ", "size": "大小: ",
        "total0": "总计 0",
        "no_repos": "> 还没有公开仓库。运行 `git init`，稍后再来 :)",
        "eof": "-- EOF: 已列出 {n} 个仓库 --", "eof_one": "-- EOF: 已列出 1 个仓库 --",
        "col_perms": "权限", "col_stars": "星标", "col_forks": "复刻", "col_load": "负载",
        "col_lang": "语言", "col_name": "名称",
        "h_activity": "[ 活动图 // 12周 ]", "no_signal": "无信号",
        "contrib": "年度贡献", "active_days": "活跃天数", "avg": "日均", "peak": "高峰日",
        "less": "少", "more": "多", "h_cron": "[ CRON // 星期 ]",
        "src": "来源", "top": "前 {n}", "exit": "退出码 0", "err": "错误",
        "visitor": "雷达开启 // 访客来自: ",
    },
    "ja": {
        "title": "@{user} の GitHub 統計",
        "desc": "{name}: {commits} コミット、{stars} スター",
        "desc_top": "、上位 {n} リポジトリ",
        "sys_user": "システム.ユーザー",
        "uptime": "稼働時間", "commits": "コミット", "prs": "プルリク", "issues": "Issue", "stars": "スター",
        "forks": "フォーク", "repos": "リポジトリ", "followers": "フォロワー", "streak": "連続記録", "max_streak": "最長記録",
        "st_ok": "[ OK ]", "st_online": "[稼働中]", "st_idle": "[待機]", "st_best": "[最高]",
        "years": "{n}年", "days": "{n}日",
        "h_boot": "[ 起動テレメトリ ]", "h_lang": "[ 言語モジュール ]", "h_repos": "[ 人気リポジトリ ]",
        "no_modules": "モジュールが見つかりません", "muted": "全センサー消音",
        "mod_loaded": "読込モジュール: ", "size": "サイズ: ",
        "total0": "合計 0",
        "no_repos": "> 公開リポジトリはまだありません。`git init` して、また来てね :)",
        "eof": "-- EOF: {n} 件のリポジトリ --", "eof_one": "-- EOF: 1 件のリポジトリ --",
        "col_perms": "権限", "col_stars": "スター", "col_forks": "フォーク", "col_load": "負荷",
        "col_lang": "言語", "col_name": "名前",
        "h_activity": "[ 活動マップ // 12週 ]", "no_signal": "信号なし",
        "contrib": "年間貢献", "active_days": "活動日数", "avg": "日平均", "peak": "ピーク曜日",
        "less": "少", "more": "多", "h_cron": "[ CRON // 曜日 ]",
        "src": "ソース", "top": "上位 {n}", "exit": "終了コード 0", "err": "エラー",
        "visitor": "レーダー稼働 // 訪問者: ",
    },
}

STYLE = (
    f".m{{font-family:{MONO}}}"
    f".g{{fill:{GREEN}}}.mid{{fill:{MID}}}.lt{{fill:{LIGHT}}}"
    ".blink{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
    # `both` keeps elements hidden only while the animation is pending; with reduced motion
    # (animation:none) they are simply visible.
    ".seg{animation:on .2s steps(1) both}@keyframes on{from{opacity:0}to{opacity:1}}"
    ".boot{animation:on .1s steps(1) both}"
    ".hover{animation:hover 3s ease-in-out infinite}@keyframes hover{50%{transform:translateY(-3px)}}"
    ".beam{animation:beam 2.4s ease-in-out infinite}@keyframes beam{50%{opacity:.55}}"
    ".ul{animation:ul 1s steps(1) infinite}@keyframes ul{50%{fill:#D1FFD6}}"
    ".tw{animation:tw 2.8s ease-in-out infinite}@keyframes tw{50%{opacity:.15}}"
)


def _rain(seed: str, width: int, height: int) -> str:
    """Rows of 0/1 spaced into columns. The pattern repeats every `height` px and the block
    scrolls down by exactly `height`, so the loop is seamless."""
    rng = seeded_rng(seed)
    cols = width // 20 + 1
    count = height // 20
    period = count * 20
    lines = ["".join(rng.choice("01") if rng.random() > 0.35 else " " for _ in range(cols)) for _ in range(count)]
    rows = [
        f'<text x="4" y="{i * 20 + 14 - period * rep}" xml:space="preserve">{line}</text>'
        for rep in (0, 1)
        for i, line in enumerate(lines)
    ]
    return (
        f"<style>.rain{{animation:rain 24s linear infinite}}"
        f"@keyframes rain{{from{{transform:translateY(0)}}to{{transform:translateY({period}px)}}}}</style>"
        f'<g opacity="0.05" class="m g" font-size="14" letter-spacing="11.6" clip-path="url(#inner)">'
        f'<g class="rain">{"".join(rows)}</g></g>'
    )


def _frame(width: int, height: int) -> str:
    return (
        '<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#03080A"/>'
        '<stop offset="1" stop-color="#050505"/></linearGradient></defs>'
        f'<rect width="{width}" height="{height}" fill="url(#sky)"/>'
        f'<clipPath id="inner"><rect x="18" y="18" width="{width - 36}" height="{height - 36}"/></clipPath>'
        f'<polygon points="{pixel_frame(8, 8, width - 16, height - 16, 6)}" fill="none" stroke="{GREEN}" stroke-width="3"/>'
        f'<polygon points="{pixel_frame(18, 18, width - 36, height - 36, 4)}" fill="none" stroke="{DARK}" stroke-width="2"/>'
    )


def _space(seed: str, width: int, height: int) -> str:
    """Deep-space backdrop: faint green/teal nebulae and a seeded starfield, a few stars twinkling."""
    rng = seeded_rng(seed + ":stars")
    stars = []
    for i in range(int(width * height / 4200)):
        x, y = rng.uniform(20, width - 20), rng.uniform(20, height - 20)
        r = rng.choice((0.6, 0.8, 0.8, 1.1, 1.5))
        tw = f' class="tw" style="animation-delay:{rng.uniform(0, 3):.1f}s"' if i % 6 == 0 else ""
        color = "#E8FFE8" if i % 4 else "#7FDBFF"
        stars.append(f'<circle{tw} cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{color}" fill-opacity="{rng.uniform(.25, .7):.2f}"/>')
    return (
        '<defs><radialGradient id="neb1"><stop offset="0" stop-color="#00FF41" stop-opacity=".10"/>'
        '<stop offset="1" stop-color="#00FF41" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="neb2"><stop offset="0" stop-color="#14B8A6" stop-opacity=".09"/>'
        '<stop offset="1" stop-color="#14B8A6" stop-opacity="0"/></radialGradient></defs>'
        f'<g clip-path="url(#inner)"><ellipse cx="{width * .78:.0f}" cy="{height * .22:.0f}" rx="{width * .45:.0f}" ry="{height * .35:.0f}" fill="url(#neb1)"/>'
        f'<ellipse cx="{width * .15:.0f}" cy="{height * .8:.0f}" rx="{width * .4:.0f}" ry="{height * .3:.0f}" fill="url(#neb2)"/>'
        + "".join(stars) + "</g>"
    )


# 16x7 pixel saucer: d = glass dome, a = alien inside, h = hull, l = running light, b = belly
UFO = (
    "......dddd......",
    ".....dadad......",
    "....ddaaaadd....",
    ".hhhhhhhhhhhhhh.",
    "hhlhhhlhhhlhhhlh",
    ".hhhhhhhhhhhhhh.",
    "....bbbbbbbb....",
)


def _ufo(label: str, right: float, y: float, px: float = 4.5, beam: float = 44) -> str:
    """Pixel-art flying saucer hovering at the top right, its tractor beam lighting up the label."""
    w = 16 * px
    x = right - w
    colors = {"d": "#7FDBFF", "a": "#00FF41", "h": "#9AA5A0", "b": "#00FF41"}
    pix, light = [], 0
    for r, row in enumerate(UFO):
        for c, ch in enumerate(row):
            if ch == ".":
                continue
            rx, ry = x + c * px, y + r * px
            if ch == "l":
                pix.append(f'<rect class="ul" style="animation-delay:{light * .25:.2f}s" x="{rx:g}" y="{ry:g}" '
                           f'width="{px:g}" height="{px:g}" fill="#00FF41"/>')
                light += 1
            else:
                op = ' fill-opacity=".55"' if ch == "d" else ""
                pix.append(f'<rect x="{rx:g}" y="{ry:g}" width="{px:g}" height="{px:g}" fill="{colors[ch]}"{op}/>')
    # hull shading: a darker underside row
    pix.append(f'<rect x="{x + px:g}" y="{y + 5 * px:g}" width="{14 * px:g}" height="{px / 2:g}" fill="#000" fill-opacity=".35"/>')
    by, bw0, bw1 = y + 7 * px, 8 * px, w + 6
    beam_poly = f"{x + 4 * px:g},{by:g} {x + 12 * px:g},{by:g} {x + w / 2 + bw1 / 2:g},{by + beam:g} {x + w / 2 - bw1 / 2:g},{by + beam:g}"
    label = truncate(label, 8)
    size = 20 if len(label) <= 3 else 15
    return (
        '<defs><linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#00FF41" stop-opacity=".55"/>'
        '<stop offset="1" stop-color="#00FF41" stop-opacity=".04"/></linearGradient>'
        '<filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2.2" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'
        f'<polygon class="beam" points="{beam_poly}" fill="url(#beam)"/>'
        f'<text x="{x + w / 2:g}" y="{by + beam - 8:g}" text-anchor="middle" class="m" font-size="{size}" font-weight="700" '
        f'fill="#D1FFD6" filter="url(#glow)">{esc(label)}</text>'
        f'<g class="hover" filter="url(#glow)">{"".join(pix)}</g>'
    )


def _alien(x: float, y: float, px: float = 1.6) -> str:
    """Tiny pixel alien head for the prompt line."""
    rows = ("..gggg..", ".gggggg.", "gkkggkkg", "gkkggkkg", ".gggggg.", "..gggg..", "...gg...")
    return "".join(
        f'<rect x="{x + c * px:.1f}" y="{y + r * px:.1f}" width="{px}" height="{px}" fill="{"#00FF41" if ch == "g" else "#050505"}"/>'
        for r, row in enumerate(rows) for c, ch in enumerate(row) if ch != "."
    )


def _mono_w(text: str, size: float) -> float:
    """Rendered width estimate in a monospace font: Latin 0.6em, CJK ~1em, combining marks 0."""
    return sum(0 if unicodedata.category(ch) == "Mn" else size if is_wide(ch) else size * 0.6 for ch in text)


def _desc(tx: dict, stats: UserStats) -> str:
    return tx["desc"].format(name=stats.display_name, commits=stats.total_commits, stars=stats.total_stars)


def _telemetry_row(label: str, value: str, status: str, idle: bool, y: float) -> str:
    """One `▸ LABEL ...... value [STATUS]` line; widths measured with text_units (CJK = 2)."""
    label = fit(label, 18)
    leader_x1 = 40 + _mono_w(f"▸ {label}", 13) + 6
    leader_x2 = 262 - _mono_w(value, 13)
    leader = (
        f'<line x1="{leader_x1:.1f}" y1="{y - 4}" x2="{leader_x2:.1f}" y2="{y - 4}" '
        f'stroke="{DARK}" stroke-width="2" stroke-dasharray="2 4"/>'
        if leader_x2 > leader_x1 + 8 else ""
    )
    return (
        f'<text x="40" y="{y}" class="m g" font-size="13">▸ {esc(label)}</text>{leader}'
        f'<text x="270" y="{y}" text-anchor="end" class="m lt" font-size="13" font-weight="700">{esc(value)}</text>'
        f'<text x="282" y="{y}" class="m {"mid" if idle else "g"}" font-size="12">{esc(fit(status, 15))}</text>'
    )


def _badge(text: str, right: int, y: int) -> str:
    text = truncate(text, 8)
    width = max(56, len(text) * 15 + 28)
    x = right - width
    return (
        f'<polygon points="{pixel_frame(x, y, width, 44, 4)}" fill="{GREEN}"/>'
        f'<text x="{x + width / 2}" y="{y + 30}" text-anchor="middle" class="m" font-size="22" '
        f'font-weight="700" fill="{BG}">{esc(text)}</text>'
    )



def _identity(tx: dict, stats: UserStats, text_x: float, w: float, y: float, sub_cls: str) -> str:
    """Prompt line with the full @login and the line under it with the full name: both shrink to fit, never cut.
    Location and company give way first."""
    room = w - 150 - text_x  # up to the UFO
    header = f"> {tx['sys_user']} // @{stats.username}"
    size = min(18.0, 18 * (room - 16) / _mono_w(header, 18))
    out = (f'<text x="{text_x}" y="{y}" class="m g" font-size="{size:.1f}" font-weight="700">{esc(header)}</text>'
           f'<rect class="blink" x="{text_x + _mono_w(header, size) + 4:.1f}" y="{y - 14}" width="10" height="17" fill="{GREEN}"/>')
    bits = [name_of(stats)] + [p for p in (stats.location, stats.company) if p]
    while len(bits) > 1 and _mono_w(" · ".join(bits), 13) > room:
        bits.pop()
    sub = " · ".join(bits)
    return out + f'<text x="{text_x}" y="{y + 22}" class="m {sub_cls}"{fit_name(sub, room, 13, mono=True)}>{esc(sub)}</text>'

class Matrix8BitTheme(Theme):
    id = "matrix_8bit"
    name = "Matrix BK"
    # light mode: the mid green is used for secondary text, keep it a readable dark green
    light_overrides = {"#00FF41": "#11852F", "#008F11": "#1F6E2B", "#0A6B1E": "#2E8A3E"}
    group = "games"
    description = "Terminal retro verde com chuva de 0/1, moldura pixelada e assinatura BK."

    layouts = ("compact", "full")

    width = 800
    height = 440
    full_height = 880

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        if opts.layout == "full":
            return self._render_full(stats, opts)
        return self._render_compact(stats, opts)

    def _render_compact(self, stats: UserStats, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = self.width, self.height
        parts = [_frame(w, h), _space(stats.username, w, h), _rain(stats.username, w, h)]

        # Header -------------------------------------------------------------
        text_x = 40
        if opts.show("avatar") and stats.avatar_b64:
            parts.append(
                '<filter id="phos"><feColorMatrix type="matrix" values="0 0 0 0 0  0.3 0.6 0.1 0 0  '
                '0 0 0 0 0  0 0 0 1 0"/></filter>'
                '<clipPath id="av"><rect x="40" y="30" width="52" height="52"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="40" y="30" width="52" height="52" clip-path="url(#av)" '
                'filter="url(#phos)" preserveAspectRatio="xMidYMid slice"/>'
                f'<rect x="40" y="30" width="52" height="52" fill="none" stroke="{GREEN}" stroke-width="2"/>'
            )
            text_x = 108
        parts.append(_identity(tx, stats, text_x, w, 54, "mid"))
        parts.append(_ufo(opts.custom_title or "BK", w - 44, 28, px=4.5, beam=30))
        parts.append(f'<line x1="40" y1="96" x2="{w - 40}" y2="96" stroke="{DARK}" stroke-width="2" stroke-dasharray="6 4"/>')

        # Left column: boot telemetry ------------------------------------------
        ok, idle = (tx["st_ok"], False), (tx["st_idle"], True)
        rows = [
            ("age", tx["uptime"], tx["years"].format(n=stats.account_age_years), (tx["st_online"], False)),
            ("commits", tx["commits"], fmt_int(stats.total_commits), ok),
            ("prs", tx["prs"], fmt_int(stats.total_prs), ok),
            ("issues", tx["issues"], fmt_int(stats.total_issues), ok),
            ("stars", tx["stars"], fmt_int(stats.total_stars), ok),
            ("repos", tx["repos"], fmt_int(stats.public_repos), ok),
            ("followers", tx["followers"], fmt_int(stats.followers), ok),
            ("streak", tx["streak"], tx["days"].format(n=stats.streak_days), ok if stats.streak_days else idle),
        ]
        rows = [r for r in rows if opts.show(r[0])]
        parts.append(f'<text x="40" y="124" class="m lt" font-size="13" font-weight="700">{esc(tx["h_boot"])}</text>')
        for i, (_, label, value, (status, is_idle)) in enumerate(rows):
            y = 150 + i * 26
            parts.append(
                f'<g class="boot" style="animation-delay:{0.15 + i * 0.12:.2f}s">'
                + _telemetry_row(label, value, status, is_idle, y)
                + "</g>"
            )

        # Right column: language modules + top repos ---------------------------
        x0, x1 = 400, w - 40
        y = 124
        if opts.show("languages"):
            parts.append(f'<text x="{x0}" y="{y}" class="m lt" font-size="13" font-weight="700">{esc(tx["h_lang"])}</text>')
            y += 26
            if not stats.languages:
                parts.append(f'<text x="{x0}" y="{y}" class="m mid" font-size="12">{esc(fit(tx["no_modules"], 48))}</text>')
                y += 26
            count, gap = 22, 3
            seg_w = (x1 - x0 - gap * (count - 1)) / count
            for li, lang in enumerate(stats.languages[:5]):
                parts.append(
                    f'<text x="{x0}" y="{y}" class="m g" font-size="12">{esc(truncate(lang.name, 22).upper())}</text>'
                    f'<text x="{x1}" y="{y}" text-anchor="end" class="m lt" font-size="12">{lang.percentage:.1f}%</text>'
                )
                filled = segments(lang.percentage, count)
                for s in range(count):
                    sx = x0 + s * (seg_w + gap)
                    if s < filled:
                        parts.append(
                            f'<rect class="seg" style="animation-delay:{0.3 + li * 0.15 + s * 0.04:.2f}s" '
                            f'x="{sx:.1f}" y="{y + 6}" width="{seg_w:.1f}" height="9" fill="{GREEN}"/>'
                        )
                    else:
                        parts.append(f'<rect x="{sx:.1f}" y="{y + 6}" width="{seg_w:.1f}" height="9" fill="{DARK}"/>')
                y += 31
            y += 8
        if opts.show("top_repos") and stats.top_repos:
            parts.append(f'<text x="{x0}" y="{y}" class="m lt" font-size="13" font-weight="700">{esc(tx["h_repos"])}</text>')
            for i, repo in enumerate(stats.top_repos[:3]):
                ry = y + 22 + i * 20
                parts.append(
                    f'<text x="{x0}" y="{ry}" class="m g" font-size="12">'
                    f'<tspan class="lt">★{esc(fmt_compact(repo.stars)).rjust(5)}</tspan>  {esc(truncate(repo.name, 30))}</text>'
                )

        # Footer -------------------------------------------------------------
        footer = f"root@github:~$ ./render --user=@{truncate(stats.username, 20)} --theme={self.id}"
        parts.append(
            _alien(40, h - 45)
            + f'<text x="58" y="{h - 34}" class="m mid" font-size="11">{esc(footer)}</text>'
            f'<rect class="blink" x="{58 + len(footer) * 6.6 + 4}" y="{h - 43}" width="7" height="11" fill="{MID}"/>'
            f'<text x="{w - 40}" y="{h - 34}" text-anchor="end" class="m mid" font-size="11">'
            f'{esc(tx["src"])}:{"GRAPHQL.V4" if stats.source == "graphql" else esc(stats.source.upper())}</text>'
        )
        return svg_document(w, h, "".join(parts), style=STYLE, title=tx["title"].format(user=stats.username),
                            desc=_desc(tx, stats))

    # ------------------------------------------------------------------ full

    def _full_header(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        w = self.width
        out = []
        text_x = 40
        if opts.show("avatar") and stats.avatar_b64:
            out.append(
                '<filter id="phos"><feColorMatrix type="matrix" values="0 0 0 0 0  0.3 0.6 0.1 0 0  '
                '0 0 0 0 0  0 0 0 1 0"/></filter>'
                '<pattern id="scan" width="3" height="3" patternUnits="userSpaceOnUse">'
                '<rect width="3" height="1" fill="#000" fill-opacity=".45"/></pattern>'
                '<clipPath id="av"><rect x="40" y="30" width="70" height="70"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="40" y="30" width="70" height="70" clip-path="url(#av)" '
                'filter="url(#phos)" preserveAspectRatio="xMidYMid slice"/>'
                '<rect x="40" y="30" width="70" height="70" fill="url(#scan)"/>'
                f'<rect x="40" y="30" width="70" height="70" fill="none" stroke="{GREEN}" stroke-width="2"/>'
            )
            text_x = 126
        out.append(_identity(tx, stats, text_x, w, 52, "lt"))
        if stats.bio:
            out.append(f'<text x="{text_x}" y="94" class="m mid" font-size="12"># {esc(truncate(stats.bio, 66))}</text>')
        out.append(_ufo(opts.custom_title or "BK", w - 44, 28, px=5, beam=44))
        out.append(
            f'<text x="{w - 136}" y="94" text-anchor="end" class="m mid" font-size="11">'
            f'TTY0 · {"GRAPHQL.V4" if stats.source == "graphql" else esc(stats.source.upper())}</text>'
            f'<line x1="40" y1="114" x2="{w - 40}" y2="114" stroke="{DARK}" stroke-width="2" stroke-dasharray="6 4"/>'
        )
        return "".join(out)

    def _full_telemetry(self, stats: UserStats, opts: RenderOptions, y0: float, tx: dict) -> str:
        ok, idle = (tx["st_ok"], False), (tx["st_idle"], True)
        best = (tx["st_best"], False) if stats.longest_streak_days else idle
        rows = [
            ("age", tx["uptime"], tx["years"].format(n=stats.account_age_years), (tx["st_online"], False)),
            ("commits", tx["commits"], fmt_int(stats.total_commits), ok),
            ("prs", tx["prs"], fmt_int(stats.total_prs), ok),
            ("issues", tx["issues"], fmt_int(stats.total_issues), ok),
            ("stars", tx["stars"], fmt_int(stats.total_stars), ok),
            ("forks", tx["forks"], fmt_int(stats.total_forks), ok),
            ("repos", tx["repos"], fmt_int(stats.public_repos), ok),
            ("followers", tx["followers"], fmt_int(stats.followers), ok),
            ("streak", tx["streak"], tx["days"].format(n=stats.streak_days), ok if stats.streak_days else idle),
            ("streak", tx["max_streak"], tx["days"].format(n=stats.longest_streak_days), best),
        ]
        rows = [r for r in rows if opts.show(r[0])]
        out = [f'<text x="40" y="{y0}" class="m lt" font-size="13" font-weight="700">{esc(tx["h_boot"])}</text>']
        if not rows:
            out.append(f'<text x="40" y="{y0 + 26}" class="m mid" font-size="12">{esc(fit(tx["muted"], 44))}</text>')
        for i, (_, label, value, (status, is_idle)) in enumerate(rows):
            y = y0 + 26 + i * 22
            out.append(
                f'<g class="boot" style="animation-delay:{0.15 + i * 0.1:.2f}s">'
                + _telemetry_row(label, value, status, is_idle, y)
                + "</g>"
            )
        return "".join(out)

    def _full_languages(self, stats: UserStats, x0: float, x1: float, y: float, tx: dict) -> str:
        out = [f'<text x="{x0}" y="{y}" class="m lt" font-size="13" font-weight="700">{esc(tx["h_lang"])}</text>']
        y += 26
        if not stats.languages:
            out.append(f'<text x="{x0}" y="{y}" class="m mid" font-size="12">{esc(fit(tx["no_modules"], 48))}</text>'
                       f'<text x="{x0}" y="{y + 20}" class="m mid" font-size="12">$ git push something --force-with-love</text>')
            return "".join(out)
        count, gap = 24, 3
        seg_w = (x1 - x0 - gap * (count - 1)) / count
        for li, lang in enumerate(stats.languages[:5]):
            out.append(
                f'<text x="{x0}" y="{y}" class="m g" font-size="12">{esc(truncate(lang.name, 22).upper())}</text>'
                f'<text x="{x1}" y="{y}" text-anchor="end" class="m lt" font-size="12">{lang.percentage:.1f}%</text>'
            )
            filled = segments(lang.percentage, count)
            for s in range(count):
                sx = x0 + s * (seg_w + gap)
                if s < filled:
                    out.append(
                        f'<rect class="seg" style="animation-delay:{0.3 + li * 0.15 + s * 0.04:.2f}s" '
                        f'x="{sx:.1f}" y="{y + 6}" width="{seg_w:.1f}" height="9" fill="{GREEN}"/>'
                    )
                else:
                    out.append(f'<rect x="{sx:.1f}" y="{y + 6}" width="{seg_w:.1f}" height="9" fill="{DARK}"/>')
            y += 31
        total = stats.total_code_bytes
        out.append(
            f'<text x="{x0}" y="{y + 6}" class="m mid" font-size="12">{esc(tx["mod_loaded"])}'
            f'<tspan class="lt">{len(stats.languages[:5])}</tspan> · {esc(tx["size"])}<tspan class="lt">{esc(fmt_compact(total))}B</tspan></text>'
        )
        return "".join(out)

    def _full_repos(self, stats: UserStats, y0: float, tx: dict) -> str:
        w = self.width
        x0, x1 = 40, w - 40
        cmd = "ls -lS ~/repos --sort=stars | head -10"
        out = [
            f'<text x="{x0}" y="{y0}" class="m g" font-size="13" font-weight="700">root@github:~$ '
            f'<tspan class="lt">{cmd}</tspan></text>',
        ]
        repos = stats.top_repos[:10]
        if not repos:
            out.append(
                f'<text x="{x0}" y="{y0 + 30}" class="m mid" font-size="13">{esc(tx["total0"])}</text>'
                f'<text x="{x0}" y="{y0 + 54}" class="m g" font-size="13">{esc(fit(tx["no_repos"], 90))}</text>'
            )
            return "".join(out)
        hy = y0 + 22
        cols = (
            f'<rect x="{x0 - 4}" y="{hy - 13}" width="{x1 - x0 + 8}" height="18" fill="{DARK}"/>'
            f'<text x="{x0}" y="{hy}" class="m lt" font-size="11" font-weight="700">'
            f'<tspan x="{x0}">PID</tspan><tspan x="{x0 + 34}">{esc(fit(tx["col_perms"], 12))}</tspan></text>'
            f'<text x="{x0 + 196}" y="{hy}" text-anchor="end" class="m lt" font-size="11" font-weight="700">{esc(fit(tx["col_stars"], 9))}</text>'
            f'<text x="{x0 + 246}" y="{hy}" text-anchor="end" class="m lt" font-size="11" font-weight="700">{esc(fit(tx["col_forks"], 7))}</text>'
            f'<text x="{x0 + 262}" y="{hy}" class="m lt" font-size="11" font-weight="700">{esc(fit(tx["col_load"], 12))}</text>'
            f'<text x="{x0 + 352}" y="{hy}" class="m lt" font-size="11" font-weight="700">{esc(fit(tx["col_lang"], 12))}</text>'
            f'<text x="{x0 + 446}" y="{hy}" class="m lt" font-size="11" font-weight="700">{esc(fit(tx["col_name"], 12))}</text>'
        )
        out.append(cols)
        top_score = repos[0].stars + repos[0].forks
        for i, repo in enumerate(repos):
            y = hy + 22 + i * 21
            first = i == 0
            text_cls = "" if first else "g"
            fill = f' fill="{BG}"' if first else ""
            row = []
            if first:
                row.append(f'<rect x="{x0 - 4}" y="{y - 14}" width="{x1 - x0 + 8}" height="19" fill="{GREEN}"/>')
            name = truncate(repo.name, 26)
            desc_room = 38 - len(name) - 4
            desc = truncate(repo.description, desc_room) if repo.description and desc_room >= 6 else ""
            lang = truncate(repo.primary_language, 11) if repo.primary_language else "-"
            row.append(
                f'<text x="{x0}" y="{y}" class="m {text_cls}" font-size="12"{fill}>'
                f'<tspan x="{x0}" font-weight="700">{i + 1:02d}</tspan>'
                f'<tspan x="{x0 + 34}" class="{"" if first else "mid"}">drwxr-xr-x</tspan></text>'
                f'<text x="{x0 + 196}" y="{y}" text-anchor="end" class="m {"" if first else "lt"}" font-size="12" font-weight="700"{fill}>'
                f'{esc(fmt_compact(repo.stars))}</text>'
                f'<text x="{x0 + 246}" y="{y}" text-anchor="end" class="m {text_cls}" font-size="12"{fill}>{esc(fmt_compact(repo.forks))}</text>'
            )
            # `top`-style load meter: log share of the #1 repo
            filled = max(1, round(10 * log_score(repo.stars + repo.forks, max(top_score, 1))))
            for s in range(10):
                color = (BG if s < filled else "#0A6B1E") if first else (GREEN if s < filled else DARK)
                seg = f' class="seg" style="animation-delay:{0.5 + i * 0.08 + s * 0.04:.2f}s"' if s < filled else ""
                row.append(f'<rect{seg} x="{x0 + 262 + s * 8}" y="{y - 9}" width="6" height="10" fill="{color}"/>')
            row.append(
                f'<text x="{x0 + 352}" y="{y}" class="m {"" if first else "mid"}" font-size="12"{fill}>{esc(lang)}</text>'
                f'<text x="{x0 + 446}" y="{y}" class="m {"" if first else "lt"}" font-size="12" font-weight="700"{fill}>'
                f'{esc(name)}'
                + (f'<tspan font-weight="400" class="{"" if first else "mid"}">  # {esc(desc)}</tspan>' if desc else "")
                + "</text>"
            )
            out.append(f'<g class="boot" style="animation-delay:{0.6 + i * 0.08:.2f}s">{"".join(row)}</g>')
        if len(repos) < 10:
            out.append(
                f'<text x="{x0}" y="{hy + 22 + len(repos) * 21}" class="m mid" font-size="12">'
                f'{esc(tx["eof_one"] if len(repos) == 1 else tx["eof"].format(n=len(repos)))}</text>'
            )
        return "".join(out)

    def _full_activity(self, stats: UserStats, opts: RenderOptions, y0: float, tx: dict) -> str:
        w, lang = self.width, opts.lang
        out = [
            f'<line x1="40" y1="{y0 - 24}" x2="{w - 40}" y2="{y0 - 24}" stroke="{DARK}" stroke-width="2" stroke-dasharray="6 4"/>',
            f'<text x="40" y="{y0}" class="m lt" font-size="13" font-weight="700">{esc(fit(tx["h_activity"], 30))}</text>',
        ]
        # heatmap ------------------------------------------------------------------
        gx, gy, cell, gap = 62, y0 + 14, 12, 3
        for d in (0, 2, 4, 6):
            out.append(f'<text x="40" y="{gy + d * (cell + gap) + 10}" class="m mid" font-size="10">'
                       f'{esc(fit(weekday_name(d, lang), 4))}</text>')
        activity = stats.recent_activity
        heat = ("#0B1F0B", DARK, MID, "#00C832", GREEN)
        if not any(activity):
            for col in range(12):
                for row in range(7):
                    out.append(f'<rect x="{gx + col * (cell + gap)}" y="{gy + row * (cell + gap)}" width="{cell}" height="{cell}" fill="{heat[0]}"/>')
            box = max(80, text_units(tx["no_signal"]) * 6.6 + 16)
            out.append(f'<rect x="{gx + 90 - box / 2:.1f}" y="{gy + 44}" width="{box:.1f}" height="20" fill="{BG}" stroke="{DARK}"/>'
                       f'<text x="{gx + 90}" y="{gy + 58}" text-anchor="middle" class="m g" font-size="11">{esc(tx["no_signal"])}</text>')
        else:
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
                if col > 12:
                    continue
                level = 0 if count == 0 else min(4, 1 + int(3 * count / peak))
                out.append(
                    f'<rect x="{gx + col * (cell + gap)}" y="{gy + day.weekday() * (cell + gap)}" '
                    f'width="{cell}" height="{cell}" fill="{heat[level]}"/>'
                )

        # key stats ----------------------------------------------------------------
        sx = 286
        active = sum(1 for d in activity if d > 0)
        days = len(activity)
        totals = stats.weekday_totals if len(stats.weekday_totals) == 7 else [0] * 7
        peak_day = weekday_name(max(range(7), key=lambda d: totals[d]), lang).upper() if any(totals) else "---"
        facts = [
            (tx["contrib"], fmt_int(stats.contributions_last_year)),
            (tx["active_days"], f"{active}/{days}" if days else "0"),
            (tx["avg"], f"{sum(activity) / days:.1f}" if days else "0.0"),
            (tx["peak"], peak_day),
        ]
        for i, (label, value) in enumerate(facts):
            y = y0 + 26 + i * 24
            out.append(
                f'<text x="{sx}" y="{y}" class="m g" font-size="12">{esc(fit(label, 13))}</text>'
                f'<text x="{sx + 150}" y="{y}" text-anchor="end" class="m lt" font-size="13" font-weight="700">{esc(value)}</text>'
            )
        ly = y0 + 26 + 4 * 24
        out.append(f'<text x="{sx}" y="{ly}" class="m mid" font-size="10">{esc(fit(tx["less"], 6))}</text>')
        out.extend(f'<rect x="{sx + 36 + k * 15}" y="{ly - 9}" width="11" height="11" fill="{heat[k]}"/>' for k in range(5))
        out.append(f'<text x="{sx + 150}" y="{ly}" text-anchor="end" class="m mid" font-size="10">{esc(fit(tx["more"], 6))}</text>')

        # weekday histogram ----------------------------------------------------------
        hx, x1 = 480, w - 40
        out.append(f'<text x="{hx}" y="{y0}" class="m lt" font-size="13" font-weight="700">{esc(fit(tx["h_cron"], 35))}</text>')
        top = max(totals) if any(totals) else 0
        col_w = (x1 - hx) / 7
        seg_h, seg_gap, count = 7, 3, 8
        base_y = y0 + 16 + count * (seg_h + seg_gap)
        for d in range(7):
            bx = hx + d * col_w + 6
            bw = col_w - 12
            filled = segments(100 * totals[d] / top, count) if top else 0
            is_peak = top and totals[d] == top
            for s in range(count):
                sy = base_y - (s + 1) * (seg_h + seg_gap) + seg_gap
                color = (LIGHT if is_peak else GREEN) if s < filled else DARK
                cls = f' class="seg" style="animation-delay:{0.9 + d * 0.06 + s * 0.05:.2f}s"' if s < filled else ""
                out.append(f'<rect{cls} x="{bx:.1f}" y="{sy}" width="{bw:.1f}" height="{seg_h}" fill="{color}"/>')
            out.append(
                f'<text x="{bx + bw / 2:.1f}" y="{base_y + 16}" text-anchor="middle" class="m {"lt" if is_peak else "mid"}" '
                f'font-size="11" font-weight="{"700" if is_peak else "400"}">{esc(fit(weekday_name(d, lang), 4))}</text>'
            )
        return "".join(out)

    def _render_full(self, stats: UserStats, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = self.width, self.full_height
        parts = [_frame(w, h), _space(stats.username, w, h), _rain(stats.username, w, h), self._full_header(stats, opts, tx)]
        parts.append(self._full_telemetry(stats, opts, 142, tx))
        if opts.show("languages"):
            parts.append(self._full_languages(stats, 400, w - 40, 142, tx))
        if opts.show("top_repos"):
            parts.append(f'<line x1="40" y1="388" x2="{w - 40}" y2="388" stroke="{DARK}" stroke-width="2" stroke-dasharray="6 4"/>')
            parts.append(self._full_repos(stats, 416, tx))
        if opts.show("activity"):
            parts.append(self._full_activity(stats, opts, 690, tx))

        footer = f"root@github:~$ ./render --user=@{truncate(stats.username, 20)} --theme={self.id} --full"
        parts.append(
            _alien(40, h - 45)
            + f'<text x="58" y="{h - 34}" class="m mid" font-size="11">{esc(footer)}</text>'
            f'<rect class="blink" x="{58 + len(footer) * 6.6 + 4}" y="{h - 43}" width="7" height="11" fill="{MID}"/>'
            f'<text x="{w - 40}" y="{h - 34}" text-anchor="end" class="m mid" font-size="11">'
            f'{esc(tx["top"].format(n=min(10, len(stats.top_repos))))} · {esc(tx["exit"])}</text>'
        )
        return svg_document(w, h, "".join(parts), style=STYLE, title=tx["title"].format(user=stats.username),
                            desc=_desc(tx, stats) + tx["desc_top"].format(n=min(10, len(stats.top_repos))))

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = self.width, 200
        prefix = f"> {tx['err']}: "
        body = (
            _frame(w, h)
            + _rain(title, w, h)
            + f'<text x="40" y="80" class="m g" font-size="26" font-weight="700">{esc(fit(title, 40))}</text>'
            + f'<text x="40" y="118" class="m lt" font-size="14">{esc(prefix + fit(detail, 84 - text_units(prefix)))}</text>'
            + f'<rect class="blink" x="40" y="138" width="10" height="17" fill="{GREEN}"/>'
            + _ufo(opts.custom_title or "BK", w - 40, 22, px=4, beam=36)
        )
        return svg_document(w, h, body, style=STYLE, title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = 560, 64
        text = tx["visitor"] + fit(label, max(8, 57 - text_units(tx["visitor"])))
        body = (
            f'<rect width="{w}" height="{h}" fill="{BG}"/>'
            f'<polygon points="{pixel_frame(4, 4, w - 8, h - 8, 4)}" fill="none" stroke="{GREEN}" stroke-width="2"/>'
            f'<rect class="blink" x="22" y="26" width="12" height="12" fill="{GREEN}"/>'
            f'<text x="46" y="37" class="m g" font-size="14" font-weight="700">{esc(text)}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=text)
