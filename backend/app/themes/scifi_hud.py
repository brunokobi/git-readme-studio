"""Tactical ops console: a riveted gunmetal board under a desk lamp, amber analog dials, a clipped paper
telemetry sheet, a target list with fader knobs and nixie tubes. Theme id kept as scifi_hud for old URLs."""

import math
import unicodedata
from datetime import date, datetime, timedelta, timezone

from ..i18n import fit as fit_units
from ..i18n import is_wide, pick, weekday_name
from ..models import UserStats
from .base import fit_name, name_of, name_width  # never cut the owner's name or login
from .base import MONO, SANS, RenderOptions, Theme, esc, fmt_compact, fmt_int, log_score, segments, svg_document

AMBER = "#F28C28"
AMBER_SOFT = "#E0A060"
TEAL = "#6FB7C4"
STEEL = "#A9BAB3"
FG = "#E6E1D3"
DIM = "#7D857F"
GREEN = "#4ADE80"
EDGE_HI = "#48514B"
EDGE_LO = "#090B0A"
EMPTY = "#2A302C"
PAPER_INK = "#2A2823"
PAPER_DIM = "#716A5B"
PALE = "#CFC7B4"

STYLE = (
    f".m{{font-family:{MONO}}}.s{{font-family:{SANS}}}"
    f".a{{fill:{AMBER}}}.as{{fill:{AMBER_SOFT}}}.tl{{fill:{TEAL}}}.st{{fill:{STEEL}}}.t{{fill:{FG}}}.dim{{fill:{DIM}}}"
    f".g{{fill:{GREEN}}}.ink{{fill:{PAPER_INK}}}.inkd{{fill:{PAPER_DIM}}}"
    ".gauge{animation:gauge 1.4s ease-out both}@keyframes gauge{from{stroke-dashoffset:75}to{stroke-dashoffset:0}}"
    ".charge{animation:charge .25s steps(1) both}@keyframes charge{from{opacity:0}to{opacity:1}}"
    ".ping{animation:ping 2.4s ease-in-out infinite}@keyframes ping{50%{opacity:.3}}"
    ".led{animation:led 3s ease-in-out infinite}@keyframes led{0%,100%{opacity:1}60%{opacity:.35}}"
    ".rise{transform-box:fill-box;transform-origin:bottom;animation:rise .8s ease-out both}"
    "@keyframes rise{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
    ".nx{animation:nx 4s steps(1) infinite}@keyframes nx{0%,92%,96%,100%{opacity:1}94%{opacity:.55}}"
)

HEAT = ("#26211B", "#5A3414", "#9A5418", "#D9761F", "#FFA040")

