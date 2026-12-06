import math
import unicodedata
from datetime import date, timedelta

from ..i18n import fit, is_wide, pick, text_units, weekday_name
from ..models import UserStats
from .base import (
    SANS, RenderOptions, Theme, esc, fmt_compact, fmt_int, log_score, polar, segments, star_points,
    svg_document, truncate, wanted_level, wedge_path,
)

CYAN = "#00F5D4"
PINK = "#FF2A85"
ORANGE = "#FF8C42"
CASH = "#4ADE80"
DISPLAY = "'Arial Black','Segoe UI Black',Impact,'Helvetica Neue',sans-serif"

STYLE = (
    f".s{{font-family:{SANS}}}.d{{font-family:{DISPLAY};font-style:italic}}"
    f".c{{fill:{CYAN}}}.p{{fill:{PINK}}}.w{{fill:#FFFFFF}}.dim{{fill:rgba(255,255,255,.62)}}"
    ".pulse{transform-box:fill-box;transform-origin:center;animation:pulse 1.6s ease-in-out infinite}"
    "@keyframes pulse{0%,100%{transform:scale(1);opacity:1}50%{transform:scale(1.18);opacity:.75}}"
    ".sweep{transform-origin:120px 228px;animation:spin 4s linear infinite}"
    "@keyframes spin{to{transform:rotate(360deg)}}"
    ".sirR{animation:sir .7s steps(1) infinite}.sirB{animation:sir .7s steps(1) .35s infinite}"
    "@keyframes sir{50%{opacity:.12}}"
    ".blip{animation:blip 2s ease-in-out infinite}@keyframes blip{50%{opacity:.35}}"
)

DEFS = (
    "<defs>"
    '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
    '<stop offset="0" stop-color="#1A0B2E"/><stop offset=".45" stop-color="#4A154B"/>'
    f'<stop offset=".82" stop-color="{PINK}"/><stop offset="1" stop-color="{ORANGE}"/></linearGradient>'
    '<linearGradient id="sun" x1="0" y1="0" x2="0" y2="1">'
    f'<stop offset="0" stop-color="#FFE66D"/><stop offset="1" stop-color="{PINK}"/></linearGradient>'
    '<radialGradient id="sw" cx="0" cy="1" r="1">'
    f'<stop offset="0" stop-color="{CYAN}" stop-opacity=".55"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>'
    '<filter id="glow" x="-30%" y="-30%" width="160%" height="160%">'
    '<feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    '<mask id="sunmask"><rect width="800" height="600" fill="#fff"/>'
    + "".join(f'<rect x="0" y="{300 + i * 16}" width="800" height="{3 + i * 1.4:.1f}" fill="#000"/>' for i in range(8))
    + "</mask></defs>"
)

