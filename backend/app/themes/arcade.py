from datetime import date, timedelta

from ..i18n import fit, pick, text_units, weekday_name
from ..models import UserStats
from .base import fit_name, name_of, name_width  # never cut the owner's name or login
from .base import MONO, RenderOptions, Theme, esc, fmt_compact, fmt_int, log_score, svg_document, truncate

BG = "#0B0E2D"
YELLOW = "#FFD700"
RED = "#FF3366"
CYAN = "#00E5FF"
WHITE = "#F8FAFC"
ORANGE = "#FF9F43"
DIM = "#6B7AB8"
TRACK = "#1B2155"

TEXT = {
    "en": {
        "ranks": ("1ST", "2ND", "3RD", "4TH", "5TH", "6TH", "7TH", "8TH", "9TH", "10TH"),
        "insert_coin": "INSERT COIN", "high_scores": "HIGH SCORES", "credits": "CREDITS {n:02d}",
        "combo": "COMBO x{n}", "score": "SCORE",
        "stage_select": "STAGE SELECT", "no_stages": "NO STAGES",
        "col_rank": "RANK", "col_name": "NAME", "col_score": "SCORE",
        "no_entries": "NO ENTRIES", "no_entries_full": "NO ENTRIES · BE THE FIRST!",
        "strip": {"commits": "COMMITS", "prs": "PR", "prs_full": "PULL REQS", "issues": "ISSUES",
                  "stars": "STARS", "forks": "FORKS", "followers": "FANS"},
        "best_combo": "BEST COMBO", "peak": "PEAK", "year": "YEAR", "pts": "PTS", "lv": "LV", "grade": "RANK",
        "stage_map": "STAGE MAP // {n} WEEKS", "no_map": "NO MAP DATA", "cleared": "CLEARED", "days": "DAYS",
        "achievements": "ACHIEVEMENTS", "unlocked": "{u}/{n} UNLOCKED", "locked": "LOCKED",
        "badges": {
            "POLYGLOT": ("POLYGLOT", "5+ LANGS"), "COMBO 30": ("COMBO 30", "30D STREAK"),
            "STAR HUNTER": ("STAR HUNTER", "100+ STARS"), "VETERAN": ("VETERAN", "5+ YEARS"),
            "PR MACHINE": ("PR MACHINE", "100+ PRS"), "WEEKEND": ("WEEKEND", "25% SAT+SUN"),
            "MARATHON": ("MARATHON", "1K/YEAR"), "INFLUENCER": ("INFLUENCER", "100+ FANS"),
        },
        "press_start": "PRESS START",
        "title": "GitHub stats of @{user}",
        "desc": "Score {score}: {commits} commits, {stars} stars",
        "desc_full": "Score {score}: top {n} repositories, {stars} stars",
        "game_over": "GAME OVER", "continue": "CONTINUE? 9",
        "visitor": "PLAYER 2 FROM {place}", "joined": "JOINED!",
    },
    "pt": {
        "ranks": ("1º", "2º", "3º", "4º", "5º", "6º", "7º", "8º", "9º", "10º"),
        "insert_coin": "INSIRA FICHA", "high_scores": "RECORDES", "credits": "CRÉDITOS {n:02d}",
        "combo": "COMBO x{n}", "score": "PONTOS",
        "stage_select": "SELEÇÃO DE FASE", "no_stages": "SEM FASES",
        "col_rank": "POS", "col_name": "NOME", "col_score": "PONTOS",
        "no_entries": "SEM RECORDES", "no_entries_full": "SEM RECORDES · SEJA O PRIMEIRO!",
        "strip": {"commits": "COMMITS", "prs": "PRS", "prs_full": "PULL REQS", "issues": "ISSUES",
                  "stars": "ESTRELAS", "forks": "FORKS", "followers": "FÃS"},
        "best_combo": "MELHOR COMBO", "peak": "PICO", "year": "ANO", "pts": "PTS", "lv": "NV", "grade": "NOTA",
        "stage_map": "MAPA // {n} SEMANAS", "no_map": "SEM DADOS DO MAPA", "cleared": "VENCIDOS", "days": "DIAS",
        "achievements": "CONQUISTAS", "unlocked": "{u}/{n} DESBLOQUEADAS", "locked": "BLOQUEADA",
        "badges": {
            "POLYGLOT": ("POLIGLOTA", "5+ LINGS"), "COMBO 30": ("COMBO 30", "30D SEGUIDOS"),
            "STAR HUNTER": ("ASTRÔNOMO", "100+ ESTRELAS"), "VETERAN": ("VETERANO", "5+ ANOS"),
            "PR MACHINE": ("PR TURBO", "100+ PRS"), "WEEKEND": ("FIM DE SEMANA", "25% SÁB+DOM"),
            "MARATHON": ("MARATONA", "1K/ANO"), "INFLUENCER": ("INFLUENCER", "100+ FÃS"),
        },
        "press_start": "APERTE START",
        "title": "Estatísticas do GitHub de @{user}",
        "desc": "Pontos {score}: {commits} commits, {stars} estrelas",
        "desc_full": "Pontos {score}: top {n} repositórios, {stars} estrelas",
        "game_over": "FIM DE JOGO", "continue": "CONTINUAR? 9",
        "visitor": "JOGADOR 2 DE {place}", "joined": "ENTROU!",
    },
    "hi": {
        "ranks": ("#1", "#2", "#3", "#4", "#5", "#6", "#7", "#8", "#9", "#10"),
        "insert_coin": "सिक्का डालें", "high_scores": "हाई स्कोर", "credits": "क्रेडिट {n:02d}",
        "combo": "कॉम्बो x{n}", "score": "स्कोर",
        "stage_select": "स्टेज चुनें", "no_stages": "कोई स्टेज नहीं",
        "col_rank": "रैंक", "col_name": "नाम", "col_score": "स्कोर",
        "no_entries": "कोई रिकॉर्ड नहीं", "no_entries_full": "कोई रिकॉर्ड नहीं · पहले बनें!",
        "strip": {"commits": "कमिट", "prs": "PR", "prs_full": "पुल रिक्वेस्ट", "issues": "इश्यू",
                  "stars": "स्टार", "forks": "फ़ोर्क", "followers": "फ़ैन"},
        "best_combo": "बेस्ट कॉम्बो", "peak": "शिखर", "year": "साल", "pts": "अंक", "lv": "LV", "grade": "रैंक",
        "stage_map": "स्टेज मैप // {n} सप्ताह", "no_map": "मैप डेटा नहीं", "cleared": "पूरे", "days": "दिन",
        "achievements": "उपलब्धियाँ", "unlocked": "{u}/{n} अनलॉक", "locked": "लॉक",
        "badges": {
            "POLYGLOT": ("बहुभाषी", "5+ भाषाएँ"), "COMBO 30": ("कॉम्बो 30", "30 दिन लगातार"),
            "STAR HUNTER": ("तारा शिकारी", "100+ स्टार"), "VETERAN": ("दिग्गज", "5+ साल"),
            "PR MACHINE": ("PR मशीन", "100+ PR"), "WEEKEND": ("वीकेंड योद्धा", "25% शनि+रवि"),
            "MARATHON": ("मैराथन", "1K/साल"), "INFLUENCER": ("इन्फ्लुएंसर", "100+ फ़ैन"),
        },
        "press_start": "स्टार्ट दबाएँ",
        "title": "@{user} के GitHub आँकड़े",
        "desc": "स्कोर {score}: {commits} कमिट, {stars} स्टार",
        "desc_full": "स्कोर {score}: शीर्ष {n} रिपॉज़िटरी, {stars} स्टार",
        "game_over": "गेम ओवर", "continue": "जारी रखें? 9",
        "visitor": "{place} से प्लेयर 2", "joined": "जुड़ गया!",
    },
    "zh": {
        "ranks": ("第1", "第2", "第3", "第4", "第5", "第6", "第7", "第8", "第9", "第10"),
        "insert_coin": "请投币", "high_scores": "最高分", "credits": "币数 {n:02d}",
        "combo": "连击 x{n}", "score": "得分",
        "stage_select": "选择关卡", "no_stages": "无关卡",
        "col_rank": "名次", "col_name": "名称", "col_score": "得分",
        "no_entries": "暂无记录", "no_entries_full": "暂无记录 · 来抢第一！",
        "strip": {"commits": "提交", "prs": "PR", "prs_full": "拉取请求", "issues": "议题",
                  "stars": "星标", "forks": "复刻", "followers": "粉丝"},
        "best_combo": "最高连击", "peak": "高峰", "year": "年度", "pts": "分", "lv": "等级", "grade": "评级",
        "stage_map": "关卡地图 // {n} 周", "no_map": "无地图数据", "cleared": "通关", "days": "天",
        "achievements": "成就", "unlocked": "已解锁 {u}/{n}", "locked": "未解锁",
        "badges": {
            "POLYGLOT": ("多语达人", "5+ 种语言"), "COMBO 30": ("30 连击", "连续 30 天"),
            "STAR HUNTER": ("摘星者", "100+ 星标"), "VETERAN": ("老兵", "5 年以上"),
            "PR MACHINE": ("PR 机器", "100+ PR"), "WEEKEND": ("周末战士", "周末占 25%"),
            "MARATHON": ("马拉松", "年 1K"), "INFLUENCER": ("人气王", "100+ 粉丝"),
        },
        "press_start": "按下开始键",
        "title": "@{user} 的 GitHub 统计",
        "desc": "得分 {score}：{commits} 次提交，{stars} 星标",
        "desc_full": "得分 {score}：前 {n} 个仓库，{stars} 星标",
        "game_over": "游戏结束", "continue": "继续？9",
        "visitor": "来自{place}的 2P", "joined": "加入！",
    },
    "ja": {
        "ranks": ("1位", "2位", "3位", "4位", "5位", "6位", "7位", "8位", "9位", "10位"),
        "insert_coin": "コインを入れてね", "high_scores": "ハイスコア", "credits": "クレジット {n:02d}",
        "combo": "コンボ x{n}", "score": "スコア",
        "stage_select": "ステージセレクト", "no_stages": "ステージなし",
        "col_rank": "順位", "col_name": "なまえ", "col_score": "スコア",
        "no_entries": "記録なし", "no_entries_full": "記録なし · 一番乗りを目指せ！",
        "strip": {"commits": "コミット", "prs": "PR", "prs_full": "プルリク", "issues": "イシュー",
                  "stars": "スター", "forks": "フォーク", "followers": "ファン"},
        "best_combo": "最大コンボ", "peak": "ピーク", "year": "年間", "pts": "点", "lv": "LV", "grade": "ランク",
        "stage_map": "ステージマップ // {n}週", "no_map": "マップデータなし", "cleared": "クリア", "days": "日",
        "achievements": "実績", "unlocked": "{u}/{n} 解除", "locked": "未解除",
        "badges": {
            "POLYGLOT": ("多言語使い", "5言語以上"), "COMBO 30": ("30コンボ", "30日連続"),
            "STAR HUNTER": ("星ハンター", "スター100+"), "VETERAN": ("ベテラン", "5年以上"),
            "PR MACHINE": ("PRマシン", "PR 100+"), "WEEKEND": ("週末戦士", "土日25%"),
            "MARATHON": ("マラソン", "年1K"), "INFLUENCER": ("人気者", "ファン100+"),
        },
        "press_start": "スタートを押してね",
        "title": "@{user} の GitHub 統計",
        "desc": "スコア {score}：{commits} コミット、{stars} スター",
        "desc_full": "スコア {score}：上位 {n} リポジトリ、{stars} スター",
        "game_over": "ゲームオーバー", "continue": "コンティニュー？9",
        "visitor": "{place}から 2P が乱入", "joined": "参戦！",
    },
    "de": {
        "ranks": ("1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9.", "10."),
        "insert_coin": "MÜNZE EINWERFEN", "high_scores": "BESTENLISTE", "credits": "KREDIT {n:02d}",
        "combo": "KOMBO x{n}", "score": "PUNKTE",
        "stage_select": "LEVELAUSWAHL", "no_stages": "KEINE LEVEL",
        "col_rank": "RANG", "col_name": "NAME", "col_score": "PUNKTE",
        "no_entries": "KEINE EINTRÄGE", "no_entries_full": "KEINE EINTRÄGE · SEI DER ERSTE!",
        "strip": {"commits": "COMMITS", "prs": "PRS", "prs_full": "PULL REQS", "issues": "ISSUES",
                  "stars": "STERNE", "forks": "FORKS", "followers": "FANS"},
        "best_combo": "BESTE KOMBO", "peak": "TOP-TAG", "year": "JAHR", "pts": "PKT", "lv": "LV", "grade": "RANG",
        "stage_map": "KARTE // {n} WOCHEN", "no_map": "KEINE KARTENDATEN", "cleared": "GESCHAFFT", "days": "TAGE",
        "achievements": "ERFOLGE", "unlocked": "{u}/{n} FREIGESCHALTET", "locked": "GESPERRT",
        "badges": {
            "POLYGLOT": ("POLYGLOTT", "5+ SPRACHEN"), "COMBO 30": ("KOMBO 30", "30 TAGE SERIE"),
            "STAR HUNTER": ("STERNJÄGER", "100+ STERNE"), "VETERAN": ("VETERAN", "5+ JAHRE"),
            "PR MACHINE": ("PR-MASCHINE", "100+ PRS"), "WEEKEND": ("WOCHENENDE", "25% SA+SO"),
            "MARATHON": ("MARATHON", "1K/JAHR"), "INFLUENCER": ("INFLUENCER", "100+ FANS"),
        },
        "press_start": "START DRÜCKEN",
        "title": "GitHub-Statistiken von @{user}",
        "desc": "Punkte {score}: {commits} Commits, {stars} Sterne",
        "desc_full": "Punkte {score}: Top {n} Repositories, {stars} Sterne",
        "game_over": "SPIEL VORBEI", "continue": "WEITER? 9",
        "visitor": "SPIELER 2 AUS {place}", "joined": "DABEI!",
    },
}
NO_SPACING = ("hi", "zh", "ja")  # letter-spacing breaks Devanagari conjuncts and looks wrong in CJK