# Every human-readable string of the theme, per language (see app/i18n.py).
TEXT = {
    "en": {
        "visor": "TACTICAL VIEWER", "pilot": "PILOT", "debrief": "DEBRIEF", "command": "OPERATIONS COMMAND", "team": "ALPHA TEAM", "status": "STATUS", "online": "ONLINE", "agent": "AGENT", "sector": "SECTOR_{loc}", "rank": "RANK", "ranks": {"eagle": "EAGLE", "supreme": "SUPREME", "global": "GLOBAL"},
        "unknown": "UNKNOWN", "defense": "DEFENSE", "shield_pr": "SHIELD · PR RATIO", "hull_cons": "HULL · CONSISTENCY",
        "integrity": "INTEGRITY", "arsenal": "ARSENAL // STACK", "no_weapons": "NO WEAPONS ONLINE",
        "telemetry": "TELEMETRY", "commits": "COMMITS", "stars": "STARS", "prs": "PULL REQS", "issues": "ISSUES",
        "forks": "FORKS", "crew": "CREW", "streak": "STREAK", "fleet": "FLEET", "service": "SERVICE",
        "days": "{n} D", "years": "{n} Y", "targets": "PRIORITY TARGETS", "no_targets": "NO TARGETS ACQUIRED",
        "grid": "DEFENSE GRID", "shield": "SHIELD", "pr_ratio": "PR RATIO", "hull": "HULL", "consist": "CONSIST.",
        "reactor": "REACTOR", "output": "OUTPUT", "offline": "SYSTEMS OFFLINE", "no_link": "NO TELEMETRY LINK",
        "acquisition": "TARGET ACQUISITION // TOP 10", "locked_one": "{n} CONTACT LOCKED",
        "locked_many": "{n} CONTACTS LOCKED", "clear": "SECTOR CLEAR // AWAITING FIRST REPOSITORY",
        "col_id": "ID", "col_name": "DESIGNATION", "col_threat": "THREAT LEVEL", "col_stars": "★ STARS",
        "col_forks": "⑂ FORKS", "col_class": "CLASS", "no_contact": "-- NO CONTACT --",
        "sweep": "SENSOR SWEEP // 12 WEEKS", "no_sensor": "NO SENSOR DATA", "low": "LOW", "high": "HIGH",
        "longest": "LONGEST BURN", "current": "CURRENT BURN", "sorties": "SORTIES / YR", "peak": "PEAK CYCLE",
        "alert": "⚠ ALERT", "visitor": "CONTACT DETECTED // ORIGIN: ",
        "title": "GitHub stats of @{user}", "desc": "{name}: {commits} commits, {stars} stars",
        "desc_full": "{name}: top {n} repositories, {commits} commits, {stars} stars",
        "wd": ("M", "T", "W", "T", "F", "S", "S"),
    },
    "pt": {
        "visor": "VISOR TÁTICO", "pilot": "PILOTO", "debrief": "RELATÓRIO", "command": "COMANDO DE OPERAÇÕES", "team": "EQUIPE ALFA", "status": "STATUS", "online": "ONLINE", "agent": "AGENTE", "sector": "SETOR_{loc}", "rank": "PATENTE", "ranks": {"eagle": "ÁGUIA", "supreme": "SUPREMO", "global": "GLOBAL"},
        "unknown": "DESCONHECIDO", "defense": "DEFESA", "shield_pr": "ESCUDO · TAXA DE PR",
        "hull_cons": "CASCO · CONSTÂNCIA", "integrity": "INTEGRIDADE", "arsenal": "ARSENAL // STACK",
        "no_weapons": "NENHUMA ARMA ATIVA", "telemetry": "TELEMETRIA", "commits": "COMMITS", "stars": "ESTRELAS",
        "prs": "PULL REQS", "issues": "ISSUES", "forks": "FORKS", "crew": "TRIPULAÇÃO", "streak": "SEQUÊNCIA",
        "fleet": "FROTA", "service": "SERVIÇO", "days": "{n} D", "years": "{n} A",
        "targets": "ALVOS PRIORITÁRIOS", "no_targets": "NENHUM ALVO ADQUIRIDO", "grid": "GRADE DE DEFESA",
        "shield": "ESCUDO", "pr_ratio": "TAXA PR", "hull": "CASCO", "consist": "CONSTÂNC.", "reactor": "REATOR",
        "output": "POTÊNCIA", "offline": "SISTEMAS DESLIGADOS", "no_link": "SEM LINK DE TELEMETRIA",
        "acquisition": "AQUISIÇÃO DE ALVOS // TOP 10", "locked_one": "{n} CONTATO TRAVADO",
        "locked_many": "{n} CONTATOS TRAVADOS", "clear": "SETOR LIMPO // AGUARDANDO O PRIMEIRO REPOSITÓRIO",
        "col_id": "ID", "col_name": "DESIGNAÇÃO", "col_threat": "NÍVEL DE AMEAÇA", "col_stars": "★ ESTR.",
        "col_forks": "⑂ FORKS", "col_class": "CLASSE", "no_contact": "-- SEM CONTATO --",
        "sweep": "VARREDURA // 12 SEMANAS", "no_sensor": "SEM DADOS DOS SENSORES", "low": "MENOS", "high": "MAIS",
        "longest": "MAIOR QUEIMA", "current": "QUEIMA ATUAL", "sorties": "MISSÕES / ANO", "peak": "CICLO DE PICO",
        "alert": "⚠ ALERTA", "visitor": "CONTATO DETECTADO // ORIGEM: ",
        "title": "Estatísticas do GitHub de @{user}", "desc": "{name}: {commits} commits, {stars} estrelas",
        "desc_full": "{name}: top {n} repositórios, {commits} commits, {stars} estrelas",
        "wd": ("S", "T", "Q", "Q", "S", "S", "D"),
    },
    "de": {
        "visor": "TAKTISCHES VISIER", "pilot": "PILOT", "debrief": "EINSATZBERICHT", "command": "EINSATZKOMMANDO", "team": "TEAM ALPHA", "status": "STATUS", "online": "ONLINE", "agent": "AGENT", "sector": "SEKTOR_{loc}", "rank": "RANG", "ranks": {"eagle": "ADLER", "supreme": "SUPREME", "global": "GLOBAL"},
        "unknown": "UNBEKANNT", "defense": "ABWEHR", "shield_pr": "SCHILD · PR-QUOTE", "hull_cons": "HÜLLE · KONSTANZ",
        "integrity": "INTEGRITÄT", "arsenal": "ARSENAL // STACK", "no_weapons": "KEINE WAFFEN AKTIV",
        "telemetry": "TELEMETRIE", "commits": "COMMITS", "stars": "STERNE", "prs": "PULL REQS", "issues": "ISSUES",
        "forks": "FORKS", "crew": "CREW", "streak": "SERIE", "fleet": "FLOTTE", "service": "DIENST",
        "days": "{n} T", "years": "{n} J", "targets": "PRIMÄRZIELE", "no_targets": "KEINE ZIELE ERFASST",
        "grid": "ABWEHRGITTER", "shield": "SCHILD", "pr_ratio": "PR-QUOTE", "hull": "HÜLLE", "consist": "KONSTANZ",
        "reactor": "REAKTOR", "output": "LEISTUNG", "offline": "SYSTEME OFFLINE",
        "no_link": "KEINE TELEMETRIE-VERBINDUNG", "acquisition": "ZIELERFASSUNG // TOP 10",
        "locked_one": "{n} KONTAKT ERFASST", "locked_many": "{n} KONTAKTE ERFASST",
        "clear": "SEKTOR FREI // WARTE AUF ERSTES REPOSITORY", "col_id": "ID", "col_name": "BEZEICHNUNG",
        "col_threat": "BEDROHUNG", "col_stars": "★ STERNE", "col_forks": "⑂ FORKS", "col_class": "KLASSE",
        "no_contact": "-- KEIN KONTAKT --", "sweep": "SENSORSCAN // 12 WOCHEN", "no_sensor": "KEINE SENSORDATEN",
        "low": "WENIG", "high": "VIEL", "longest": "REKORDSCHUB", "current": "AKT. SCHUB", "sorties": "EINSÄTZE / J",
        "peak": "SPITZENZYKLUS", "alert": "⚠ ALARM", "visitor": "KONTAKT ERFASST // HERKUNFT: ",
        "title": "GitHub-Statistiken von @{user}", "desc": "{name}: {commits} Commits, {stars} Sterne",
        "desc_full": "{name}: Top {n} Repositories, {commits} Commits, {stars} Sterne",
        "wd": ("M", "D", "M", "D", "F", "S", "S"),
    },
    "hi": {
        "visor": "सामरिक वाइज़र", "pilot": "पायलट", "debrief": "ब्रीफ़िंग", "command": "ऑपरेशन कमांड", "team": "अल्फ़ा दल", "status": "स्थिति", "online": "ऑनलाइन", "agent": "एजेंट", "sector": "सेक्टर_{loc}", "rank": "रैंक", "ranks": {"eagle": "ईगल", "supreme": "सुप्रीम", "global": "ग्लोबल"},
        "unknown": "अज्ञात", "defense": "रक्षा", "shield_pr": "कवच · PR अनुपात", "hull_cons": "ढांचा · निरंतरता",
        "integrity": "अखंडता", "arsenal": "शस्त्रागार // स्टैक", "no_weapons": "कोई हथियार सक्रिय नहीं",
        "telemetry": "टेलीमेट्री", "commits": "कमिट", "stars": "स्टार", "prs": "पुल रिक्वेस्ट", "issues": "इश्यू",
        "forks": "फ़ोर्क", "crew": "दल", "streak": "स्ट्रीक", "fleet": "बेड़ा", "service": "सेवा",
        "days": "{n} दिन", "years": "{n} वर्ष", "targets": "प्राथमिक लक्ष्य", "no_targets": "कोई लक्ष्य नहीं मिला",
        "grid": "रक्षा ग्रिड", "shield": "कवच", "pr_ratio": "PR अनुपात", "hull": "ढांचा", "consist": "निरंतरता",
        "reactor": "रिएक्टर", "output": "आउटपुट", "offline": "सिस्टम ऑफ़लाइन", "no_link": "टेलीमेट्री लिंक नहीं",
        "acquisition": "लक्ष्य अधिग्रहण // टॉप 10", "locked_one": "{n} संपर्क लॉक", "locked_many": "{n} संपर्क लॉक",
        "clear": "सेक्टर साफ़ // पहली रिपॉज़िटरी की प्रतीक्षा", "col_id": "क्र.", "col_name": "पदनाम",
        "col_threat": "ख़तरे का स्तर", "col_stars": "★ स्टार", "col_forks": "⑂ फ़ोर्क", "col_class": "वर्ग",
        "no_contact": "-- कोई संपर्क नहीं --", "sweep": "सेंसर स्वीप // 12 हफ़्ते", "no_sensor": "सेंसर डेटा नहीं",
        "low": "कम", "high": "ज़्यादा", "longest": "अधि. बर्न", "current": "अभी बर्न", "sorties": "उड़ानें / वर्ष",
        "peak": "शिखर चक्र", "alert": "⚠ चेतावनी", "visitor": "संपर्क मिला // स्रोत: ",
        "title": "@{user} के GitHub आँकड़े", "desc": "{name}: {commits} कमिट, {stars} स्टार",
        "desc_full": "{name}: टॉप {n} रिपॉज़िटरी, {commits} कमिट, {stars} स्टार",
        "wd": ("सो", "मं", "बु", "गु", "शु", "श", "र"),
    },
    "zh": {
        "visor": "战术目镜", "pilot": "驾驶员", "debrief": "简报", "command": "作战指挥部", "team": "阿尔法小队", "status": "状态", "online": "在线", "agent": "特工", "sector": "扇区_{loc}", "rank": "军衔", "ranks": {"eagle": "雄鹰", "supreme": "至尊", "global": "全球"}, "unknown": "未知",
        "defense": "防御", "shield_pr": "护盾 · PR 比率", "hull_cons": "船体 · 稳定度", "integrity": "完整度",
        "arsenal": "武器库 // 技术栈", "no_weapons": "无武器在线", "telemetry": "遥测", "commits": "提交",
        "stars": "星标", "prs": "拉取请求", "issues": "议题", "forks": "复刻", "crew": "船员", "streak": "连续",
        "fleet": "舰队", "service": "服役", "days": "{n} 天", "years": "{n} 年", "targets": "优先目标",
        "no_targets": "未锁定目标", "grid": "防御网格", "shield": "护盾", "pr_ratio": "PR 比率", "hull": "船体",
        "consist": "稳定度", "reactor": "反应堆", "output": "输出", "offline": "系统离线", "no_link": "遥测链路中断",
        "acquisition": "目标获取 // 前 10", "locked_one": "已锁定 {n} 个接触", "locked_many": "已锁定 {n} 个接触",
        "clear": "扇区安全 // 等待首个仓库", "col_id": "编号", "col_name": "代号", "col_threat": "威胁等级",
        "col_stars": "★ 星标", "col_forks": "⑂ 复刻", "col_class": "类别", "no_contact": "-- 无接触 --",
        "sweep": "传感器扫描 // 12 周", "no_sensor": "无传感器数据", "low": "低", "high": "高",
        "longest": "最长燃烧", "current": "当前燃烧", "sorties": "年度出击", "peak": "峰值周期",
        "alert": "⚠ 警报", "visitor": "检测到接触 // 来源：",
        "title": "@{user} 的 GitHub 统计", "desc": "{name}：{commits} 次提交，{stars} 个星标",
        "desc_full": "{name}：前 {n} 个仓库，{commits} 次提交，{stars} 个星标",
        "wd": ("一", "二", "三", "四", "五", "六", "日"),
    },
    "ja": {
        "visor": "戦術バイザー", "pilot": "パイロット", "debrief": "報告", "command": "作戦司令部", "team": "アルファ班", "status": "状態", "online": "オンライン", "agent": "エージェント", "sector": "セクター_{loc}", "rank": "階級", "ranks": {"eagle": "イーグル", "supreme": "シュプリーム", "global": "グローバル"},
        "unknown": "不明", "defense": "防御", "shield_pr": "シールド · PR比率", "hull_cons": "船体 · 継続性",
        "integrity": "健全性", "arsenal": "兵装 // スタック", "no_weapons": "兵装オフライン", "telemetry": "テレメトリ",
        "commits": "コミット", "stars": "スター", "prs": "プルリク", "issues": "イシュー", "forks": "フォーク",
        "crew": "乗員", "streak": "連続", "fleet": "艦隊", "service": "軍歴", "days": "{n} 日", "years": "{n} 年",
        "targets": "優先目標", "no_targets": "目標未捕捉", "grid": "防御グリッド", "shield": "シールド",
        "pr_ratio": "PR比率", "hull": "船体", "consist": "継続性", "reactor": "リアクター", "output": "出力",
        "offline": "システム停止", "no_link": "テレメトリ途絶", "acquisition": "目標捕捉 // トップ10",
        "locked_one": "{n} 件ロックオン", "locked_many": "{n} 件ロックオン",
        "clear": "セクター安全 // 最初のリポジトリを待機中", "col_id": "番号", "col_name": "識別名",
        "col_threat": "脅威レベル", "col_stars": "★ スター", "col_forks": "⑂ フォーク", "col_class": "分類",
        "no_contact": "-- 反応なし --", "sweep": "センサー走査 // 12週", "no_sensor": "センサーデータなし",
        "low": "少", "high": "多", "longest": "最長噴射", "current": "現在噴射", "sorties": "年間出撃",
        "peak": "ピーク周期", "alert": "⚠ 警告", "visitor": "接触を検知 // 発信源: ",
        "title": "@{user} の GitHub 統計", "desc": "{name}: コミット {commits}、スター {stars}",
        "desc_full": "{name}: トップ {n} リポジトリ、コミット {commits}、スター {stars}",
        "wd": ("月", "火", "水", "木", "金", "土", "日"),
    },
}