TEXT = {
    "en": {
        "title": "GitHub stats of @{user}",
        "desc": "{name}: {commits} commits, {stars} stars",
        "desc_top": ", top {n} repositories",
        "wanted": "WANTED LEVEL", "no_signal": "NO SIGNAL", "gps": "GPS // {n} DAYS",
        "bank": "BANK BALANCE", "profile": "NEON CITY PROFILE",
        "commits": "COMMITS", "prs": "PULL REQS", "issues": "ISSUES", "stars": "STARS", "followers": "FOLLOWERS",
        "streak": "STREAK", "repos": "REPOS", "forks": "FORKS", "years_town": "YEARS IN TOWN",
        "crew": "CREW", "in_town": "IN TOWN",
        "n_days": "{n} DAYS", "d_short": "{n}D", "y_short": "{n}Y",
        "clean": "Clean record · stats hidden",
        "arsenal": "WEAPON WHEEL // STACK", "arsenal_empty": "Empty arsenal", "no_langs": "No languages detected",
        "mission": "MISSION 0{n}",
        "most_wanted": "MOST WANTED", "top_missions": "// TOP {n} MISSIONS", "bounty": "BOUNTY = ★ STARS + ⑂ FORKS",
        "no_missions": "NO ACTIVE MISSIONS",
        "quiet": "The city is quiet. Publish a repository to get on the board.",
        "col_rank": "RANK", "col_target": "TARGET", "col_turf": "TURF", "col_heat": "HEAT",
        "locked": "??? · LOCKED MISSION",
        "heat_map": "HEAT MAP // 12 WEEKS", "patrol": "PATROL // WEEKDAYS",
        "rap": "RAP SHEET", "best_streak": "BEST STREAK", "crimes": "CRIMES / 1Y", "fav_day": "FAVORITE DAY",
        "active_days": "ACTIVE DAYS",
        "visitor": "RADAR ON // VISITOR FROM: ",
    },
    "pt": {
        "title": "Estatísticas do GitHub de @{user}",
        "desc": "{name}: {commits} commits, {stars} estrelas",
        "desc_top": ", top {n} repositórios",
        "wanted": "NÍVEL DE PROCURADO", "no_signal": "SEM SINAL", "gps": "GPS // {n} DIAS",
        "bank": "SALDO BANCÁRIO", "profile": "PERFIL NEON CITY",
        "commits": "COMMITS", "prs": "PULL REQS", "issues": "ISSUES", "stars": "ESTRELAS", "followers": "SEGUIDORES",
        "streak": "SEQUÊNCIA", "repos": "REPOS", "forks": "FORKS", "years_town": "ANOS NA CIDADE",
        "crew": "GANGUE", "in_town": "NA CIDADE",
        "n_days": "{n} DIAS", "d_short": "{n}D", "y_short": "{n}A",
        "clean": "Ficha limpa · stats ocultos",
        "arsenal": "ARSENAL // LINGUAGENS", "arsenal_empty": "Arsenal vazio", "no_langs": "Nenhuma linguagem detectada",
        "mission": "MISSÃO 0{n}",
        "most_wanted": "MAIS PROCURADOS", "top_missions": "// TOP {n} MISSÕES", "bounty": "RECOMPENSA = ★ ESTRELAS + ⑂ FORKS",
        "no_missions": "NENHUMA MISSÃO ATIVA",
        "quiet": "A cidade está tranquila. Publique um repositório para entrar no quadro.",
        "col_rank": "POS.", "col_target": "ALVO", "col_turf": "ÁREA", "col_heat": "CALOR",
        "locked": "??? · MISSÃO BLOQUEADA",
        "heat_map": "MAPA DE CALOR // 12 SEM.", "patrol": "PATRULHA // SEMANA",
        "rap": "FICHA CRIMINAL", "best_streak": "MELHOR SEQ.", "crimes": "CRIMES / 1A", "fav_day": "DIA FAVORITO",
        "active_days": "DIAS ATIVOS",
        "visitor": "RADAR ATIVO // VISITANTE DE: ",
    },
    "de": {
        "title": "GitHub-Statistiken von @{user}",
        "desc": "{name}: {commits} Commits, {stars} Sterne",
        "desc_top": ", Top {n} Repositories",
        "wanted": "FAHNDUNGSLEVEL", "no_signal": "KEIN SIGNAL", "gps": "GPS // {n} TAGE",
        "bank": "KONTOSTAND", "profile": "NEON-CITY-PROFIL",
        "commits": "COMMITS", "prs": "PULL REQS", "issues": "ISSUES", "stars": "STERNE", "followers": "FOLLOWER",
        "streak": "SERIE", "repos": "REPOS", "forks": "FORKS", "years_town": "JAHRE IM REVIER",
        "crew": "CREW", "in_town": "IM REVIER",
        "n_days": "{n} TAGE", "d_short": "{n}T", "y_short": "{n}J",
        "clean": "Weiße Weste · Stats verborgen",
        "arsenal": "WAFFENRAD // STACK", "arsenal_empty": "Leeres Arsenal", "no_langs": "Keine Sprachen erkannt",
        "mission": "MISSION 0{n}",
        "most_wanted": "MEISTGESUCHT", "top_missions": "// TOP {n} MISSIONEN", "bounty": "KOPFGELD = ★ STERNE + ⑂ FORKS",
        "no_missions": "KEINE AKTIVEN MISSIONEN",
        "quiet": "Die Stadt ist ruhig. Veröffentliche ein Repository, um auf die Tafel zu kommen.",
        "col_rank": "RANG", "col_target": "ZIEL", "col_turf": "REVIER", "col_heat": "HITZE",
        "locked": "??? · GESPERRTE MISSION",
        "heat_map": "HEATMAP // 12 WOCHEN", "patrol": "STREIFE // WOCHENTAGE",
        "rap": "VORSTRAFENREGISTER", "best_streak": "BESTE SERIE", "crimes": "DELIKTE / 1J", "fav_day": "LIEBLINGSTAG",
        "active_days": "AKTIVE TAGE",
        "visitor": "RADAR AN // BESUCHER AUS: ",
    },
    "hi": {
        "title": "@{user} के GitHub आँकड़े",
        "desc": "{name}: {commits} कमिट, {stars} स्टार",
        "desc_top": ", शीर्ष {n} रिपॉज़िटरी",
        "wanted": "वांटेड लेवल", "no_signal": "सिग्नल नहीं", "gps": "GPS // {n} दिन",
        "bank": "बैंक बैलेंस", "profile": "नियॉन सिटी प्रोफ़ाइल",
        "commits": "कमिट", "prs": "पुल रिक्वेस्ट", "issues": "इश्यू", "stars": "स्टार", "followers": "फ़ॉलोअर",
        "streak": "स्ट्रीक", "repos": "रिपो", "forks": "फ़ोर्क", "years_town": "शहर में साल",
        "crew": "गैंग", "in_town": "शहर में",
        "n_days": "{n} दिन", "d_short": "{n} दिन", "y_short": "{n} वर्ष",
        "clean": "साफ़ रिकॉर्ड · आँकड़े छिपे",
        "arsenal": "हथियार चक्र // स्टैक", "arsenal_empty": "शस्त्रागार ख़ाली", "no_langs": "कोई भाषा नहीं मिली",
        "mission": "मिशन 0{n}",
        "most_wanted": "मोस्ट वांटेड", "top_missions": "// शीर्ष {n} मिशन", "bounty": "इनाम = ★ स्टार + ⑂ फ़ोर्क",
        "no_missions": "कोई सक्रिय मिशन नहीं",
        "quiet": "शहर शांत है। बोर्ड पर आने के लिए एक रिपॉज़िटरी प्रकाशित करें।",
        "col_rank": "रैंक", "col_target": "निशाना", "col_turf": "इलाका", "col_heat": "हीट",
        "locked": "??? · लॉक मिशन",
        "heat_map": "हीट मैप // 12 सप्ताह", "patrol": "गश्त // सप्ताह के दिन",
        "rap": "आपराधिक रिकॉर्ड", "best_streak": "सबसे लंबी स्ट्रीक", "crimes": "अपराध / 1 वर्ष", "fav_day": "पसंदीदा दिन",
        "active_days": "सक्रिय दिन",
        "visitor": "रडार चालू // आगंतुक: ",
    },
    "zh": {
        "title": "@{user} 的 GitHub 统计",
        "desc": "{name}：{commits} 次提交，{stars} 个星标",
        "desc_top": "，前 {n} 个仓库",
        "wanted": "通缉等级", "no_signal": "无信号", "gps": "GPS // {n} 天",
        "bank": "银行余额", "profile": "霓虹城档案",
        "commits": "提交", "prs": "拉取请求", "issues": "议题", "stars": "星标", "followers": "关注者",
        "streak": "连续天数", "repos": "仓库", "forks": "复刻", "years_town": "在城年数",
        "crew": "帮派", "in_town": "在城",
        "n_days": "{n} 天", "d_short": "{n}天", "y_short": "{n}年",
        "clean": "案底清白 · 数据已隐藏",
        "arsenal": "武器轮盘 // 技术栈", "arsenal_empty": "军火库空空如也", "no_langs": "未检测到语言",
        "mission": "任务 0{n}",
        "most_wanted": "头号通缉", "top_missions": "// 前 {n} 项任务", "bounty": "赏金 = ★ 星标 + ⑂ 复刻",
        "no_missions": "暂无进行中的任务",
        "quiet": "城市一片平静。发布一个仓库即可登上榜单。",
        "col_rank": "排名", "col_target": "目标", "col_turf": "地盘", "col_heat": "热度",
        "locked": "??? · 未解锁任务",
        "heat_map": "热力图 // 12 周", "patrol": "巡逻 // 星期",
        "rap": "犯罪记录", "best_streak": "最长连续", "crimes": "年度罪行", "fav_day": "最爱星期",
        "active_days": "活跃天数",
        "visitor": "雷达开启 // 访客来自: ",
    },
    "ja": {
        "title": "@{user} の GitHub 統計",
        "desc": "{name}: {commits} コミット、{stars} スター",
        "desc_top": "、上位 {n} リポジトリ",
        "wanted": "手配レベル", "no_signal": "信号なし", "gps": "GPS // {n} 日間",
        "bank": "口座残高", "profile": "ネオンシティ・プロフィール",
        "commits": "コミット", "prs": "プルリク", "issues": "Issue", "stars": "スター", "followers": "フォロワー",
        "streak": "連続記録", "repos": "リポジトリ", "forks": "フォーク", "years_town": "在住年数",
        "crew": "クルー", "in_town": "在住",
        "n_days": "{n} 日", "d_short": "{n}日", "y_short": "{n}年",
        "clean": "前科なし · 統計は非表示",
        "arsenal": "武器ホイール // スタック", "arsenal_empty": "武器庫は空", "no_langs": "言語が検出されません",
        "mission": "ミッション 0{n}",
        "most_wanted": "指名手配", "top_missions": "// トップ {n} ミッション", "bounty": "賞金 = ★ スター + ⑂ フォーク",
        "no_missions": "進行中のミッションなし",
        "quiet": "街は静かだ。リポジトリを公開してボードに載ろう。",
        "col_rank": "順位", "col_target": "標的", "col_turf": "縄張り", "col_heat": "ヒート",
        "locked": "??? · ロック中のミッション",
        "heat_map": "ヒートマップ // 12週", "patrol": "パトロール // 曜日",
        "rap": "前科記録", "best_streak": "最長連続", "crimes": "年間犯行", "fav_day": "好きな曜日",
        "active_days": "活動日数",
        "visitor": "レーダー稼働 // 訪問者: ",
    },
}