def spacing(lang: str, value: float) -> str:
    return "" if lang in NO_SPACING else f' letter-spacing="{value:g}"'


def mono_px(text: str, size: float) -> float:
    """Approximate width of `text` in the monospace font (CJK glyphs count as two cells)."""
    return text_units(text) * 0.6 * size


def fit_px(text: str, max_px: float, size: float) -> str:
    return fit(text, max_px / (0.6 * size))


def fit_size(text: str, max_px: float, size: float, floor: float = 6.5) -> float:
    """Largest font size up to `size` at which `text` fits in `max_px` (shrinks long words in tiny tiles)."""
    width = mono_px(text, 1)
    return round(max(floor, min(size, max_px / width if width else size)), 1)

HEAT = (TRACK, "#1F4E79", "#00A3C4", CYAN, YELLOW)

STYLE = (
    f".m{{font-family:{MONO};font-weight:700}}"
    f".y{{fill:{YELLOW}}}.r{{fill:{RED}}}.c{{fill:{CYAN}}}.w{{fill:{WHITE}}}.dim{{fill:{DIM}}}"
    ".blink{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
    ".combo{transform-box:fill-box;transform-origin:center;animation:combo .9s ease-in-out infinite}"
    "@keyframes combo{50%{transform:scale(1.12)}}"
    ".coin{transform-box:fill-box;transform-origin:center;animation:spin 1.6s steps(4) infinite}"
    "@keyframes spin{25%{transform:scaleX(.6)}50%{transform:scaleX(.15)}75%{transform:scaleX(.6)}}"
    ".run{animation:run .6s ease-out both}@keyframes run{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
    ".row{animation:row .25s steps(1) both}@keyframes row{from{opacity:0}to{opacity:1}}"
    ".bob{animation:bob 1.2s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-6px)}}"
    ".cloud{animation:cloud 30s linear infinite alternate}@keyframes cloud{to{transform:translateX(60px)}}"
    ".flag{animation:flag 1.6s steps(2) infinite}@keyframes flag{50%{transform:translateY(-4px)}}"
    ".badge{animation:row .25s steps(1) both}"
    ".px{image-rendering:optimizeSpeed;image-rendering:crisp-edges;image-rendering:pixelated}"
)