NO_SPACING = ("hi", "zh", "ja")  # letter-spacing breaks Devanagari conjuncts and looks wrong in CJK


def _ls(lang: str, value: float) -> str:
    """letter-spacing attribute, dropped for scripts where tracking hurts."""
    return "" if lang in NO_SPACING else f' letter-spacing="{value:g}"'


def _px(text: str, size: float, mono: bool = True, spacing: float = 0.0) -> float:
    """Approximate rendered width: wide (CJK) glyphs ~1em, combining marks 0."""
    total = 0.0
    for c in text:
        if unicodedata.category(c) == "Mn":
            continue
        if is_wide(c):
            total += size
        elif "\u0900" <= c <= "\u097f":  # Devanagari glyphs run wider than a mono Latin cell
            total += size * 0.8
        elif mono:
            total += size * 0.62
        else:
            total += size * (0.95 if c in "WMmw@%" else 0.7 if c.isupper() or c.isdigit() else 0.3 if c in "il.,:;|!'" else 0.56)
        total += spacing
    return total


def fit(text: str, max_px: float, size: float, mono: bool = True) -> str:
    """Truncate `text` so its approximate rendered width stays under `max_px`."""
    text = " ".join((text or "").split())
    if _px(text, size, mono) <= max_px:
        return text
    while text and _px(text + "…", size, mono) > max_px:
        text = text[:-1]
    return text.rstrip() + "…"


DEFS = (
    "<defs>"
    '<linearGradient id="tmetal" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2D3430"/>'
    '<stop offset="1" stop-color="#191D1B"/></linearGradient>'
    '<pattern id="tbrush" width="8" height="3" patternUnits="userSpaceOnUse">'
    '<rect width="8" height="1" fill="#FFFFFF" opacity=".025"/></pattern>'
    '<radialGradient id="tlamp" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#FFE7BD" stop-opacity=".2"/>'
    '<stop offset=".55" stop-color="#FFC27A" stop-opacity=".06"/><stop offset="1" stop-color="#FFC27A" stop-opacity="0"/></radialGradient>'
    '<linearGradient id="tplate" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#131715"/>'
    '<stop offset="1" stop-color="#1D221F"/></linearGradient>'
    '<linearGradient id="tbezel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5A635C"/>'
    '<stop offset="1" stop-color="#161A18"/></linearGradient>'
    '<radialGradient id="tdial" cx=".5" cy=".45" r=".6"><stop offset="0" stop-color="#3A2A18"/>'
    '<stop offset="1" stop-color="#0D0E0D"/></radialGradient>'
    '<linearGradient id="tpaper" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#EFE9D7"/>'
    '<stop offset="1" stop-color="#DCD3BB"/></linearGradient>'
    '<linearGradient id="tclip" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9AA39C"/>'
    '<stop offset="1" stop-color="#3C433E"/></linearGradient>'
    '<filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="1.8" result="b"/>'
    '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    "</defs>"
)


def _screw(cx: float, cy: float, r: float = 4.5) -> str:
    return (f'<circle cx="{cx:g}" cy="{cy:g}" r="{r:g}" fill="url(#tbezel)" stroke="{EDGE_LO}"/>'
            f'<path d="M{cx - r * .6:.1f},{cy + r * .3:.1f} L{cx + r * .6:.1f},{cy - r * .3:.1f}" stroke="{EDGE_LO}" stroke-width="1.2"/>')


def _board(width: int, height: int) -> str:
    """Gunmetal board: brushed plate, inner bevel, corner screws, status LEDs and the desk lamp glow."""
    w, h = width, height
    return (
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="url(#tmetal)" stroke="{EDGE_LO}" stroke-width="2"/>'
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="url(#tbrush)"/>'
        f'<rect x="8" y="8" width="{w - 16}" height="{h - 16}" rx="10" fill="none" stroke="{EDGE_HI}" stroke-opacity=".55"/>'
        f'<clipPath id="tb"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14"/></clipPath>'
        f'<g clip-path="url(#tb)"><circle cx="{w - 70}" cy="-20" r="300" fill="url(#tlamp)"/></g>'
        + "".join(_screw(x, y) for x, y in ((20, 20), (w - 20, 20), (20, h - 20), (w - 20, h - 20)))
        + f'<circle class="led" cx="40" cy="18" r="2.4" fill="{GREEN}" filter="url(#glow)"/>'
        f'<circle class="led" style="animation-delay:1.3s" cx="{w - 40}" cy="{h - 18}" r="2.4" fill="{GREEN}" filter="url(#glow)"/>'
    )