# letter-spacing breaks Devanagari conjuncts and looks wrong in CJK
NO_TRACKING = ("hi", "zh", "ja")


def _ls(lang: str, value: float) -> str:
    return "" if lang in NO_TRACKING else f' letter-spacing="{value}"'

FULL_HEIGHT = 880
FULL_STYLE = (
    ".rowin{animation:rowin .45s ease-out both}"
    "@keyframes rowin{from{opacity:0;transform:translateX(-14px)}to{opacity:1;transform:none}}"
    ".grow{transform-box:fill-box;transform-origin:bottom;animation:grow .6s ease-out both}"
    "@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
)
FULL_DEFS = (
    "<defs>"
    '<linearGradient id="heat" x1="0" y1="0" x2="1" y2="0">'
    f'<stop offset="0" stop-color="{PINK}"/><stop offset="1" stop-color="{ORANGE}"/></linearGradient>'
    f'<mask id="sunmaskf"><rect width="800" height="{FULL_HEIGHT}" fill="#fff"/>'
    + "".join(
        f'<rect x="0" y="{FULL_HEIGHT - 140 + i * 16}" width="800" height="{3 + i * 1.4:.1f}" fill="#000"/>' for i in range(8)
    )
    + "</mask></defs>"
)

PANEL = 'fill="#0E051E" fill-opacity=".66" stroke="#00F5D4" stroke-opacity=".35" stroke-width="1.2" rx="14"'


def _backdrop(width: int, height: int, mask: str = "sunmask", palms: bool = True) -> str:
    grid_top = height - 78
    vx = width / 2
    lines = [
        f'<line x1="0" y1="{grid_top + (i ** 1.7) * 3.2:.1f}" x2="{width}" y2="{grid_top + (i ** 1.7) * 3.2:.1f}"/>'
        for i in range(1, 9)
    ]
    lines += [
        f'<line x1="{vx}" y1="{grid_top - 30}" x2="{vx + k * 120}" y2="{height}"/>' for k in range(-7, 8)
    ]
    return (
        f'<rect width="{width}" height="{height}" rx="18" fill="url(#sky)"/>'
        f'<circle cx="{width - 160}" cy="{height - 110}" r="120" fill="url(#sun)" opacity=".38" mask="url(#{mask})"/>'
        f'<clipPath id="floor"><rect x="0" y="{grid_top}" width="{width}" height="{height - grid_top}" rx="18"/></clipPath>'
        f'<g clip-path="url(#floor)" stroke="{PINK}" stroke-opacity=".45" stroke-width="1">{"".join(lines)}</g>'
        + (_palms(width, height, grid_top) if palms else "")
    )


def _palm(bx: float, by: float, height: float, lean: float, size: float = 1.0) -> str:
    """Synthwave palm silhouette: a curved, tapered trunk with rings and a crown of drooping fronds,
    dark violet with a pink rim light. (bx, by) is the foot; lean pushes the crown sideways."""
    tx, ty = bx + lean, by - height
    cx, cy = bx + lean * 0.15, by - height * 0.55  # trunk control point: the bend near the foot
    def at(t: float) -> tuple[float, float]:
        u = 1 - t
        return u * u * bx + 2 * u * t * cx + t * t * tx, u * u * by + 2 * u * t * cy + t * t * ty
    left, right = [], []
    steps = 14
    for i in range(steps + 1):
        t = i / steps
        (x0, y0), (x1, y1) = at(max(0, t - 0.01)), at(min(1, t + 0.01))
        dx, dy = x1 - x0, y1 - y0
        n = math.hypot(dx, dy) or 1
        half = (9 - 5 * t) * size / 2
        px, py = -dy / n * half, dx / n * half
        x, y = at(t)
        left.append(f"{x + px:.1f},{y + py:.1f}")
        right.append(f"{x - px:.1f},{y - py:.1f}")
    trunk = f'<polygon points="{" ".join(left + right[::-1])}"/>'
    rings = "".join(
        f'<line x1="{at(t)[0] - 4 * size:.1f}" y1="{at(t)[1]:.1f}" x2="{at(t)[0] + 4 * size:.1f}" y2="{at(t)[1] + 1.5:.1f}"/>'
        for t in (i / 12 for i in range(1, 12))
    )
    fronds = []
    for angle, length in ((-170, 78), (-145, 70), (-118, 52), (-90, 40), (-62, 54), (-35, 72), (-8, 80), (150, 46), (30, 48)):
        a = math.radians(angle)
        L = length * size
        ex, ey = tx + math.cos(a) * L, ty + math.sin(a) * L + L * 0.45  # tips droop under their own weight
        mx, my = tx + math.cos(a) * L * 0.55, ty + math.sin(a) * L * 0.55 - L * 0.08
        nx, ny = -math.sin(a) * 7 * size, math.cos(a) * 7 * size
        fronds.append(f'<path d="M{tx:.1f},{ty:.1f} Q{mx + nx:.1f},{my + ny:.1f} {ex:.1f},{ey:.1f} '
                      f'Q{mx - nx * 0.2:.1f},{my - ny * 0.2 + 6 * size:.1f} {tx:.1f},{ty:.1f}Z"/>')
        # a row of leaflets hanging off each frond
        for k in range(1, 5):
            t = k / 5
            fx = (1 - t) ** 2 * tx + 2 * (1 - t) * t * (mx + nx * .4) + t * t * ex
            fy = (1 - t) ** 2 * ty + 2 * (1 - t) * t * (my + ny * .4) + t * t * ey
            fronds.append(f'<path d="M{fx:.1f},{fy:.1f} l{-math.sin(a) * 3 * size:.1f},{9 * size * (1 - t * .4):.1f}" '
                          f'stroke-width="{2.2 * size:.1f}" fill="none" stroke-linecap="round"/>')
    return (
        f'<g fill="#12061F" stroke="#12061F">{trunk}{"".join(fronds)}</g>'
        f'<g stroke="#2A0F3D" stroke-width="1.2">{rings}</g>'
        f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{5 * size:.1f}" fill="#12061F"/>'
    )


def _palms(width: int, height: int, horizon: float) -> str:
    """Palm silhouettes at the edges: on the cards a tall pair on the right and a smaller pair on the left,
    all leaning in; on short banners only the right-edge palm."""
    scale = min(1.0, height / 600)
    tall = _palm(width - 26, horizon + 12, 230 * scale + 60, -40, scale + .05)
    if height < 400:
        return f'<g opacity=".92">{tall}</g>'
    return (
        f'<g opacity=".78">{_palm(width - 78, horizon + 16, 170 * scale + 40, -22, scale * .78)}'
        f'{_palm(70, horizon + 16, 150 * scale + 40, 20, scale * .72)}</g>'
        f'<g opacity=".92">{tall}{_palm(22, horizon + 12, 200 * scale + 50, 38, scale * .92)}</g>'
    )