DEFS = (
    "<defs>"
    '<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse">'
    '<rect width="4" height="2" fill="#000" fill-opacity=".22"/></pattern>'
    '<radialGradient id="crt" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/>'
    '<stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient>'
    '<pattern id="brick" width="24" height="16" patternUnits="userSpaceOnUse">'
    '<rect width="24" height="16" fill="#B4531B"/>'
    '<path d="M0 .5H24M0 8.5H24M.5 0V8M12.5 8V16" stroke="#5C2205" stroke-width="1.5"/>'
    '<rect x="2" y="2" width="8" height="2" fill="#E8915A"/><rect x="14" y="10" width="8" height="2" fill="#E8915A"/></pattern>'
    "</defs>"
)

# 8x8 pixel coin, drawn with rects (1 = gold, 2 = shade)
COIN = ["00111100", "01122110", "11211211", "11211211", "11211211", "11211211", "01122110", "00111100"]


def _coin(x: float, y: float, px: float) -> str:
    cells = []
    for row, line in enumerate(COIN):
        for col, cell in enumerate(line):
            if cell != "0":
                color = YELLOW if cell == "1" else "#B8860B"
                cells.append(f'<rect x="{x + col * px:g}" y="{y + row * px:g}" width="{px}" height="{px}" fill="{color}"/>')
    return f'<g class="coin">{"".join(cells)}</g>'