def _plate(x: float, y: float, w: float, h: float) -> str:
    """Recessed panel with a dark lip on top, a lit edge below and four small screws."""
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="url(#tplate)" stroke="{EDGE_LO}" stroke-width="2"/>'
        f'<path d="M{x + 8},{y + h - .5} H{x + w - 8}" stroke="{EDGE_HI}" stroke-opacity=".7"/>'
        + "".join(_screw(sx, sy, 2.6) for sx, sy in ((x + 9, y + 9), (x + w - 9, y + 9), (x + 9, y + h - 9), (x + w - 9, y + h - 9)))
    )


def _panel(x: float, y: float, w: float, h: float, title: str, lang: str) -> str:
    title = fit(title, w - 44, 11)
    return (_plate(x, y, w, h)
            + f'<text x="{x + 22}" y="{y + 24}" class="m st" font-size="11" font-weight="700"{_ls(lang, 1.5)}>{esc(title)}</text>')


def _dial(cx: float, cy: float, r: float, pct: float, label: str, value: str, sub: str, delay: float, idx: int,
          lang: str, label_px: float) -> tuple[str, str]:
    """Analog gauge: bezel, warm face, ticks, glowing amber arc and a needle that swings in. Returns (svg, css)."""
    pct = max(0.0, min(1.0, pct))
    filled = 75 * pct
    angle = -135 + 270 * pct
    ticks = []
    for k in range(11):
        a = math.radians(-135 + 27 * k)
        inner = r - (11 if k % 5 == 0 else 7 if k % 2 == 0 else 5)
        ticks.append(f'<line x1="{cx + inner * math.sin(a):.1f}" y1="{cy - inner * math.cos(a):.1f}" '
                     f'x2="{cx + (r - 2) * math.sin(a):.1f}" y2="{cy - (r - 2) * math.cos(a):.1f}" '
                     f'stroke="{AMBER}" stroke-opacity="{.9 if k % 5 == 0 else .55}" stroke-width="{1.6 if k % 5 == 0 else 1}"/>')
    arc_r = r - 14
    common = (f'cx="{cx}" cy="{cy}" r="{arc_r}" fill="none" stroke-width="3" pathLength="100" '
              f'transform="rotate(135 {cx} {cy})"')
    svg = (
        f'<circle cx="{cx}" cy="{cy}" r="{r + 6}" fill="url(#tbezel)" stroke="{EDGE_LO}" stroke-width="1.5"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#tdial)" stroke="#000" stroke-opacity=".6"/>'
        + "".join(ticks)
        + f'<circle {common} stroke="{AMBER}" stroke-opacity=".12" stroke-dasharray="75 100"/>'
        f'<circle class="gauge" style="animation-delay:{delay:.2f}s" {common} stroke="{AMBER}" '
        f'stroke-dasharray="{filled:.2f} 200" filter="url(#glow)"/>'
        f'<text x="{cx}" y="{cy + r * .58:.1f}" text-anchor="middle" class="m t" font-size="{11 if r < 40 else 13}" '
        f'font-weight="700">{esc(value)}</text>'
        f'<g transform="rotate({angle:.1f} {cx} {cy})"><g class="nd{idx}" style="transform-origin:{cx}px {cy}px">'
        f'<path d="M{cx - 1.8},{cy + 7} L{cx},{cy - r + 9} L{cx + 1.8},{cy + 7}Z" fill="{AMBER}" filter="url(#glow)"/></g></g>'
        f'<circle cx="{cx}" cy="{cy}" r="4.5" fill="#3A403C" stroke="{AMBER}" stroke-width="1"/>'
        f'<text x="{cx}" y="{cy + r + 22}" text-anchor="middle" class="m a" font-size="11" font-weight="700"{_ls(lang, 1.5)}>'
        f'{esc(fit(label, label_px, 11))}</text>'
        f'<text x="{cx}" y="{cy + r + 35}" text-anchor="middle" class="m dim" font-size="8.5">{esc(fit(sub, label_px, 8.5))}</text>'
    )
    css = (f".nd{idx}{{animation:nd{idx} 1.6s cubic-bezier(.3,1.4,.5,1) {delay:.2f}s both}}"
           f"@keyframes nd{idx}{{from{{transform:rotate({-270 * pct:.1f}deg)}}to{{transform:rotate(0deg)}}}}")
    return svg, css


def _nixie(x: float, y: float, digits: str, size: float = 18) -> str:
    """Row of nixie tubes, one glowing amber digit each."""
    tw, th = size * .8, size * 1.35
    out = []
    for i, d in enumerate(digits):
        tx = x + i * (tw + 2)
        out.append(
            f'<rect x="{tx:.1f}" y="{y}" width="{tw:.1f}" height="{th:.1f}" rx="{tw / 2.4:.1f}" fill="#1A120B" '
            f'stroke="#5C4A36" stroke-width="1"/>'
            f'<path d="M{tx + tw * .3:.1f},{y + 3} V{y + th - 3:.1f} M{tx + tw * .7:.1f},{y + 3} V{y + th - 3:.1f}" '
            f'stroke="{AMBER}" stroke-opacity=".08"/>'
            f'<text class="m nx" style="animation-delay:{i * .7:.1f}s" x="{tx + tw / 2:.1f}" y="{y + th * .74:.1f}" '
            f'text-anchor="middle" font-size="{size:g}" fill="#FFA040" filter="url(#glow)">{esc(d)}</text>'
        )
    return "".join(out)


def _paper(x: float, y: float, w: float, h: float, title: str, lang: str) -> str:
    """Telemetry sheet: torn bottom edge, drop shadow, a binder clip and an inked title."""
    teeth = []
    n = int(w / 9)
    for i in range(n + 1):
        teeth.append(f"{x + w - i * w / n:.1f},{y + h - (0 if i % 2 else 4)}")
    pts = f"{x},{y} {x + w},{y} " + " ".join(teeth)
    title = fit(title, w * .45, 11)
    cx = max(x + w / 2, x + 12 + _px(title, 11, spacing=0 if lang in NO_SPACING else 1) + 10 + 34)
    return (
        f'<polygon points="{pts}" transform="translate(3 4)" fill="#000" opacity=".4"/>'
        f'<polygon points="{pts}" fill="url(#tpaper)"/>'
        f'<rect x="{x + 12}" y="{y + 9}" width="{_px(title, 11, spacing=0 if lang in NO_SPACING else 1) + 10:.1f}" height="17" fill="{PAPER_INK}"/>'
        f'<text x="{x + 17}" y="{y + 21.5}" class="m" fill="#EFE9D7" font-size="11" font-weight="700"{_ls(lang, 1)}>{esc(title)}</text>'
        # binder clip
        f'<path d="M{cx - 11},{y + 2} C{cx - 11},{y - 16} {cx - 3},{y - 22} {cx - 3},{y - 8} '
        f'M{cx + 11},{y + 2} C{cx + 11},{y - 16} {cx + 3},{y - 22} {cx + 3},{y - 8}" fill="none" stroke="#B9C1BB" stroke-width="2"/>'
        f'<polygon points="{cx - 20},{y - 4} {cx + 20},{y - 4} {cx + 16},{y + 12} {cx - 16},{y + 12}" fill="url(#tclip)" stroke="{EDGE_LO}"/>'
    )



# ------------------------------------------------------------------ rank
# Three ranks, from a weighted score of commits, contributions this year, PRs and stars.
RANKS = (("global", 0.85, "#F5C542"), ("supreme", 0.70, "#F28C28"), ("eagle", 0.0, "#CFD6DD"))
RANK_W = 160  # header room taken by the rank block