def _police_car(x: float, y: float, scale: float = 1.0) -> str:
    """Side view of a generic black-and-white patrol car with a flashing red/blue light bar, headlight beam,
    neon underglow and speed streaks. (x, y) is the rear wheel's ground point; the car faces right."""
    body = (
        # speed streaks behind the car
        f'<g stroke="{CYAN}" stroke-linecap="round" opacity=".55">'
        '<line x1="-12" y1="-12" x2="-58" y2="-12" stroke-width="2"/>'
        '<line x1="-18" y1="-21" x2="-46" y2="-21" stroke-width="1.5"/>'
        '<line x1="-10" y1="-29" x2="-34" y2="-29" stroke-width="1.2"/></g>'
        # headlight beam and neon underglow
        '<polygon points="132,-16 196,-28 196,-1" fill="#FFF3B0" opacity=".16"/>'
        f'<ellipse cx="66" cy="0" rx="62" ry="3.5" fill="{PINK}" opacity=".55" filter="url(#glow)"/>'
        # cabin, lower body and the white doors
        '<polygon points="30,-21 46,-37 88,-37 104,-21" fill="#0B0918" stroke="#3A1F5C" stroke-width="1"/>'
        '<polygon points="37,-22 49,-34 64,-34 64,-22" fill="#7DD3FC" opacity=".38"/>'
        '<polygon points="68,-22 68,-34 85,-34 96,-22" fill="#7DD3FC" opacity=".38"/>'
        '<path d="M2,-8 L4,-19 Q6,-22 12,-22 L122,-21 Q131,-20 132,-14 L132,-8 Z" fill="#0B0918" '
        f'stroke="{PINK}" stroke-opacity=".7" stroke-width="1"/>'
        '<path d="M36,-21 L98,-21 L98,-9 L36,-9 Z" fill="#E9E6F2"/>'
        '<line x1="66" y1="-21" x2="66" y2="-9" stroke="#0B0918" stroke-width="1"/>'
        # star badge on the front door
        '<polygon points="52,-19 53.4,-16.2 56.4,-15.8 54.2,-13.8 54.8,-10.8 52,-12.3 49.2,-10.8 49.8,-13.8 47.6,-15.8 50.6,-16.2" fill="#C9A227"/>'
        # lights: tail, head, and the light bar on the roof
        '<rect x="1" y="-17" width="4" height="5" rx="1" fill="#FF3B3B"/>'
        '<rect x="128" y="-17" width="5" height="4" rx="1" fill="#FFF7D1"/>'
        '<rect x="56" y="-41" width="22" height="4" rx="1.5" fill="#1A1430"/>'
        '<g class="sirR"><rect x="56" y="-41" width="11" height="4" rx="1.5" fill="#FF2D2D"/>'
        '<circle cx="61" cy="-39" r="9" fill="#FF2D2D" opacity=".45" filter="url(#glow)"/></g>'
        '<g class="sirB"><rect x="67" y="-41" width="11" height="4" rx="1.5" fill="#2D7BFF"/>'
        '<circle cx="73" cy="-39" r="9" fill="#2D7BFF" opacity=".45" filter="url(#glow)"/></g>'
        # wheels
        + "".join(
            f'<circle cx="{wx}" cy="-7" r="9" fill="#050509" stroke="#2A0F3D" stroke-width="1.5"/>'
            f'<circle cx="{wx}" cy="-7" r="3.2" fill="{CYAN}" opacity=".85"/>'
            for wx in (26, 108)
        )
    )
    return f'<g class="cruise" transform="translate({x:.1f},{y:.1f}) scale({scale})">{body}</g>'


def _display_w(text: str, size: float) -> float:
    """Width estimate in the black italic DISPLAY font: Latin ~0.74em; glyphs the font lacks fall back to a
    lighter system face (CJK ~1em, Devanagari ~0.5em); combining marks take no room."""
    total = 0.0
    for ch in text:
        if unicodedata.category(ch) == "Mn":
            continue
        total += size if is_wide(ch) else size * (0.74 if ch.isascii() else 0.52)
    return total


def _fit_w(text: str, size: float, max_px: float) -> str:
    """Cut `text` (with an ellipsis) so its _display_w at `size` fits in max_px."""
    text = " ".join(text.split())
    if _display_w(text, size) <= max_px:
        return text
    while text and _display_w(text + "…", size) > max_px:
        text = text[:-1]
    return text.rstrip() + "…"


def _desc(tx: dict, stats: UserStats) -> str:
    return tx["desc"].format(name=stats.display_name, commits=stats.total_commits, stars=stats.total_stars)