def _screen(width: int, height: int) -> str:
    return (
        f'<rect width="{width}" height="{height}" rx="16" fill="{BG}"/>'
        f'<rect x="6" y="6" width="{width - 12}" height="{height - 12}" rx="12" fill="none" stroke="{CYAN}" stroke-width="3"/>'
        f'<rect x="13" y="13" width="{width - 26}" height="{height - 26}" rx="8" fill="none" stroke="{RED}" stroke-opacity=".6"/>'
    )


def _overlay(width: int, height: int) -> str:
    return (f'<rect width="{width}" height="{height}" rx="16" fill="url(#scan)" pointer-events="none"/>'
            f'<rect width="{width}" height="{height}" rx="16" fill="url(#crt)" pointer-events="none"/>')


def _shadow_text(x: float, y: float, text: str, size: int, color: str, anchor: str = "start") -> str:
    return (f'<text x="{x + 3}" y="{y + 3}" text-anchor="{anchor}" class="m r" font-size="{size}">{esc(text)}</text>'
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="m" font-size="{size}" fill="{color}">{esc(text)}</text>')


def _portrait(stats: UserStats, x: float, y: float, size: float, label: str = "P1") -> str:
    """Pixel-art portrait: the 32px avatar scaled up without smoothing, in a player-select frame."""
    src = stats.avatar_small_b64 or stats.avatar_b64
    if not src:
        return ""
    return (
        f'<rect x="{x - 4}" y="{y - 4}" width="{size + 8}" height="{size + 8}" fill="{BG}" stroke="{CYAN}" stroke-width="3"/>'
        f'<image class="px" href="{esc(src)}" x="{x}" y="{y}" width="{size}" height="{size}" preserveAspectRatio="xMidYMid slice"/>'
        f'<rect x="{x}" y="{y}" width="{size}" height="{size}" fill="url(#scan)"/>'
        f'<rect x="{x - 4}" y="{y + size - 10}" width="24" height="14" fill="{RED}"/>'
        f'<text x="{x + 8}" y="{y + size + 1}" text-anchor="middle" class="m w" font-size="10">{label}</text>'
    )


def score_of(stats: UserStats) -> int:
    return stats.total_commits * 10 + stats.total_prs * 50 + stats.total_stars * 100 + stats.followers * 20


def _heatmap(stats: UserStats, x: float, y: float, tx: dict, cell: float = 12, gap: float = 3) -> tuple[str, float]:
    """12-week grid, one column per week (Mon..Sun rows). Returns (svg, width)."""
    activity = stats.recent_activity
    if not activity:
        return f'<text x="{x}" y="{y + 20}" class="m dim" font-size="11">{esc(tx["no_map"])}</text>', 120
    try:
        end = date.fromisoformat(stats.recent_activity_end) if stats.recent_activity_end else date.today()
    except ValueError:
        end = date.today()
    start = end - timedelta(days=len(activity) - 1)
    first_monday = start - timedelta(days=start.weekday())
    peak = max(activity) or 1
    cells = []
    columns = 0
    for i, count in enumerate(activity):
        day = start + timedelta(days=i)
        col = (day - first_monday).days // 7
        columns = max(columns, col + 1)
        level = 0 if count == 0 else min(4, 1 + int(3 * count / peak))
        cells.append(
            f'<rect x="{x + col * (cell + gap):g}" y="{y + day.weekday() * (cell + gap):g}" '
            f'width="{cell}" height="{cell}" fill="{HEAT[level]}"/>'
        )
    return "".join(cells), columns * (cell + gap) - gap


PIPE = "#43B047"
PIPE_LIGHT = "#9BE56A"
PIPE_DARK = "#1F7A2A"
PIPE_LINE = "#0B3D12"


def _pipe(x: float, top: float, ground: float, label: str = "") -> str:
    """Green 8-bit warp pipe standing on the ground (lip 44 px wide, body 36)."""
    body_h = ground - top - 14
    out = [
        f'<rect x="{x + 4:g}" y="{top + 14:g}" width="36" height="{body_h:g}" fill="{PIPE}" stroke="{PIPE_LINE}" stroke-width="2"/>',
        f'<rect x="{x + 10:g}" y="{top + 15:g}" width="6" height="{body_h - 1:g}" fill="{PIPE_LIGHT}"/>',
        f'<rect x="{x + 30:g}" y="{top + 15:g}" width="6" height="{body_h - 1:g}" fill="{PIPE_DARK}"/>',
        f'<rect x="{x:g}" y="{top:g}" width="44" height="14" fill="{PIPE}" stroke="{PIPE_LINE}" stroke-width="2"/>',
        f'<rect x="{x + 5:g}" y="{top + 2:g}" width="6" height="10" fill="{PIPE_LIGHT}"/>',
        f'<rect x="{x + 34:g}" y="{top + 2:g}" width="6" height="10" fill="{PIPE_DARK}"/>',
    ]
    if label:
        out.append(f'<text x="{x + 22:g}" y="{top + 11:g}" text-anchor="middle" class="m" font-size="9" fill="{PIPE_LINE}">{esc(label)}</text>')
    return "".join(out)


def _cloud(x: float, y: float, s: float = 1.0) -> str:
    return (
        f'<g class="cloud" fill="#E8F1FF" fill-opacity=".85">'
        f'<rect x="{x + 8 * s:g}" y="{y:g}" width="{20 * s:g}" height="{8 * s:g}"/>'
        f'<rect x="{x:g}" y="{y + 6 * s:g}" width="{40 * s:g}" height="{8 * s:g}"/>'
        f'<rect x="{x + 4 * s:g}" y="{y + 12 * s:g}" width="{32 * s:g}" height="{4 * s:g}"/></g>'
    )


def _level(stats: UserStats, sky_top: float, ground: float, bottom: float, width: float, pipes: int) -> str:
    """Platformer scene: brick ground, one pipe per top repository (taller = more stars),
    coins bobbing over them and a goal flag at the end."""
    out = [
        _cloud(150, sky_top + 4, 1.0),
        _cloud(width * 0.62, sky_top + 14, 0.8),
        f'<rect x="16" y="{ground:g}" width="{width - 32:g}" height="{bottom - ground:g}" fill="url(#brick)"/>',
        f'<rect x="16" y="{ground:g}" width="{width - 32:g}" height="3" fill="#5C2205"/>',
    ]
    max_h = ground - sky_top - 30
    repos = stats.top_repos[:pipes]
    slots = max(1, pipes)
    span = width - 200
    for i in range(slots):
        x = 60 + span * (i + 0.5) / slots - 22
        if i < len(repos):
            repo = repos[i]
            norm = log_score(repo.stars + repo.forks, 2000)
            label = fmt_compact(repo.stars)
        else:
            norm, label = 0.15 + 0.1 * (i % 3), ""
        top = ground - (22 + (max_h - 22) * norm)
        out.append(_pipe(x, top, ground, label))
        if i < len(repos):
            out.append(f'<g class="bob" style="animation-delay:{i * 0.18:.2f}s">{_coin(x + 13, top - 26, 2.2)}</g>')
    # goal flag
    fx = width - 92
    pole_top = sky_top + 8
    out.append(
        f'<rect x="{fx:g}" y="{pole_top:g}" width="4" height="{ground - pole_top:g}" fill="#CFE8D2"/>'
        f'<rect x="{fx - 3:g}" y="{pole_top - 6:g}" width="10" height="10" fill="{YELLOW}"/>'
        f'<polygon class="flag" points="{fx - 2:g},{pole_top + 8:g} {fx - 30:g},{pole_top + 18:g} {fx - 2:g},{pole_top + 28:g}" fill="{RED}"/>'
        f'<rect x="{fx - 8:g}" y="{ground - 10:g}" width="20" height="10" fill="{PIPE_DARK}" stroke="{PIPE_LINE}"/>'
    )
    return "".join(out)


ACHIEVEMENTS = (
    ("POLYGLOT", "5+ LANGS", lambda s: len(s.languages) >= 5),
    ("COMBO 30", "30D STREAK", lambda s: s.longest_streak_days >= 30),
    ("STAR HUNTER", "100+ STARS", lambda s: s.total_stars >= 100),
    ("VETERAN", "5+ YEARS", lambda s: s.account_age_years >= 5),
    ("PR MACHINE", "100+ PRS", lambda s: s.total_prs >= 100),
    ("WEEKEND", "25% SAT+SUN", lambda s: sum(s.weekday_totals) > 0
     and (s.weekday_totals[5] + s.weekday_totals[6]) / sum(s.weekday_totals) >= 0.25),
    ("MARATHON", "1K/YEAR", lambda s: s.contributions_last_year >= 1000),
    ("INFLUENCER", "100+ FANS", lambda s: s.followers >= 100),
)


def achievements(stats: UserStats, lang: str = "en") -> list[tuple[str, str, bool]]:
    """(display name, hint, unlocked) in `lang`; ACHIEVEMENTS keeps the English names as ids."""
    names = pick(TEXT, lang)["badges"]
    return [(*names.get(key, (key, hint)), bool(test(stats))) for key, hint, test in ACHIEVEMENTS]


def grade(stats: UserStats) -> str:
    score = (
        0.30 * log_score(stats.total_commits, 5000)
        + 0.20 * log_score(stats.total_stars, 1000)
        + 0.15 * log_score(stats.total_prs, 500)
        + 0.15 * log_score(stats.followers, 500)
        + 0.10 * log_score(stats.contributions_last_year, 1500)
        + 0.10 * log_score(stats.longest_streak_days, 100)
    )
    # three grades only: S, A and B
    for letter, floor in (("S", 0.85), ("A", 0.70)):
        if score >= floor:
            return letter
    return "B"


GRADE_COLORS = {"S": YELLOW, "A": RED, "B": CYAN}


class ArcadeTheme(Theme):
    id = "arcade"
    name = "Arcade"
    group = "games"
    description = "Tela de fliperama: retrato pixelado, high score, combo pelo streak e ranking dos repositórios. layout=full mostra o top 10."
    layouts = ("compact", "full")

    width = 800
    height = 520
    full_height = 840

    # ------------------------------------------------------------------ shared pieces

    def _top_bar(self, stats: UserStats, opts: RenderOptions) -> str:
        w = self.width
        tx = pick(TEXT, opts.lang)
        coin = tx["insert_coin"]
        coin_w = mono_px(coin, 13) + (0 if opts.lang in NO_SPACING else 2 * len(coin))
        out = [
            f'<text x="34" y="44" class="m r blink" font-size="13"{spacing(opts.lang, 2)}>{esc(coin)}</text>',
            _coin(max(160, 34 + coin_w + 12), 31, 2.2),
            _shadow_text(w / 2, 58, fit((opts.custom_title or tx["high_scores"]).upper(), 16), 34, YELLOW, "middle"),
            f'<text x="{w - 34}" y="66" text-anchor="end" class="m dim" font-size="11">'
            f'{esc(tx["credits"].format(n=stats.public_repos))}</text>',
        ]
        if opts.show("streak"):
            combo_cls = "combo" if stats.streak_days else ""
            out.append(
                f'<text x="{w - 34}" y="44" text-anchor="end" class="m {"y" if stats.streak_days else "dim"} {combo_cls}" '
                f'font-size="18">{esc(tx["combo"].format(n=stats.streak_days))}</text>'
            )
        return "".join(out)

    def _player_line(self, stats: UserStats, opts: RenderOptions, y: float, x: float) -> str:
        w = self.width
        tx = pick(TEXT, opts.lang)
        return (
            f'<text x="{x}" y="{y}" class="m c"{fit_name(f"1UP  @{stats.username}".upper(), 330, 15, mono=True)}>'
            f'1UP  @{esc(stats.username.upper())}</text>'
            f'<text x="{w - 34}" y="{y}" text-anchor="end" class="m w" font-size="15">{esc(tx["score"])} '
            f'<tspan class="y">{score_of(stats):09d}</tspan></text>'
        )

    def _stages(self, stats: UserStats, tx: dict, x0: float, x1: float, y: float, step: float, count: int) -> str:
        out = [f'<text x="{x0}" y="{y - 26}" class="m dim" font-size="12">{esc(fit_px(tx["stage_select"], x1 - x0, 12))}</text>']
        if not stats.languages:
            out.append(f'<text x="{x0}" y="{y + 8}" class="m dim" font-size="14">{esc(tx["no_stages"])}</text>')
        for i, lang in enumerate(stats.languages[:count]):
            ry = y + i * step
            bar_w = (x1 - x0) * lang.percentage / 100
            out.append(
                f'<text x="{x0}" y="{ry}" class="m c" font-size="12">{i + 1}-{i + 1} {esc(truncate(lang.name, 16).upper())}</text>'
                f'<text x="{x1}" y="{ry}" text-anchor="end" class="m y" font-size="12">{lang.percentage:.0f}%</text>'
                f'<rect x="{x0}" y="{ry + 6}" width="{x1 - x0}" height="10" fill="{TRACK}"/>'
                f'<g class="run" style="transform-origin:{x0}px 0;animation-delay:{i * 0.12:.2f}s">'
                f'<rect x="{x0}" y="{ry + 6}" width="{max(4, bar_w):.1f}" height="10" fill="{esc(lang.color)}"/>'
                f'<rect x="{x0 + max(4, bar_w) - 4:.1f}" y="{ry + 4}" width="6" height="14" fill="{RED}"/></g>'
            )
        return "".join(out)

    # ------------------------------------------------------------------ compact

    def _render_compact(self, stats: UserStats, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = self.width, self.height
        parts = [DEFS, _screen(w, h), self._top_bar(stats, opts)]
        player_x = 34
        if opts.show("avatar") and (stats.avatar_small_b64 or stats.avatar_b64):
            parts.append(_portrait(stats, 38, 62, 40))
            player_x = 96
        parts.append(self._player_line(stats, opts, 104, player_x))
        parts.append(f'<line x1="34" y1="118" x2="{w - 34}" y2="118" stroke="{CYAN}" stroke-opacity=".35" stroke-dasharray="4 4"/>')

        if opts.show("top_repos"):
            x = 34
            parts.append(
                f'<text x="{x}" y="146" class="m dim" font-size="12">{esc(tx["col_rank"])}</text>'
                f'<text x="{x + 70}" y="146" class="m dim" font-size="12">{esc(tx["col_name"])}</text>'
                f'<text x="{x + 400}" y="146" text-anchor="end" class="m dim" font-size="12">{esc(tx["col_score"])}</text>'
            )
            colors = (YELLOW, WHITE, ORANGE)
            if not stats.top_repos:
                parts.append(f'<text x="{x}" y="180" class="m dim" font-size="14">{esc(tx["no_entries"])}</text>')
            for i, repo in enumerate(stats.top_repos[:3]):
                ry = 180 + i * 40
                pts = repo.stars * 100 + repo.forks * 50
                parts.append(
                    f'<text x="{x}" y="{ry}" class="m" font-size="18" fill="{colors[i]}">{tx["ranks"][i]}</text>'
                    f'<text x="{x + 70}" y="{ry}" class="m" font-size="16" fill="{colors[i]}">{esc(truncate(repo.name, 22).upper())}</text>'
                    f'<text x="{x + 400}" y="{ry}" text-anchor="end" class="m" font-size="16" fill="{colors[i]}">{pts:07d}</text>'
                    f'<text x="{x + 70}" y="{ry + 16}" class="m dim" font-size="10">★{esc(fmt_compact(repo.stars))}  ⑂{esc(fmt_compact(repo.forks))}'
                    f'{"  " + esc(truncate(repo.primary_language, 14).upper()) if repo.primary_language else ""}</text>'
                )
        if opts.show("languages"):
            parts.append(self._stages(stats, tx, 470, w - 34, 172, 34, 5))

        names = tx["strip"]
        strip = [("commits", names["commits"], stats.total_commits), ("prs", names["prs"], stats.total_prs),
                 ("issues", names["issues"], stats.total_issues), ("stars", names["stars"], stats.total_stars),
                 ("followers", names["followers"], stats.followers)]
        parts.append(self._strip([s for s in strip if opts.show(s[0])], 334))
        parts.append(_level(stats, 396, 480, h - 14, w, 4 if opts.show("top_repos") else 0))
        parts.append(_overlay(w, h))
        return svg_document(w, h, "".join(parts), style=STYLE, title=tx["title"].format(user=stats.username),
                            desc=tx["desc"].format(score=score_of(stats), commits=stats.total_commits,
                                                   stars=stats.total_stars))

    def _strip(self, items: list[tuple[str, str, int | str]], y: float, label_size: int = 11, value_size: int = 16) -> str:
        if not items:
            return ""
        w = self.width
        seg = (w - 68) / len(items)
        out = [f'<line x1="34" y1="{y}" x2="{w - 34}" y2="{y}" stroke="{CYAN}" stroke-opacity=".35" stroke-dasharray="4 4"/>']
        for i, (_, label, value) in enumerate(items):
            cx = 34 + seg * i + seg / 2
            text = fmt_compact(value) if isinstance(value, int) else value
            out.append(
                f'<text x="{cx:.1f}" y="{y + 24}" text-anchor="middle" class="m r" font-size="{label_size}">'
                f'{esc(fit_px(label, seg - 8, label_size))}</text>'
                f'<text x="{cx:.1f}" y="{y + 26 + value_size + 2}" text-anchor="middle" class="m w" font-size="{value_size}">{esc(text)}</text>'
            )
        return "".join(out)

    # ------------------------------------------------------------------ full

    def _achievements(self, stats: UserStats, tx: dict, lang: str, y: float) -> str:
        items = achievements(stats, lang)
        unlocked = sum(1 for _, _, ok in items if ok)
        w = self.width
        out = [
            f'<text x="34" y="{y}" class="m dim" font-size="12">{esc(tx["achievements"])}</text>',
            f'<text x="{w - 34}" y="{y}" text-anchor="end" class="m y" font-size="12">'
            f'{esc(tx["unlocked"].format(u=unlocked, n=len(items)))}</text>',
        ]
        bw = (w - 68 - 7 * 8) / 8
        for i, (name, hint, ok) in enumerate(items):
            bx = 34 + i * (bw + 8)
            color = YELLOW if ok else DIM
            title = f'{"★ " if ok else ""}{name}'
            caption = hint if ok else tx["locked"]
            out.append(
                f'<g class="badge" style="animation-delay:{0.2 + i * 0.1:.1f}s" opacity="{1 if ok else 0.45}">'
                f'<rect x="{bx:.1f}" y="{y + 10}" width="{bw:.1f}" height="50" fill="{TRACK if ok else BG}" '
                f'stroke="{color}" stroke-width="2" stroke-dasharray="{"none" if ok else "3 3"}"/>'
                f'<text x="{bx + bw / 2:.1f}" y="{y + 30}" text-anchor="middle" class="m" '
                f'font-size="{fit_size(title, bw - 6, 10):g}" fill="{color}">{esc(title)}</text>'
                f'<text x="{bx + bw / 2:.1f}" y="{y + 48}" text-anchor="middle" class="m dim" '
                f'font-size="{fit_size(caption, bw - 6, 8.5):g}">{esc(caption)}</text></g>'
            )
        return "".join(out)

    def _render_full(self, stats: UserStats, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = self.width, self.full_height
        parts = [DEFS, _screen(w, h), self._top_bar(stats, opts)]

        player_x = 34
        if opts.show("avatar") and (stats.avatar_small_b64 or stats.avatar_b64):
            parts.append(_portrait(stats, 38, 82, 64))
            player_x = 122
        parts.append(self._player_line(stats, opts, 104, player_x))
        peak_day = (weekday_name(max(range(7), key=lambda d: stats.weekday_totals[d]), opts.lang).upper()
                    if any(stats.weekday_totals) else "---")
        parts.append(
            f'<text x="{player_x}" y="130" class="m dim" font-size="11">'
            f'<tspan class="r">{esc(tx["best_combo"])}</tspan> x{stats.longest_streak_days}   '
            f'<tspan class="r">{esc(tx["peak"])}</tspan> {esc(peak_day)}   '
            f'<tspan class="r">{esc(tx["year"])}</tspan> {fmt_int(stats.contributions_last_year)} {esc(tx["pts"])}   '
            f'<tspan class="r">{esc(tx["lv"])}</tspan> {stats.account_age_years}</text>'
        )
        letter = grade(stats)
        parts.append(
            f'<text x="{w - 74}" y="142" text-anchor="end" class="m dim" font-size="11">{esc(tx["grade"])}</text>'
            + _shadow_text(w - 34, 146, letter, 30, GRADE_COLORS[letter], "end")
        )
        parts.append(f'<line x1="34" y1="156" x2="{w - 34}" y2="156" stroke="{CYAN}" stroke-opacity=".35" stroke-dasharray="4 4"/>')

        # Top 10 high-score table ---------------------------------------------------
        if opts.show("top_repos"):
            x = 34
            parts.append(
                f'<text x="{x}" y="182" class="m dim" font-size="12">{esc(tx["col_rank"])}</text>'
                f'<text x="{x + 64}" y="182" class="m dim" font-size="12">{esc(tx["col_name"])}</text>'
                f'<text x="{x + 318}" y="182" text-anchor="end" class="m dim" font-size="12">★</text>'
                f'<text x="{x + 412}" y="182" text-anchor="end" class="m dim" font-size="12">{esc(tx["col_score"])}</text>'
            )
            if not stats.top_repos:
                parts.append(f'<text x="{x}" y="214" class="m dim" font-size="14">'
                             f'{esc(fit_px(tx["no_entries_full"], 420, 14))}</text>')
            podium = (YELLOW, WHITE, ORANGE)
            for i, repo in enumerate(stats.top_repos[:10]):
                ry = 210 + i * 26
                color = podium[i] if i < 3 else (CYAN if i % 2 else "#9FB4FF")
                size = 15 if i < 3 else 13
                pts = repo.stars * 100 + repo.forks * 50
                parts.append(
                    f'<g class="row" style="animation-delay:{0.1 + i * 0.08:.2f}s">'
                    f'<text x="{x}" y="{ry}" class="m" font-size="{size}" fill="{color}">{tx["ranks"][i]}</text>'
                    f'<text x="{x + 64}" y="{ry}" class="m" font-size="{size}" fill="{color}">{esc(truncate(repo.name, 20).upper())}</text>'
                    f'<text x="{x + 318}" y="{ry}" text-anchor="end" class="m" font-size="{size - 1}" fill="{color}">{esc(fmt_compact(repo.stars))}</text>'
                    f'<text x="{x + 412}" y="{ry}" text-anchor="end" class="m" font-size="{size}" fill="{color}">{pts:07d}</text>'
                    "</g>"
                )

        # Right column: stages + 12-week map ---------------------------------------
        x0, x1 = 486, w - 34
        if opts.show("languages"):
            parts.append(self._stages(stats, tx, x0, x1, 208, 30, 5))
        if opts.show("activity"):
            map_y = 382
            grid, grid_w = _heatmap(stats, x0, map_y, tx)
            active = sum(1 for d in stats.recent_activity if d > 0)
            side = x1 - (x0 + grid_w + 14)
            parts.append(
                f'<text x="{x0}" y="{map_y - 12}" class="m dim" font-size="12">'
                f'{esc(fit_px(tx["stage_map"].format(n=len(stats.recent_activity) // 7), x1 - x0, 12))}</text>'
                + grid
                + f'<text x="{x0 + grid_w + 14:.0f}" y="{map_y + 12}" class="m c" font-size="11">{esc(fit_px(tx["cleared"], side, 11))}</text>'
                + f'<text x="{x0 + grid_w + 14:.0f}" y="{map_y + 30}" class="m w" font-size="16">{active}/{len(stats.recent_activity)}</text>'
                + f'<text x="{x0 + grid_w + 14:.0f}" y="{map_y + 54}" class="m c" font-size="11">{esc(fit_px(tx["days"], side, 11))}</text>'
                + "".join(
                    f'<rect x="{x0 + grid_w + 14 + k * 13:.0f}" y="{map_y + 80}" width="10" height="10" fill="{HEAT[k]}"/>'
                    for k in range(5)
                )
            )

        names = tx["strip"]
        strip = [("commits", names["commits"], stats.total_commits), ("prs", names["prs_full"], stats.total_prs),
                 ("issues", names["issues"], stats.total_issues), ("stars", names["stars"], stats.total_stars),
                 ("forks", names["forks"], stats.total_forks), ("followers", names["followers"], stats.followers)]
        parts.append(self._strip([s for s in strip if opts.show(s[0])], 512, 11, 18))
        parts.append(self._achievements(stats, tx, opts.lang, 590))
        parts.append(_level(stats, 676, 790, h - 14, w, 6 if opts.show("top_repos") else 0))
        parts.append(f'<text x="{w / 2}" y="700" text-anchor="middle" class="m y blink" font-size="13"'
                     f'{spacing(opts.lang, 3)}>{esc(tx["press_start"])}</text>')
        parts.append(_overlay(w, h))
        return svg_document(w, h, "".join(parts), style=STYLE, title=tx["title"].format(user=stats.username),
                            desc=tx["desc_full"].format(score=score_of(stats), n=min(10, len(stats.top_repos)),
                                                        stars=stats.total_stars))

    # ------------------------------------------------------------------ API

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        if opts.layout == "full":
            return self._render_full(stats, opts)
        return self._render_compact(stats, opts)

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = self.width, 200
        body = (
            DEFS + _screen(w, h)
            + _shadow_text(w / 2, 86, tx["game_over"], 38, YELLOW, "middle")
            + f'<text x="{w / 2}" y="120" text-anchor="middle" class="m c" font-size="15">{esc(fit_px(title, w - 60, 15))}</text>'
            + f'<text x="{w / 2}" y="144" text-anchor="middle" class="m dim" font-size="12">{esc(fit_px(detail, w - 60, 12))}</text>'
            + f'<text x="{w / 2}" y="172" text-anchor="middle" class="m r blink" font-size="12">{esc(tx["continue"])}</text>'
            + _overlay(w, h)
        )
        return svg_document(w, h, body, style=STYLE, title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = 560, 64
        joined = tx["joined"]
        room = w - 60 - 20 - mono_px(joined, 11) - 14
        text = fit_px(tx["visitor"].format(place=fit(label, 30)), room, 15)
        body = (
            DEFS + f'<rect width="{w}" height="{h}" rx="12" fill="{BG}" stroke="{CYAN}" stroke-width="3"/>'
            + _coin(20, 18, 3.5)
            + f'<text x="60" y="38" class="m y" font-size="15">{esc(text)}</text>'
            + f'<text x="{w - 20}" y="38" text-anchor="end" class="m r blink" font-size="11">{esc(joined)}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=text)