def rank_of(stats: UserStats) -> str:
    score = (0.30 * log_score(stats.total_commits, 5000) + 0.25 * log_score(stats.contributions_last_year, 1500)
             + 0.20 * log_score(stats.total_prs, 500) + 0.25 * log_score(stats.total_stars, 1000))
    return next(rank for rank, floor, _ in RANKS if score >= floor)


def _insignia(rank: str, cx: float, cy: float, color: str) -> str:
    """Original rank insignia, about 64 x 44: spread wings around a shield (eagle), the same with a laurel and
    two stars (supreme), or a winged globe under a star (global)."""
    wing = "M-9,-5 L-31,-13 L-26,-7 L-33,-4 L-26,0 L-30,4 L-21,5 L-9,5 Z"
    wings = (f'<path d="{wing}" fill="{color}"/><path d="{wing}" fill="{color}" transform="scale(-1,1)"/>'
             f'<path d="M-24,-6 L-12,-2 M-25,0 L-12,2" stroke="#1A1D1B" stroke-width=".9" stroke-opacity=".6"/>'
             f'<path d="M24,-6 L12,-2 M25,0 L12,2" stroke="#1A1D1B" stroke-width=".9" stroke-opacity=".6"/>')
    shield = f'<path d="M-9,-12 h18 v10 q0,10 -9,14 q-9,-4 -9,-14 Z" fill="#1A1D1B" stroke="{color}" stroke-width="1.6"/>'

    def star(x: float, y: float, r: float) -> str:
        pts = " ".join(f"{x + (r if i % 2 == 0 else r * .45) * math.sin(i * math.pi / 5):.1f},"
                       f"{y - (r if i % 2 == 0 else r * .45) * math.cos(i * math.pi / 5):.1f}" for i in range(10))
        return f'<polygon points="{pts}" fill="{color}"/>'

    if rank == "eagle":
        body = wings + shield + star(0, -2, 5)
    elif rank == "supreme":
        laurel = "".join(
            f'<ellipse cx="{side * (6 + k * 3.2):.1f}" cy="{15 - k * 0.6:.1f}" rx="2.6" ry="1.3" fill="{color}" '
            f'transform="rotate({side * (25 + k * 8)} {side * (6 + k * 3.2):.1f} {15 - k * 0.6:.1f})"/>'
            for side in (-1, 1) for k in range(4))
        body = wings + shield + star(0, -2, 5) + star(-7, -18, 3.4) + star(7, -18, 3.4) + laurel
    else:
        globe = (f'<circle r="11" fill="#1A1D1B" stroke="{color}" stroke-width="1.6"/>'
                 f'<ellipse rx="4.6" ry="11" fill="none" stroke="{color}" stroke-width="1"/>'
                 f'<path d="M-11,0 H11 M-9.5,-5.5 H9.5 M-9.5,5.5 H9.5" stroke="{color}" stroke-width=".9"/>')
        body = wings + globe + star(0, -18, 5)
    return f'<g transform="translate({cx:.1f},{cy:.1f})" filter="url(#glow)">{body}</g>'