class NeonSunsetTheme(Theme):
    id = "neon_sunset"
    name = "Neon Sunset"
    group = "games"
    description = "HUD de jogo de mundo aberto ao pôr do sol: nível de procurado, saldo, radar e arsenal de linguagens."

    layouts = ("compact", "full")

    width = 800
    height = 440
    full_height = FULL_HEIGHT

    # -------------------------------------------------------------------- pieces

    def _wanted(self, stats: UserStats, tx: dict, lang: str) -> str:
        level = wanted_level(stats)
        out = [f'<text x="760" y="34" text-anchor="end" class="s dim" font-size="11" font-weight="700"{_ls(lang, 3)}>'
               f'{esc(fit(tx["wanted"], 24))}</text>']
        for i in range(5):
            cx = 760 - 13 - (4 - i) * 30
            points = star_points(cx, 60, 13, 5.6)
            if i < level:
                out.append(
                    f'<polygon class="pulse" style="animation-delay:{i * 0.15:.2f}s" points="{points}" '
                    'fill="#FFFFFF" stroke="#FFD166" stroke-width="1.5" filter="url(#glow)"/>'
                )
            else:
                out.append(f'<polygon points="{points}" fill="none" stroke="#FFFFFF" stroke-opacity=".35" stroke-width="1.5"/>')
        return "".join(out)

    def _radar(self, stats: UserStats, tx: dict, lang: str) -> str:
        cx, cy, r = 120, 228, 82
        out = [
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#06121A" fill-opacity=".88" stroke="{CYAN}" stroke-width="2"/>',
            f'<circle cx="{cx}" cy="{cy}" r="{r * .66:.1f}" fill="none" stroke="{CYAN}" stroke-opacity=".25"/>',
            f'<circle cx="{cx}" cy="{cy}" r="{r * .33:.1f}" fill="none" stroke="{CYAN}" stroke-opacity=".25"/>',
            f'<line x1="{cx - r}" y1="{cy}" x2="{cx + r}" y2="{cy}" stroke="{CYAN}" stroke-opacity=".2"/>',
            f'<line x1="{cx}" y1="{cy - r}" x2="{cx}" y2="{cy + r}" stroke="{CYAN}" stroke-opacity=".2"/>',
            f'<path class="sweep" d="{wedge_path(cx, cy, r - 2, 0, 50)}" fill="url(#sw)"/>',
        ]
        activity = stats.recent_activity
        peak = max(activity) if activity else 0
        if peak:
            for i, count in enumerate(activity):
                if not count:
                    continue
                level = count / peak
                x, y = polar(cx, cy, 12 + (r - 18) * level, i / len(activity) * 360)
                out.append(
                    f'<circle class="blip" style="animation-delay:{(i % 7) * 0.25:.2f}s" cx="{x:.1f}" cy="{y:.1f}" '
                    f'r="{2 + 2.5 * level:.1f}" fill="{PINK}"/>'
                )
        else:
            out.append(f'<text x="{cx}" y="{cy + 30}" text-anchor="middle" class="s dim" font-size="10">{esc(tx["no_signal"])}</text>')
        out.append(f'<polygon points="{cx},{cy - 8} {cx + 6},{cy + 6} {cx},{cy + 3} {cx - 6},{cy + 6}" fill="#FFFFFF"/>')
        out.append(
            f'<text x="{cx}" y="{cy + r + 20}" text-anchor="middle" class="s c" font-size="10" font-weight="700"'
            f'{_ls(lang, 2)}>{esc(fit(tx["gps"].format(n=len(activity) or 0), 22))}</text>'
        )
        return "".join(out)

    def _bank(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        lang = opts.lang
        x, y, w = 228, 112, 290
        balance = (stats.total_commits * 250 + stats.total_prs * 500 + stats.total_stars * 1000
                   + stats.followers * 300 + stats.total_code_bytes // 100)
        cash = f"${fmt_int(balance)}"
        size = 30 if len(cash) <= 12 else 24 if len(cash) <= 15 else 19
        out = [
            f'<rect x="{x}" y="{y}" width="{w}" height="226" {PANEL}/>',
            f'<text x="{x + 18}" y="{y + 26}" class="s c" font-size="10" font-weight="700"{_ls(lang, 2)}>{esc(fit(tx["bank"], 28))}</text>',
            f'<text x="{x + 18}" y="{y + 62}" class="d" font-size="{size}" fill="{CASH}" filter="url(#glow)">{esc(cash)}</text>',
        ]
        items = [
            ("commits", tx["commits"], fmt_int(stats.total_commits)),
            ("prs", tx["prs"], fmt_int(stats.total_prs)),
            ("issues", tx["issues"], fmt_int(stats.total_issues)),
            ("stars", tx["stars"], fmt_int(stats.total_stars)),
            ("followers", tx["followers"], fmt_int(stats.followers)),
            ("streak", tx["streak"], tx["n_days"].format(n=stats.streak_days)),
            ("repos", tx["repos"], fmt_int(stats.public_repos)),
            ("forks", tx["forks"], fmt_int(stats.total_forks)),
            ("age", tx["years_town"], str(stats.account_age_years)),
        ]
        items = [i for i in items if opts.show(i[0])][:6]
        for idx, (_, label, value) in enumerate(items):
            col, row = idx % 2, idx // 2
            ix, iy = x + 18 + col * 140, y + 100 + row * 44
            out.append(
                f'<text x="{ix}" y="{iy}" class="s dim" font-size="10" font-weight="700"{_ls(lang, 1.5)}>{esc(fit(label, 16))}</text>'
                f'<text x="{ix}" y="{iy + 22}" class="d w" font-size="18">{esc(value)}</text>'
            )
        return "".join(out)

    def _arsenal(self, stats: UserStats, tx: dict, lang: str) -> str:
        x, y, w = 532, 112, 238
        out = [
            f'<rect x="{x}" y="{y}" width="{w}" height="226" {PANEL}/>',
            f'<text x="{x + 16}" y="{y + 26}" class="s c" font-size="10" font-weight="700"{_ls(lang, 2)}>{esc(fit(tx["arsenal"], 25))}</text>',
        ]
        if not stats.languages:
            out.append(f'<text x="{x + 16}" y="{y + 60}" class="s dim" font-size="12">{esc(fit(tx["arsenal_empty"], 32))}</text>')
        bullets, bw, gap = 12, 6, 3.4
        for i, item in enumerate(stats.languages[:5]):
            ry = y + 50 + i * 36
            filled = segments(item.percentage, bullets)
            out.append(
                f'<rect x="{x + 16}" y="{ry - 4}" width="24" height="24" rx="5" fill="#000" fill-opacity=".35" '
                f'stroke="{esc(item.color)}" stroke-width="2"/>'
                f'<text x="{x + 28}" y="{ry + 13}" text-anchor="middle" class="d w" font-size="12">{i + 1}</text>'
                f'<text x="{x + 50}" y="{ry + 6}" class="s w" font-size="12" font-weight="700">{esc(truncate(item.name, 16))}</text>'
                f'<text x="{x + w - 14}" y="{ry + 6}" text-anchor="end" class="s c" font-size="11" font-weight="700">{item.percentage:.1f}%</text>'
            )
            for b in range(bullets):
                fill = esc(item.color) if b < filled else "#FFFFFF"
                opacity = "1" if b < filled else ".15"
                out.append(
                    f'<rect x="{x + 50 + b * (bw + gap):.1f}" y="{ry + 11}" width="{bw}" height="9" rx="2" '
                    f'fill="{fill}" fill-opacity="{opacity}"/>'
                )
        return "".join(out)

    def _missions(self, stats: UserStats, tx: dict, lang: str) -> str:
        out = []
        for i, repo in enumerate(stats.top_repos[:3]):
            x, y, w = 30 + i * 250, 356, 240
            turf = f" · {truncate(repo.primary_language, 12)}" if repo.primary_language else ""
            out.append(
                f'<rect x="{x}" y="{y}" width="{w}" height="62" {PANEL}/>'
                f'<rect x="{x}" y="{y + 12}" width="4" height="38" rx="2" fill="{PINK}"/>'
                f'<text x="{x + 16}" y="{y + 20}" class="s c" font-size="9" font-weight="700"{_ls(lang, 2)}>{esc(tx["mission"].format(n=i + 1))}</text>'
                f'<text x="{x + 16}" y="{y + 39}" class="d w" font-size="14">{esc(truncate(repo.name, 22))}</text>'
                f'<text x="{x + 16}" y="{y + 54}" class="s dim" font-size="10">'
                f'★ {esc(fmt_compact(repo.stars))}   ⑂ {esc(fmt_compact(repo.forks))}{esc(turf)}</text>'
            )
        return "".join(out)

    # -------------------------------------------------------------------- render

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        if opts.layout == "full":
            return self._render_full(stats, opts)
        return self._render_compact(stats, opts)

    def _render_compact(self, stats: UserStats, opts: RenderOptions) -> str:
        tx, lang = pick(TEXT, opts.lang), opts.lang
        w, h = self.width, self.height
        parts = [DEFS, _backdrop(w, h)]

        name_x = 40
        if opts.show("avatar") and stats.avatar_b64:
            parts.append(
                '<clipPath id="av"><circle cx="68" cy="58" r="30"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="38" y="28" width="60" height="60" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>'
                f'<circle cx="68" cy="58" r="31" fill="none" stroke="{CYAN}" stroke-width="3" filter="url(#glow)"/>'
            )
            name_x = 114
        tag = (opts.custom_title or tx["profile"]).upper()
        handle = " · ".join(p for p in (f"@{stats.username}", stats.location) if p)
        parts.append(
            f'<text x="{name_x}" y="36" class="s p" font-size="10" font-weight="700"{_ls(opts.lang, 3)}>{esc(fit(tag, 30))}</text>'
            f'<text x="{name_x}" y="66" class="d w" font-size="26" filter="url(#glow)">{esc(fit(stats.display_name, 24))}</text>'
            f'<text x="{name_x}" y="86" class="s c" font-size="12" font-weight="600">{esc(fit(handle, 50))}</text>'
        )
        # patrol car cruising in the free strip between the name and the wanted stars, when the name leaves room
        name_end = name_x + max(_display_w(fit(stats.display_name, 24), 26), len(fit(handle, 50)) * 6.6)
        car_x = max(name_end + 70, 330)
        if car_x + 0.75 * 196 <= 575:
            parts.append(_police_car(car_x, 100, 0.75))
        parts.append(self._wanted(stats, tx, lang))
        parts.append(self._radar(stats, tx, lang))
        parts.append(self._bank(stats, opts, tx))
        if opts.show("languages"):
            parts.append(self._arsenal(stats, tx, lang))
        if opts.show("top_repos"):
            parts.append(self._missions(stats, tx, lang))
        return svg_document(w, h, "".join(parts), style=STYLE, title=tx["title"].format(user=stats.username),
                            desc=_desc(tx, stats))

    # -------------------------------------------------------------------- full

    def _bank_full(self, stats: UserStats, opts: RenderOptions, y: float, h: float, tx: dict) -> str:
        lang = opts.lang
        x, w = 228, 290
        balance = (stats.total_commits * 250 + stats.total_prs * 500 + stats.total_stars * 1000
                   + stats.followers * 300 + stats.total_code_bytes // 100)
        cash = f"${fmt_int(balance)}"
        size = 30 if len(cash) <= 12 else 24 if len(cash) <= 15 else 19
        out = [
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {PANEL}/>',
            f'<text x="{x + 18}" y="{y + 26}" class="s c" font-size="10" font-weight="700"{_ls(lang, 2)}>{esc(fit(tx["bank"], 28))}</text>',
            f'<text x="{x + 18}" y="{y + 62}" class="d" font-size="{size}" fill="{CASH}" filter="url(#glow)">{esc(cash)}</text>',
        ]
        items = [
            ("commits", tx["commits"], fmt_compact(stats.total_commits)),
            ("prs", tx["prs"], fmt_compact(stats.total_prs)),
            ("issues", tx["issues"], fmt_compact(stats.total_issues)),
            ("stars", tx["stars"], fmt_compact(stats.total_stars)),
            ("forks", tx["forks"], fmt_compact(stats.total_forks)),
            ("repos", tx["repos"], fmt_compact(stats.public_repos)),
            ("followers", tx["crew"], fmt_compact(stats.followers)),
            ("streak", tx["streak"], tx["d_short"].format(n=stats.streak_days)),
            ("age", tx["in_town"], tx["y_short"].format(n=stats.account_age_years)),
        ]
        items = [i for i in items if opts.show(i[0])]
        if not items:
            out.append(f'<text x="{x + 18}" y="{y + 110}" class="s dim" font-size="12">{esc(fit(tx["clean"], 38))}</text>')
        for idx, (_, label, value) in enumerate(items):
            col, row = idx % 3, idx // 3
            ix, iy = x + 18 + col * 92, y + 100 + row * 44
            out.append(
                f'<text x="{ix}" y="{iy}" class="s dim" font-size="10" font-weight="700"{_ls(lang, 1.5)}>{esc(fit(label, 11))}</text>'
                f'<text x="{ix}" y="{iy + 22}" class="d w" font-size="18">{esc(value)}</text>'
            )
        return "".join(out)

    def _arsenal_full(self, stats: UserStats, y: float, h: float, tx: dict, lang: str) -> str:
        x, w = 532, 238
        out = [
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {PANEL}/>',
            f'<text x="{x + 16}" y="{y + 26}" class="s c" font-size="10" font-weight="700"{_ls(lang, 2)}>{esc(fit(tx["arsenal"], 25))}</text>',
        ]
        if not stats.languages:
            out.append(f'<text x="{x + 16}" y="{y + 60}" class="s dim" font-size="12">{esc(fit(tx["arsenal_empty"], 32))}</text>'
                       f'<text x="{x + 16}" y="{y + 80}" class="s dim" font-size="11">{esc(fit(tx["no_langs"], 34))}</text>')
        bullets, bw, gap = 14, 7, 4.1
        for i, item in enumerate(stats.languages[:5]):
            ry = y + 50 + i * 37
            filled = segments(item.percentage, bullets)
            out.append(
                f'<rect x="{x + 16}" y="{ry - 4}" width="24" height="24" rx="5" fill="#000" fill-opacity=".35" '
                f'stroke="{esc(item.color)}" stroke-width="2"/>'
                f'<text x="{x + 28}" y="{ry + 13}" text-anchor="middle" class="d w" font-size="12">{i + 1}</text>'
                f'<text x="{x + 50}" y="{ry + 6}" class="s w" font-size="12" font-weight="700">{esc(truncate(item.name, 16))}</text>'
                f'<text x="{x + w - 14}" y="{ry + 6}" text-anchor="end" class="s c" font-size="11" font-weight="700">{item.percentage:.1f}%</text>'
            )
            for b in range(bullets):
                fill = esc(item.color) if b < filled else "#FFFFFF"
                opacity = "1" if b < filled else ".15"
                out.append(
                    f'<rect x="{x + 50 + b * (bw + gap):.1f}" y="{ry + 11}" width="{bw}" height="9" rx="2" '
                    f'fill="{fill}" fill-opacity="{opacity}"/>'
                )
        return "".join(out)

    def _board(self, stats: UserStats, y: float, h: float, tx: dict, lang: str) -> str:
        x, w = 30, 740
        repos = stats.top_repos[:10]
        heading = fit(tx["most_wanted"], 18)
        sub_x = x + 18 + _display_w(heading, 17) + 14
        out = [
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {PANEL}/>',
            f'<rect x="{x}" y="{y + 14}" width="4" height="22" rx="2" fill="{PINK}"/>',
            f'<text x="{x + 18}" y="{y + 30}" class="d w" font-size="17" filter="url(#glow)">{esc(heading)}</text>',
            f'<text x="{sub_x:.1f}" y="{y + 30}" class="s c" font-size="10" font-weight="700"{_ls(lang, 2)}>'
            f'{esc(fit(tx["top_missions"].format(n=len(repos) or 10), 26))}</text>',
            f'<text x="{x + w - 18}" y="{y + 30}" text-anchor="end" class="s dim" font-size="10" font-weight="700"'
            f'{_ls(lang, 2)}>{esc(fit(tx["bounty"], 34))}</text>',
        ]
        if not repos:
            out.append(
                f'<text x="{x + w / 2}" y="{y + h / 2}" text-anchor="middle" class="d w" font-size="20">{esc(fit(tx["no_missions"], 40))}</text>'
                f'<text x="{x + w / 2}" y="{y + h / 2 + 26}" text-anchor="middle" class="s c" font-size="12" font-weight="600">'
                f'{esc(fit(tx["quiet"], 100))}</text>'
            )
            return "".join(out)
        hy = y + 56
        cols = ((x + 18, "start", fit(tx["col_rank"], 5)), (x + 70, "start", fit(tx["col_target"], 20)),
                (x + 330, "start", fit(tx["col_turf"], 12)), (x + 446, "start", fit(tx["col_heat"], 16)),
                (x + 650, "end", "★"), (x + w - 18, "end", "⑂"))
        out.extend(
            f'<text x="{cx}" y="{hy}" text-anchor="{anchor}" class="s dim" font-size="9" font-weight="700"{_ls(lang, 2)}>{esc(label)}</text>'
            for cx, anchor, label in cols
        )
        out.append(f'<line x1="{x + 16}" y1="{hy + 7}" x2="{x + w - 16}" y2="{hy + 7}" stroke="{CYAN}" stroke-opacity=".25"/>')
        top = repos[0].stars + repos[0].forks
        bar_x, bar_w = x + 446, 140
        for i, repo in enumerate(repos):
            ry = hy + 28 + i * 21
            podium = i < 3
            heat = log_score(repo.stars + repo.forks, max(top, 1))
            badge = (
                f'<polygon points="{x + 22},{ry - 13} {x + 54},{ry - 13} {x + 50},{ry + 4} {x + 18},{ry + 4}" '
                + (f'fill="{PINK}"/>' if podium else f'fill="none" stroke="{CYAN}" stroke-opacity=".6"/>')
            )
            turf = (
                f'<circle cx="{x + 334}" cy="{ry - 4}" r="4" fill="{esc(repo.language_color)}"/>'
                f'<text x="{x + 344}" y="{ry}" class="s dim" font-size="11">{esc(truncate(repo.primary_language, 12))}</text>'
                if repo.primary_language else
                f'<text x="{x + 330}" y="{ry}" class="s dim" font-size="11">—</text>'
            )
            out.append(
                f'<g class="rowin" style="animation-delay:{0.2 + i * 0.07:.2f}s">'
                + (f'<rect x="{x + 10}" y="{ry - 16}" width="{w - 20}" height="20" rx="4" fill="{PINK}" fill-opacity=".14"/>' if i == 0 else "")
                + badge
                + f'<text x="{x + 36}" y="{ry}" text-anchor="middle" class="d w" font-size="11">{i + 1:02d}</text>'
                f'<text x="{x + 70}" y="{ry}" class="d {"w" if podium else "c"}" font-size="{14 if podium else 13}">'
                f'{esc(truncate(repo.name, 24))}</text>'
                + turf
                + f'<rect x="{bar_x}" y="{ry - 9}" width="{bar_w}" height="7" rx="3.5" fill="#FFFFFF" fill-opacity=".1"/>'
                f'<rect x="{bar_x}" y="{ry - 9}" width="{max(7, bar_w * heat):.1f}" height="7" rx="3.5" fill="url(#heat)"/>'
                f'<text x="{x + 650}" y="{ry}" text-anchor="end" class="d w" font-size="13">{esc(fmt_compact(repo.stars))}</text>'
                f'<text x="{x + w - 18}" y="{ry}" text-anchor="end" class="s c" font-size="12" font-weight="700">{esc(fmt_compact(repo.forks))}</text>'
                "</g>"
            )
        for i in range(len(repos), 10):
            ry = hy + 28 + i * 21
            out.append(
                f'<g opacity=".35"><polygon points="{x + 22},{ry - 13} {x + 54},{ry - 13} {x + 50},{ry + 4} {x + 18},{ry + 4}" '
                f'fill="none" stroke="#FFFFFF" stroke-dasharray="3 3"/>'
                f'<text x="{x + 36}" y="{ry}" text-anchor="middle" class="d w" font-size="11">{i + 1:02d}</text>'
                f'<text x="{x + 70}" y="{ry}" class="s w" font-size="11" font-weight="700"{_ls(lang, 2)}>{esc(fit(tx["locked"], 34))}</text>'
                f'<rect x="{bar_x}" y="{ry - 9}" width="{bar_w}" height="7" rx="3.5" fill="#FFFFFF" fill-opacity=".25"/></g>'
            )
        return "".join(out)

    def _heat_panel(self, stats: UserStats, y: float, h: float, tx: dict, lang: str) -> str:
        x, w = 30, 262
        out = [
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {PANEL}/>',
            f'<text x="{x + 16}" y="{y + 24}" class="s c" font-size="10" font-weight="700"{_ls(lang, 2)}>{esc(fit(tx["heat_map"], 27))}</text>',
        ]
        gx, gy, cell, gap = x + 36, y + 36, 12, 3
        for d in (0, 2, 4, 6):
            out.append(f'<text x="{x + 16}" y="{gy + d * (cell + gap) + 10}" class="s dim" font-size="9" font-weight="700">'
                       f'{esc(fit(weekday_name(d, lang), 4))}</text>')
        activity = stats.recent_activity
        heat = (("#FFFFFF", ".08"), ("#7B2A8C", "1"), ("#C2257A", "1"), (PINK, "1"), (CYAN, "1"))
        if not any(activity):
            out.extend(
                f'<rect x="{gx + c * (cell + gap)}" y="{gy + r * (cell + gap)}" width="{cell}" height="{cell}" rx="2" '
                f'fill="#FFFFFF" fill-opacity=".08"/>'
                for c in range(13) for r in range(7)
            )
            pill = max(100, text_units(tx["no_signal"]) * 9 + 24)
            out.append(
                f'<rect x="{gx + 98 - pill / 2:.1f}" y="{gy + 41}" width="{pill:.1f}" height="22" rx="11" fill="#0E051E" stroke="{PINK}"/>'
                f'<text x="{gx + 98}" y="{gy + 56}" text-anchor="middle" class="s p" font-size="10" font-weight="700"{_ls(lang, 2)}>'
                f'{esc(tx["no_signal"])}</text>'
            )
            return "".join(out)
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
            fill, opacity = heat[0 if count == 0 else min(4, 1 + int(3 * count / peak))]
            out.append(
                f'<rect x="{gx + col * (cell + gap)}" y="{gy + day.weekday() * (cell + gap)}" width="{cell}" '
                f'height="{cell}" rx="2" fill="{fill}" fill-opacity="{opacity}"/>'
            )
        return "".join(out)

    def _patrol_panel(self, stats: UserStats, y: float, h: float, tx: dict, lang: str) -> str:
        x, w = 306, 222
        totals = stats.weekday_totals if len(stats.weekday_totals) == 7 else [0] * 7
        top = max(totals)
        out = [
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {PANEL}/>',
            f'<text x="{x + 16}" y="{y + 24}" class="s c" font-size="10" font-weight="700"{_ls(lang, 2)}>{esc(fit(tx["patrol"], 23))}</text>',
        ]
        base, max_h = y + h - 30, h - 74
        step = (w - 32) / 7
        for d in range(7):
            bx = x + 16 + d * step + 5
            bw = step - 10
            ratio = totals[d] / top if top else 0
            bh = max(3, max_h * ratio)
            is_peak = bool(top) and totals[d] == top
            out.append(
                f'<rect x="{bx:.1f}" y="{base - max_h}" width="{bw:.1f}" height="{max_h}" rx="3" fill="#FFFFFF" fill-opacity=".06"/>'
                f'<rect class="grow" style="animation-delay:{0.4 + d * 0.06:.2f}s" x="{bx:.1f}" y="{base - bh:.1f}" '
                f'width="{bw:.1f}" height="{bh:.1f}" rx="3" fill="{"url(#heat)" if is_peak else CYAN}" '
                f'fill-opacity="{1 if is_peak else .55}"{" filter=\"url(#glow)\"" if is_peak else ""}/>'
                f'<text x="{bx + bw / 2:.1f}" y="{base + 16}" text-anchor="middle" class="s {"p" if is_peak else "dim"}" '
                f'font-size="10" font-weight="700">{esc(fit(weekday_name(d, lang), 4))}</text>'
            )
        return "".join(out)

    def _rap_sheet(self, stats: UserStats, opts: RenderOptions, y: float, h: float, tx: dict) -> str:
        x, w, lang = 542, 228, opts.lang
        totals = stats.weekday_totals if len(stats.weekday_totals) == 7 else [0] * 7
        peak_day = weekday_name(max(range(7), key=lambda d: totals[d]), lang).upper() if any(totals) else "—"
        active = sum(1 for d in stats.recent_activity if d > 0)
        items = [
            ("streak", tx["best_streak"], tx["n_days"].format(n=stats.longest_streak_days)),
            ("activity", tx["crimes"], fmt_int(stats.contributions_last_year)),
            ("activity", tx["fav_day"], peak_day),
            ("activity", tx["active_days"], f"{active}/{len(stats.recent_activity)}" if stats.recent_activity else "0"),
        ]
        items = [i for i in items if opts.show(i[0])]
        if not items:
            return ""
        out = [
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" {PANEL}/>',
            f'<text x="{x + 16}" y="{y + 24}" class="s c" font-size="10" font-weight="700"{_ls(lang, 2)}>{esc(fit(tx["rap"], 23))}</text>',
        ]
        for i, (_, label, value) in enumerate(items):
            iy = y + 52 + i * 26
            out.append(
                f'<text x="{x + 16}" y="{iy}" class="s dim" font-size="10" font-weight="700"{_ls(lang, 1.5)}>{esc(fit(label, 14))}</text>'
                f'<text x="{x + w - 16}" y="{iy}" text-anchor="end" class="d w" font-size="15">{esc(value)}</text>'
            )
        return "".join(out)

    def _render_full(self, stats: UserStats, opts: RenderOptions) -> str:
        tx, lang = pick(TEXT, opts.lang), opts.lang
        w, h = self.width, self.full_height
        parts = [DEFS, FULL_DEFS, _backdrop(w, h, "sunmaskf")]
        name_x = 40
        if opts.show("avatar") and stats.avatar_b64:
            parts.append(
                '<clipPath id="av"><circle cx="68" cy="58" r="30"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="38" y="28" width="60" height="60" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>'
                f'<circle cx="68" cy="58" r="31" fill="none" stroke="{CYAN}" stroke-width="3" filter="url(#glow)"/>'
            )
            name_x = 114
        tag = (opts.custom_title or tx["profile"]).upper()
        handle = " · ".join(p for p in (f"@{stats.username}", stats.location, stats.company) if p)
        parts.append(
            f'<text x="{name_x}" y="36" class="s p" font-size="10" font-weight="700"{_ls(opts.lang, 3)}>{esc(fit(tag, 30))}</text>'
            f'<text x="{name_x}" y="66" class="d w" font-size="26" filter="url(#glow)">{esc(fit(stats.display_name, 24))}</text>'
            f'<text x="{name_x}" y="86" class="s c" font-size="12" font-weight="600">{esc(fit(handle, 56))}</text>'
        )
        parts.append(self._wanted(stats, tx, lang))
        parts.append(self._radar(stats, tx, lang))
        parts.append(self._bank_full(stats, opts, 112, 236, tx))
        if opts.show("languages"):
            parts.append(self._arsenal_full(stats, 112, 236, tx, lang))
        if opts.show("top_repos"):
            parts.append(self._board(stats, 364, 282, tx, lang))
        if opts.show("activity"):
            parts.append(self._heat_panel(stats, 662, 152, tx, lang))
            parts.append(self._patrol_panel(stats, 662, 152, tx, lang))
        parts.append(self._rap_sheet(stats, opts, 662, 152, tx))
        parts.append(_police_car(250, h - 14))  # patrol car on the neon grid under the panels
        return svg_document(w, h, "".join(parts), style=STYLE + FULL_STYLE, title=tx["title"].format(user=stats.username),
                            desc=_desc(tx, stats) + tx["desc_top"].format(n=min(10, len(stats.top_repos))))

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        w, h = self.width, 220
        size = 40 if _display_w(title, 40) <= 740 else 32
        title_fit = _fit_w(title, size, 740)
        body = (
            DEFS + _backdrop(w, h)
            + f'<text x="{w / 2}" y="98" text-anchor="middle" class="d w" font-size="{size}" filter="url(#glow)">{esc(title_fit)}</text>'
            + f'<text x="{w / 2}" y="134" text-anchor="middle" class="s c" font-size="14" font-weight="600">{esc(fit(detail, 90))}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = 560, 64
        text = tx["visitor"] + _fit_w(label, 15, max(80, 480 - _display_w(tx["visitor"], 15)))
        body = (
            DEFS
            + f'<rect width="{w}" height="{h}" rx="14" fill="url(#sky)"/>'
            + f'<circle cx="34" cy="32" r="16" fill="#06121A" stroke="{CYAN}" stroke-width="2"/>'
            + f'<circle class="blip" cx="34" cy="32" r="5" fill="{PINK}"/>'
            + f'<text x="62" y="38" class="d w" font-size="15" filter="url(#glow)">{esc(text)}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=text)