class SciFiHudTheme(Theme):
    id = "scifi_hud"
    name = "Tactical Ops"
    group = "games"
    description = ("Console de operações táticas: placa de metal rebitada, mostradores analógicos em âmbar, "
                   "telemetria numa folha presa por clipe e alvos prioritários. "
                   "layout=full mostra a aquisição de alvos com o top 10 e a varredura de atividade com tubos nixie.")
    layouts = ("compact", "full")

    width = 800
    height = 440
    full_height = 842
    targets_height = 338  # vertical space the target list takes in the full layout

    def _header(self, stats: UserStats, opts: RenderOptions, tx: dict) -> list[str]:
        w, lang = self.width, opts.lang
        parts = []
        now = datetime.now(timezone.utc)
        debrief = f"{tx['debrief']} // {now.year}.{now.timetuple().tm_yday:03d}"
        name_x = 40
        if opts.show("avatar") and stats.avatar_b64:
            parts.append(
                f'<clipPath id="av"><rect x="38" y="32" width="50" height="50" rx="6"/></clipPath>'
                f'<rect x="34" y="28" width="58" height="58" rx="8" fill="url(#tbezel)" stroke="{EDGE_LO}"/>'
                f'<image href="{esc(stats.avatar_b64)}" x="38" y="32" width="50" height="50" clip-path="url(#av)" '
                'preserveAspectRatio="xMidYMid slice"/>'
                f'<rect x="38" y="32" width="50" height="50" rx="6" fill="none" stroke="{AMBER}" stroke-opacity=".7"/>'
            )
            name_x = 106
        location = "_".join(fit_units(stats.location or tx["unknown"], 22).upper().replace(",", " ").split())
        sector = fit(tx["sector"].format(loc=location), 250, 11)
        right_px = max(_px(debrief, 11), _px(sector, 11)) + 20
        rank = rank_of(stats)
        rank_color = next(c for r, _, c in RANKS if r == rank)
        right_px += RANK_W  # the rank block sits just left of the report lines
        rank_name = tx["ranks"][rank]
        rank_size = 15 if _px(rank_name, 15, mono=False) <= RANK_W - 84 else 12
        title = fit_units((opts.custom_title or tx["visor"]).upper(), 24)
        line = f"{title} / {tx['command']} // {tx['team']}"
        spacing = 0 if lang in NO_SPACING else 1 / 0.62
        name = name_of(stats)
        agent = f"{tx['agent']}_{stats.username.upper()}"
        full_room = w - 40 - right_px - name_x
        agent_px = _px(agent, 12, mono=True) + 4
        if _px(name, 26, mono=False) + 12 + agent_px <= full_room:  # both fit whole
            name_room, agent_room = full_room - agent_px - 12, agent_px
        else:  # the agent tag gives way, the name keeps all the room (never cut)
            name_room, agent_room = full_room, 0
        name_attrs = fit_name(name, name_room, 26, bold=True)
        name_px = min(_px(name, 26, mono=False), name_room)
        status = f"{tx['status']} // "
        parts.append(
            f'<text x="{name_x}" y="46" class="m tl" font-size="11" font-weight="700"{_ls(lang, 1)}>'
            f'{esc(fit(line, w - 40 - right_px - name_x, 11 + spacing))}</text>'
            f'<text x="{name_x}" y="80" class="s a"{name_attrs} font-weight="700" filter="url(#glow)">{esc(name)}</text>'
            + (f'<text x="{name_x + name_px + 12:.1f}" y="78" class="m as" font-size="12" font-weight="700">'
               f'{esc(agent)}</text>' if agent_room else "")
            + _insignia(rank, w - 40 - right_px + 14 + 34, 56, rank_color)
            + f'<text x="{w - 40 - right_px + 14 + 74:.1f}" y="50" class="m tl" font-size="9" font-weight="700"{_ls(lang, 1)}>{esc(tx["rank"])}</text>'
            f'<text x="{w - 40 - right_px + 14 + 74:.1f}" y="70" class="s" font-size="{rank_size}" font-weight="800" fill="{rank_color}" '
            f'filter="url(#glow)">{esc(fit(rank_name, RANK_W - 84, rank_size, mono=False))}</text>'
            + f'<text x="{w - 40}" y="46" text-anchor="end" class="m a" font-size="11" font-weight="700">{esc(debrief)}</text>'
            f'<text x="{w - 40}" y="64" text-anchor="end" class="m a" font-size="11" font-weight="700">{esc(sector)}</text>'
            f'<text x="{w - 40}" y="82" text-anchor="end" class="m g" font-size="11" font-weight="700">'
            f'<tspan class="tl">{esc(status)}</tspan>{esc(tx["online"])}</text>'
            f'<circle class="ping" cx="{w - 46 - _px(status + tx["online"], 11) - 4:.1f}" cy="78" r="3.5" fill="{GREEN}" filter="url(#glow)"/>'
        )
        return parts

    @staticmethod
    def _readout_line(x: float, y: float, label: str, value: str, line_end: float, value_x: float, label_px: float) -> str:
        label = fit(label, label_px, 11)
        start = x + _px(f"[{label}]", 11) + 6
        return (
            f'<text x="{x}" y="{y}" class="m inkd" font-size="11">[{esc(label)}]</text>'
            + (f'<line x1="{start:.1f}" y1="{y - 3}" x2="{line_end:.1f}" y2="{y - 3}" stroke="{PAPER_DIM}" '
               'stroke-opacity=".7" stroke-dasharray="1.5 3"/>' if line_end - start > 6 else "")
            + f'<text x="{value_x}" y="{y}" text-anchor="end" class="m ink" font-size="13" font-weight="700">{esc(value)}</text>'
        )

    @staticmethod
    def _bar(x: float, y: float, cells: int, filled: int, color: str, step: float = 14, cw: float = 11, ch: float = 5,
             delay0: float = 0.2, knob: bool = False) -> str:
        out = []
        for cell in range(cells):
            cx = x + cell * step
            if cell < filled:
                out.append(f'<rect class="charge" style="animation-delay:{delay0 + cell * 0.03:.2f}s" x="{cx:.1f}" y="{y}" '
                           f'width="{cw}" height="{ch}" fill="{color}"/>')
            else:
                out.append(f'<rect x="{cx:.1f}" y="{y}" width="{cw}" height="{ch}" fill="{EMPTY}"/>')
        if knob and filled:
            kx = x + filled * step - (step - cw) / 2 - 3
            out.append(f'<rect class="charge" style="animation-delay:{delay0 + filled * 0.03:.2f}s" x="{kx:.1f}" y="{y - 5}" '
                       f'width="7" height="{ch + 10}" rx="1.5" fill="#C9CFC8" stroke="{EDGE_LO}"/>'
                       f'<rect x="{kx + 1:.1f}" y="{y + ch / 2 - .8:.1f}" width="5" height="1.6" fill="{color}"/>')
        return "".join(out)

    def _languages(self, stats: UserStats, tx: dict, lang: str, x: float, y: float, w: float, h: float) -> str:
        out = [_panel(x, y, w, h, tx["arsenal"], lang)]
        if not stats.languages:
            out.append(f'<text x="{x + 22}" y="{y + 56}" class="m dim" font-size="12">{esc(tx["no_weapons"])}</text>')
        cells = int((w - 92) / 14)
        for i, lng in enumerate(stats.languages[:5]):
            ry = y + 50 + i * 29
            out.append(
                f'<rect x="{x + 18}" y="{ry - 11}" width="9" height="15" rx="3" fill="{esc(lng.color)}" stroke="{EDGE_LO}"/>'
                f'<rect x="{x + 20}" y="{ry - 9}" width="2.5" height="6" rx="1" fill="#FFFFFF" opacity=".35"/>'
                f'<text x="{x + 36}" y="{ry}" class="m t" font-size="12" font-weight="700">{esc(fit(lng.name.upper(), 190, 12))}</text>'
                f'<text x="{x + w - 18}" y="{ry}" text-anchor="end" class="m tl" font-size="11">{lng.percentage:.1f}%</text>'
                + self._bar(x + 36, ry + 6, cells, segments(lng.percentage, cells), PALE, delay0=0.2 + i * 0.1)
            )
        return "".join(out)

    def _render_compact(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        w, h, lang = self.width, self.height, opts.lang
        parts = [DEFS, _board(w, h)]
        parts += self._header(stats, opts, tx)
        css = []

        prs, issues = stats.total_prs, stats.total_issues
        shield = prs / (prs + issues) if prs + issues else 0.0
        active = sum(1 for d in stats.recent_activity if d > 0)
        hull = active / len(stats.recent_activity) if stats.recent_activity else 0.0
        parts.append(_panel(30, 108, 200, 296, tx["defense"], lang))
        for idx, (cy, pct, label, delay) in enumerate(((198, shield, tx["shield_pr"], 0.1), (320, hull, tx["hull_cons"], 0.3))):
            svg, c = _dial(130, cy, 36, pct, label, f"{pct * 100:.0f}%", tx["integrity"], delay, idx, lang, 176)
            parts.append(svg)
            css.append(c)

        if opts.show("languages"):
            parts.append(self._languages(stats, tx, lang, 248, 108, 274, 196))

        x, y = 540, 108
        parts.append(_plate(x, y, 230, 196))
        parts.append(_paper(x + 12, y + 18, 206, 168, tx["telemetry"], lang))
        readouts = [("commits", tx["commits"], fmt_int(stats.total_commits)), ("stars", tx["stars"], fmt_int(stats.total_stars)),
                    ("prs", tx["prs"], fmt_int(stats.total_prs)), ("followers", tx["crew"], fmt_int(stats.followers)),
                    ("streak", tx["streak"], tx["days"].format(n=stats.streak_days)),
                    ("repos", tx["fleet"], fmt_int(stats.public_repos)),
                    ("age", tx["service"], tx["years"].format(n=stats.account_age_years))]
        readouts = [r for r in readouts if opts.show(r[0])][:5]
        for i, (_, label, value) in enumerate(readouts):
            value = fit(value, 64, 13)
            ry = y + 70 + i * 22
            parts.append(self._readout_line(x + 24, ry, label, value, x + 196 - _px(value, 13) - 8, x + 204,
                                            172 - _px(value, 13) - 24))

        if opts.show("top_repos"):
            parts.append(_panel(248, 320, 522, 84, tx["targets"], lang))
            for i, repo in enumerate(stats.top_repos[:3]):
                rx = 262 + i * 170
                meta = f"★ {fmt_compact(repo.stars)}  ⑂ {fmt_compact(repo.forks)}"
                if repo.primary_language:
                    meta += "  " + fit_units(repo.primary_language, 10).upper()
                parts.append(
                    f'<rect x="{rx}" y="352" width="160" height="44" rx="5" fill="{AMBER}" fill-opacity=".07" '
                    f'stroke="{AMBER}" stroke-opacity=".55"/>'
                    f'<text x="{rx + 10}" y="370" class="m t" font-size="12" font-weight="700">{esc(fit(repo.name, 142, 12))}</text>'
                    f'<text x="{rx + 10}" y="387" class="m a" font-size="10">{esc(fit(meta, 142, 10))}</text>'
                )
            if not stats.top_repos:
                parts.append(f'<text x="270" y="378" class="m dim" font-size="12">{esc(tx["no_targets"])}</text>')
        return svg_document(w, h, "".join(parts), style=STYLE + "".join(css), title=tx["title"].format(user=stats.username),
                            desc=tx["desc"].format(name=stats.display_name, commits=stats.total_commits,
                                                   stars=stats.total_stars))

    # ------------------------------------------------------------------ full

    def _defense(self, stats: UserStats, opts: RenderOptions, tx: dict, x: float, y: float, w: float, h: float
                 ) -> tuple[str, str]:
        prs, issues = stats.total_prs, stats.total_issues
        active = sum(1 for d in stats.recent_activity if d > 0)
        gauges = []
        if opts.show("prs"):
            shield = prs / (prs + issues) if prs + issues else 0.0
            gauges.append((shield, tx["shield"], tx["pr_ratio"]))
        if opts.show("activity"):
            hull = active / len(stats.recent_activity) if stats.recent_activity else 0.0
            gauges.append((hull, tx["hull"], tx["consist"]))
            gauges.append((log_score(stats.contributions_last_year, 2000), tx["reactor"], tx["output"]))
        out, css = [_panel(x, y, w, h, tx["grid"], opts.lang)], []
        if not gauges:
            out.append(f'<text x="{x + 22}" y="{y + 56}" class="m dim" font-size="12">{esc(tx["offline"])}</text>')
        slot = w / 3
        for i, (pct, label, sub) in enumerate(gauges):
            svg, c = _dial(x + slot * (i + 0.5), y + 76, 32, pct, label, f"{pct * 100:.0f}%", sub, 0.1 + i * 0.2, i,
                           opts.lang, slot - 12)
            out.append(svg)
            css.append(c)
        return "".join(out), "".join(css)

    def _telemetry(self, stats: UserStats, opts: RenderOptions, tx: dict, x: float, y: float, w: float, h: float) -> str:
        readouts = [("commits", tx["commits"], fmt_int(stats.total_commits)), ("stars", tx["stars"], fmt_int(stats.total_stars)),
                    ("prs", tx["prs"], fmt_int(stats.total_prs)), ("issues", tx["issues"], fmt_int(stats.total_issues)),
                    ("forks", tx["forks"], fmt_int(stats.total_forks)), ("followers", tx["crew"], fmt_int(stats.followers)),
                    ("repos", tx["fleet"], fmt_int(stats.public_repos)),
                    ("age", tx["service"], tx["years"].format(n=stats.account_age_years))]
        readouts = [r for r in readouts if opts.show(r[0])]
        out = [_plate(x, y, w, h), _paper(x + 12, y + 18, w - 24, h - 30, tx["telemetry"], opts.lang)]
        if not readouts:
            out.append(f'<text x="{x + 30}" y="{y + 70}" class="m inkd" font-size="12">{esc(tx["no_link"])}</text>')
        col_w = (w - 44) / 2
        for i, (_, label, value) in enumerate(readouts):
            cx, ry = x + 24 + (i // 4) * (col_w + 4), y + 64 + (i % 4) * 22
            value_text = fit(value, 60, 13)
            value_px = _px(value_text, 13)
            out.append(self._readout_line(cx, ry, label, value_text, cx + col_w - 12 - value_px,
                                          cx + col_w - 4, col_w - 22 - value_px - 10))
        return "".join(out)

    def _targets(self, stats: UserStats, tx: dict, lang: str, x: float, y: float, w: float, h: float) -> str:
        repos = stats.top_repos[:10]
        out = [_panel(x, y, w, h, tx["acquisition"], lang)]
        locked = tx["locked_one" if len(repos) == 1 else "locked_many"].format(n=len(repos))
        out.append(f'<text x="{x + w - 22}" y="{y + 24}" text-anchor="end" class="m a ping" font-size="10" font-weight="700">'
                   f'{esc(locked)}</text>')
        if not repos:
            cx, cy = x + w / 2, y + h / 2 + 8
            out.append(
                f'<circle cx="{cx}" cy="{cy}" r="70" fill="none" stroke="{AMBER}" stroke-opacity=".2"/>'
                f'<circle cx="{cx}" cy="{cy}" r="44" fill="none" stroke="{AMBER}" stroke-opacity=".2" stroke-dasharray="3 5"/>'
                f'<line x1="{cx - 80}" y1="{cy}" x2="{cx + 80}" y2="{cy}" stroke="{AMBER}" stroke-opacity=".15"/>'
                f'<line x1="{cx}" y1="{cy - 80}" x2="{cx}" y2="{cy + 80}" stroke="{AMBER}" stroke-opacity=".15"/>'
                f'<rect x="{cx - 200}" y="{cy - 26}" width="400" height="46" fill="#181C1A"/>'
                f'<text x="{cx}" y="{cy - 6}" text-anchor="middle" class="m a" font-size="14" font-weight="700"{_ls(lang, 2)}>'
                f'{esc(tx["no_targets"])}</text>'
                f'<text x="{cx}" y="{cy + 12}" text-anchor="middle" class="m dim" font-size="11">{esc(fit(tx["clear"], 396, 11))}</text>'
            )
            return "".join(out)
        cols = {"id": x + 22, "ret": x + 74, "name": x + 92, "bar": x + 300, "stars": x + 548, "forks": x + 618, "cls": x + 634}
        hy = y + 46
        head = f'class="m dim" font-size="9.5"{_ls(lang, 1)}'
        out.append(
            f'<text x="{cols["id"]}" y="{hy}" {head}>{esc(fit(tx["col_id"], 46, 9.5))}</text>'
            f'<text x="{cols["name"]}" y="{hy}" {head}>{esc(fit(tx["col_name"], 196, 9.5))}</text>'
            f'<text x="{cols["bar"]}" y="{hy}" {head}>{esc(fit(tx["col_threat"], 180, 9.5))}</text>'
            f'<text x="{cols["stars"]}" y="{hy}" text-anchor="end" {head}>{esc(fit(tx["col_stars"], 64, 9.5))}</text>'
            f'<text x="{cols["forks"]}" y="{hy}" text-anchor="end" {head}>{esc(fit(tx["col_forks"], 62, 9.5))}</text>'
            f'<text x="{cols["cls"]}" y="{hy}" {head}>{esc(fit(tx["col_class"], x + w - 20 - cols["cls"], 9.5))}</text>'
            f'<line x1="{x + 16}" y1="{hy + 7}" x2="{x + w - 16}" y2="{hy + 7}" stroke="{EDGE_HI}"/>'
        )
        top = max(1, repos[0].stars)
        cells = 16
        for i in range(10):
            ry = y + 72 + i * 25
            if i >= len(repos):
                out.append(
                    f'<text x="{cols["id"]}" y="{ry}" class="m dim" font-size="11" opacity=".6">T-{i + 1:02d}</text>'
                    f'<text x="{cols["name"]}" y="{ry}" class="m dim" font-size="11" opacity=".6">{esc(fit(tx["no_contact"], 196, 11))}</text>'
                    + self._bar(cols["bar"], ry - 8, cells, 0, AMBER, step=13, cw=10, ch=6)
                )
                continue
            repo = repos[i]
            color = AMBER if i < 3 else TEAL
            filled = segments(100 * log_score(repo.stars, top) if repo.stars else 0, cells)
            rx, rcy = cols["ret"], ry - 4
            rlang = repo.primary_language
            out.append(
                f'<g class="charge" style="animation-delay:{0.15 + i * 0.07:.2f}s">'
                f'<text x="{cols["id"]}" y="{ry}" class="m" font-size="11" font-weight="700" fill="{color}">T-{i + 1:02d}</text>'
                f'<g{" class=\"ping\"" if i == 0 else ""}>'
                f'<polygon points="{rx},{rcy - 8} {rx + 8},{rcy} {rx},{rcy + 8} {rx - 8},{rcy}" fill="none" stroke="{color}" stroke-width="1.2"/>'
                f'<path d="M{rx - 11},{rcy}h4M{rx + 7},{rcy}h4M{rx},{rcy - 11}v4M{rx},{rcy + 7}v4" stroke="{color}" stroke-width="1.2"/>'
                f'<circle cx="{rx}" cy="{rcy}" r="2.8" fill="{esc(repo.language_color)}"/></g>'
                f'<text x="{cols["name"]}" y="{ry}" class="m t" font-size="12.5" font-weight="700">{esc(fit(repo.name, 196, 12.5))}</text>'
                + self._bar(cols["bar"], ry - 8, cells, filled, color, step=13, cw=10, ch=6, delay0=0.2 + i * 0.07, knob=True)
                + f'<text x="{cols["stars"]}" y="{ry}" text-anchor="end" class="m t" font-size="12" font-weight="700">'
                f'{esc(fmt_compact(repo.stars))}</text>'
                f'<text x="{cols["forks"]}" y="{ry}" text-anchor="end" class="m dim" font-size="12">{esc(fmt_compact(repo.forks))}</text>'
                f'<text x="{cols["cls"]}" y="{ry}" class="m" font-size="10.5" fill="{STEEL if rlang else DIM}">'
                f'{esc(fit(rlang.upper() if rlang else tx["unknown"], x + w - 20 - cols["cls"], 10.5))}</text></g>'
            )
        return "".join(out)

    def _activity(self, stats: UserStats, opts: RenderOptions, tx: dict, x: float, y: float, w: float, h: float) -> str:
        """12-week sensor sweep (amber heatmap), streak readouts, weekday histogram and a nixie day counter."""
        out = [_panel(x, y, w, h, tx["sweep"], opts.lang)]
        activity = stats.recent_activity
        gx, gy, cell, gap = x + 36, y + 40, 11, 3
        wd = tx["wd"]
        if not activity:
            out.append(f'<text x="{x + 22}" y="{y + 56}" class="m dim" font-size="12">{esc(tx["no_sensor"])}</text>')
        else:
            try:
                end = date.fromisoformat(stats.recent_activity_end) if stats.recent_activity_end else date.today()
            except ValueError:
                end = date.today()
            start = end - timedelta(days=len(activity) - 1)
            first_monday = start - timedelta(days=start.weekday())
            peak = max(activity) or 1
            for row in (0, 2, 4, 6):
                out.append(f'<text x="{x + 18}" y="{gy + row * (cell + gap) + 9}" class="m dim" font-size="8">{esc(wd[row])}</text>')
            for i, count in enumerate(activity):
                day = start + timedelta(days=i)
                col = (day - first_monday).days // 7
                level = 0 if count == 0 else min(4, 1 + int(3 * count / peak))
                out.append(f'<rect x="{gx + col * (cell + gap)}" y="{gy + day.weekday() * (cell + gap)}" '
                           f'width="{cell}" height="{cell}" rx="1" fill="{HEAT[level]}"/>')
            ly = gy + 7 * (cell + gap) + 18
            low, high = fit(tx["low"], 40, 9), fit(tx["high"], 52, 9)
            sx = gx + _px(low, 9) + 6
            out.append(
                f'<text x="{gx}" y="{ly}" class="m dim" font-size="9">{esc(low)}</text>'
                + "".join(f'<rect x="{sx + k * 13:.1f}" y="{ly - 8}" width="10" height="8" fill="{HEAT[k]}"/>' for k in range(5))
                + f'<text x="{sx + 68:.1f}" y="{ly}" class="m dim" font-size="9">{esc(high)}</text>'
            )
        rx = x + w - 150
        totals = stats.weekday_totals
        peak_day = max(range(7), key=lambda d: totals[d]) if any(totals) else None
        readouts = []
        if opts.show("streak"):
            readouts += [(tx["longest"], tx["days"].format(n=stats.longest_streak_days)),
                         (tx["current"], tx["days"].format(n=stats.streak_days))]
        readouts += [(tx["sorties"], fmt_int(stats.contributions_last_year)),
                     (tx["peak"], weekday_name(peak_day, opts.lang).upper() if peak_day is not None else "---")]
        for i, (label, value) in enumerate(readouts):
            ry = y + 46 + i * 20
            value = fit(value, 60, 12)
            out.append(
                f'<text x="{rx}" y="{ry}" class="m dim" font-size="10">{esc(fit(label, 126 - _px(value, 12), 10))}</text>'
                f'<text x="{rx + 132}" y="{ry}" text-anchor="end" class="m t" font-size="12" font-weight="700">{esc(value)}</text>'
            )
        base, max_h = y + h - 22, 32
        if peak_day is not None:
            slot = 84 / 7
            top = totals[peak_day]
            for d, total in enumerate(totals):
                bx = rx + d * slot + 1
                bh = max(1.5, max_h * total / top)
                color = AMBER if d == peak_day else "#B8682A"
                out.append(
                    f'<rect x="{bx:.1f}" y="{base - max_h}" width="{slot - 3:.1f}" height="{max_h}" fill="{EMPTY}"/>'
                    f'<rect class="rise" style="animation-delay:{0.3 + d * 0.05:.2f}s" x="{bx:.1f}" y="{base - bh:.1f}" '
                    f'width="{slot - 3:.1f}" height="{bh:.1f}" fill="{color}"/>'
                    f'<text x="{bx + (slot - 3) / 2:.1f}" y="{base + 11}" text-anchor="middle" class="m {"a" if d == peak_day else "dim"}" '
                    f'font-size="7.5">{esc(wd[d])}</text>'
                )
        if activity:
            active = sum(1 for d in activity if d > 0)
            out.append(_nixie(rx + 92, base - 26, f"{min(active, 999):03d}", 15))
        return "".join(out)

    def _render_full(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        w, lang = self.width, opts.lang
        show_targets = opts.show("top_repos")
        h = self.full_height - (0 if show_targets else self.targets_height)
        parts = [DEFS, ""]
        parts += self._header(stats, opts, tx)

        defense, css = self._defense(stats, opts, tx, 30, 108, 380, 160)
        parts.append(defense)
        parts.append(self._telemetry(stats, opts, tx, 428, 108, 342, 160))
        y = 286
        if show_targets:
            parts.append(self._targets(stats, tx, lang, 30, y, 740, 320))
            y += self.targets_height
        bottom = [k for k in ("languages", "activity") if opts.show(k)]
        if bottom == ["languages", "activity"]:
            parts.append(self._languages(stats, tx, lang, 30, y, 330, 196))
            parts.append(self._activity(stats, opts, tx, 378, y, 392, 196))
        elif bottom == ["languages"]:
            parts.append(self._languages(stats, tx, lang, 30, y, 740, 196))
        elif bottom == ["activity"]:
            parts.append(self._activity(stats, opts, tx, 30, y, 740, 196))
        else:
            h -= 214
        parts[1] = _board(w, h)
        return svg_document(w, h, "".join(parts), style=STYLE + css, title=tx["title"].format(user=stats.username),
                            desc=tx["desc_full"].format(name=stats.display_name, n=len(stats.top_repos[:10]),
                                                        commits=stats.total_commits, stars=stats.total_stars))

    # ------------------------------------------------------------------ API

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        if opts.layout == "full":
            return self._render_full(stats, opts, tx)
        return self._render_compact(stats, opts, tx)

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = self.width, 200
        body = (
            DEFS + _board(w, h)
            + f'<text x="{w / 2}" y="66" text-anchor="middle" class="m a ping" font-size="12" font-weight="700"{_ls(opts.lang, 3)}>'
            + f'{esc(tx["alert"])}</text>'
            + f'<text x="{w / 2}" y="104" text-anchor="middle" class="s t" font-size="28" font-weight="700">{esc(fit_units(title, 36))}</text>'
            + f'<text x="{w / 2}" y="136" text-anchor="middle" class="m tl" font-size="13">{esc(fit(detail, 700, 13))}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = 560, 64
        prefix = tx["visitor"]
        text = prefix + fit(label, 470 - _px(prefix, 13), 13)
        body = (
            DEFS
            + f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10" fill="url(#tmetal)" stroke="{EDGE_LO}" stroke-width="2"/>'
            + f'<rect x="6" y="6" width="{w - 12}" height="{h - 12}" rx="7" fill="none" stroke="{EDGE_HI}" stroke-opacity=".6"/>'
            + f'<circle cx="34" cy="32" r="13" fill="url(#tdial)" stroke="{AMBER}" stroke-opacity=".7"/>'
            + f'<path d="M34,32 L42,25" stroke="{AMBER}" stroke-width="1.6"/>'
            + f'<circle class="ping" cx="34" cy="32" r="3" fill="{GREEN}" filter="url(#glow)"/>'
            + f'<text x="58" y="37" class="m a" font-size="13" font-weight="700">{esc(text)}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=text)
