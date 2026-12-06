import unicodedata
from datetime import date, datetime, timedelta, timezone

from ..i18n import fit as fit_units
from ..i18n import is_wide, pick, weekday_name
from ..models import UserStats
from .base import (
    MONO, SANS, RenderOptions, Theme, chamfer_points, esc, fmt_compact, fmt_int, log_score, segments, svg_document,
)

BG = "#09111E"
CYAN = "#38BDF8"
ORANGE = "#FB923C"
FG = "#E2E8F0"
DIM = "#64748B"

STYLE = (
    f".m{{font-family:{MONO}}}.s{{font-family:{SANS}}}"
    f".c{{fill:{CYAN}}}.o{{fill:{ORANGE}}}.t{{fill:{FG}}}.dim{{fill:{DIM}}}"
    ".scan{animation:scan 5s linear infinite}@keyframes scan{from{transform:translateY(0)}to{transform:translateY(400px)}}"
    ".gauge{animation:gauge 1.4s ease-out both}@keyframes gauge{from{stroke-dashoffset:75}to{stroke-dashoffset:0}}"
    ".charge{animation:charge .25s steps(1) both}@keyframes charge{from{opacity:0}to{opacity:1}}"
    ".ping{animation:ping 2.4s ease-in-out infinite}@keyframes ping{50%{opacity:.3}}"
    ".scanf{animation:scanf 8s linear infinite}@keyframes scanf{from{transform:translateY(0)}to{transform:translateY(900px)}}"
    ".rise{transform-box:fill-box;transform-origin:bottom;animation:rise .8s ease-out both}"
    "@keyframes rise{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
)

HEAT = ("#13233A", "#0E4A6E", "#1F7FB0", CYAN, ORANGE)

# Every human-readable string of the theme, per language (see app/i18n.py).
TEXT = {
    "en": {
        "visor": "TACTICAL VISOR", "pilot": "PILOT", "stardate": "STARDATE", "sector": "SECTOR: {loc}",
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
        "visor": "VISOR TÁTICO", "pilot": "PILOTO", "stardate": "DATA ESTELAR", "sector": "SETOR: {loc}",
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
        "visor": "TAKTISCHES VISIER", "pilot": "PILOT", "stardate": "STERNZEIT", "sector": "SEKTOR: {loc}",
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
        "visor": "सामरिक वाइज़र", "pilot": "पायलट", "stardate": "तारकीय तिथि", "sector": "सेक्टर: {loc}",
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
        "visor": "战术目镜", "pilot": "驾驶员", "stardate": "星历", "sector": "扇区：{loc}", "unknown": "未知",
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
        "visor": "戦術バイザー", "pilot": "パイロット", "stardate": "宇宙暦", "sector": "セクター: {loc}",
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
    '<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse">'
    f'<path d="M24,0 H0 V24" fill="none" stroke="{CYAN}" stroke-opacity=".06"/></pattern>'
    '<linearGradient id="beam" x1="0" y1="0" x2="0" y2="1">'
    f'<stop offset="0" stop-color="{CYAN}" stop-opacity="0"/><stop offset="1" stop-color="{CYAN}" stop-opacity=".18"/></linearGradient>'
    '<filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="1.6" result="b"/>'
    '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    "</defs>"
)


def _visor(width: int, height: int, scan: str = "scan") -> str:
    return (
        f'<polygon points="{chamfer_points(2, 2, width - 4, height - 4, 26)}" fill="{BG}" stroke="{CYAN}" stroke-width="2"/>'
        f'<polygon points="{chamfer_points(2, 2, width - 4, height - 4, 26)}" fill="url(#grid)"/>'
        f'<polygon points="{chamfer_points(12, 12, width - 24, height - 24, 20)}" fill="none" stroke="{CYAN}" stroke-opacity=".25"/>'
        f'<clipPath id="vz"><polygon points="{chamfer_points(2, 2, width - 4, height - 4, 26)}"/></clipPath>'
        f'<g clip-path="url(#vz)"><rect class="{scan}" x="0" y="-40" width="{width}" height="40" fill="url(#beam)"/></g>'
    )


def _panel(x: float, y: float, w: float, h: float, title: str, lang: str) -> str:
    spacing = 0.0 if lang in NO_SPACING else 1.5
    title = fit(title, w - 40, 10)
    return (
        f'<polygon points="{chamfer_points(x, y, w, h, 10)}" fill="{CYAN}" fill-opacity=".04" stroke="{CYAN}" stroke-opacity=".45"/>'
        f'<rect x="{x + 14}" y="{y - 7}" width="{_px(title, 10, spacing=spacing) + 12:.1f}" height="14" fill="{BG}"/>'
        f'<text x="{x + 20}" y="{y + 4}" class="m c" font-size="10" font-weight="700"{_ls(lang, 1.5)}>{esc(title)}</text>'
    )


def _gauge(cx: float, cy: float, r: float, pct: float, color: str, label: str, value: str, delay: float,
           sub: str, lang: str, label_px: float) -> str:
    """270-degree gauge. With pathLength=100 and a 200 gap, dashoffset 75 hides any dash <= 75,
    so one shared keyframe grows every value."""
    filled = 75 * max(0.0, min(1.0, pct))
    common = f'cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke-width="7" pathLength="100" transform="rotate(135 {cx} {cy})"'
    return (
        f'<circle {common} stroke="{DIM}" stroke-opacity=".35" stroke-dasharray="75 100"/>'
        f'<circle class="gauge" style="animation-delay:{delay:.2f}s" {common} stroke="{color}" '
        f'stroke-dasharray="{filled:.2f} 200" filter="url(#glow)"/>'
        f'<text x="{cx}" y="{cy + 4}" text-anchor="middle" class="m t" font-size="20" font-weight="700">{value}</text>'
        f'<text x="{cx}" y="{cy + 20}" text-anchor="middle" class="m dim" font-size="9">{esc(fit(sub, r * 1.7, 9))}</text>'
        f'<text x="{cx}" y="{cy + r + 14}" text-anchor="middle" class="m" font-size="10" font-weight="700"{_ls(lang, 1.5)} '
        f'fill="{color}">{esc(fit(label, label_px, 10))}</text>'
    )


class SciFiHudTheme(Theme):
    id = "scifi_hud"
    name = "Sci-Fi Tactical HUD"
    group = "games"
    description = ("Visor tático de cockpit: escudo e casco em gauges, arsenal de linguagens, telemetria e alvos prioritários. "
                   "layout=full mostra a aquisição de alvos com o top 10 e o radar de atividade.")
    layouts = ("compact", "full")

    width = 800
    height = 440
    full_height = 840
    targets_height = 336  # vertical space the target list takes in the full layout

    def _header(self, stats: UserStats, opts: RenderOptions, tx: dict, full: bool = False) -> list[str]:
        w, lang = self.width, opts.lang
        parts = []
        stardate = datetime.now(timezone.utc)
        stardate_text = f"{tx['stardate']} {stardate.year}.{stardate.timetuple().tm_yday:03d}"

        name_x = 40
        if opts.show("avatar") and stats.avatar_b64:
            parts.append(
                f'<clipPath id="av"><polygon points="{chamfer_points(36, 30, 52, 52, 10)}"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="36" y="30" width="52" height="52" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>'
                f'<polygon points="{chamfer_points(36, 30, 52, 52, 10)}" fill="none" stroke="{CYAN}" stroke-width="1.5"/>'
            )
            name_x = 102
        right_px = _px(stardate_text, 11) + 24
        title = fit_units((opts.custom_title or tx["visor"]).upper(), 24)
        pilot = f"{title} // {tx['pilot']} @{fit_units(stats.username, 20).upper()}"
        location = fit_units(stats.location or tx["unknown"], 24).upper()
        parts.append(
            f'<text x="{name_x}" y="44" class="m c" font-size="11" font-weight="700"{_ls(lang, 2)}>'
            f'{esc(fit(pilot, w - 40 - right_px - name_x, 11 + (0 if lang in NO_SPACING else 2 / 0.62)))}</text>'
            f'<text x="{name_x}" y="72" class="s t" font-size="24" font-weight="600" letter-spacing=".5">'
            f'{esc(fit(stats.display_name, w - 290 - name_x, 24, mono=False) if full else fit_units(stats.display_name, 30))}</text>'
            f'<text x="{w - 40}" y="44" text-anchor="end" class="m o" font-size="11" font-weight="700">{esc(stardate_text)}</text>'
            f'<text x="{w - 40}" y="64" text-anchor="end" class="m dim" font-size="11">'
            f'{esc(fit(tx["sector"].format(loc=location), 260, 11))}</text>'
            f'<circle class="ping" cx="{w - 40}" cy="78" r="4" fill="{ORANGE}"/>'
        )
        return parts

    @staticmethod
    def _readout_line(x: float, y: float, label: str, value: str, line_end: float, value_x: float, label_px: float) -> str:
        label = fit(label, label_px, 11)
        start = x + _px(f"[{label}]", 11) + 6
        return (
            f'<text x="{x}" y="{y}" class="m dim" font-size="11">[{esc(label)}]</text>'
            + (f'<line x1="{start:.1f}" y1="{y - 4}" x2="{line_end:.1f}" y2="{y - 4}" stroke="{CYAN}" stroke-opacity=".2"/>'
               if line_end - start > 6 else "")
            + f'<text x="{value_x}" y="{y}" text-anchor="end" class="m t" font-size="13" font-weight="700">{esc(value)}</text>'
        )

    def _render_compact(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        w, h, lang = self.width, self.height, opts.lang
        parts = [DEFS, _visor(w, h)]
        parts += self._header(stats, opts, tx)

        # Gauges ---------------------------------------------------------------
        prs, issues = stats.total_prs, stats.total_issues
        shield = prs / (prs + issues) if prs + issues else 0.0
        active = sum(1 for d in stats.recent_activity if d > 0)
        hull = active / len(stats.recent_activity) if stats.recent_activity else 0.0
        parts.append(_panel(30, 108, 200, 296, tx["defense"], lang))
        parts.append(_gauge(130, 182, 46, shield, CYAN, tx["shield_pr"], f"{shield * 100:.0f}%", 0.1,
                            tx["integrity"], lang, 170))
        parts.append(_gauge(130, 322, 46, hull, ORANGE, tx["hull_cons"], f"{hull * 100:.0f}%", 0.3,
                            tx["integrity"], lang, 170))

        # Arsenal --------------------------------------------------------------
        if opts.show("languages"):
            x, y = 248, 108
            parts.append(_panel(x, y, 274, 196, tx["arsenal"], lang))
            if not stats.languages:
                parts.append(f'<text x="{x + 20}" y="{y + 44}" class="m dim" font-size="12">{esc(tx["no_weapons"])}</text>')
            cells = 16
            for i, lng in enumerate(stats.languages[:5]):
                ry = y + 34 + i * 33
                filled = segments(lng.percentage, cells)
                parts.append(
                    f'<polygon points="{chamfer_points(x + 16, ry - 12, 10, 16, 3)}" fill="{esc(lng.color)}"/>'
                    f'<text x="{x + 34}" y="{ry}" class="m t" font-size="12" font-weight="700">{esc(fit_units(lng.name, 18).upper())}</text>'
                    f'<text x="{x + 258}" y="{ry}" text-anchor="end" class="m c" font-size="11">{lng.percentage:.1f}%</text>'
                )
                for cell in range(cells):
                    cell_x = x + 34 + cell * 14
                    if cell < filled:
                        delay = 0.2 + i * 0.1 + cell * 0.03
                        parts.append(f'<rect class="charge" style="animation-delay:{delay:.2f}s" x="{cell_x}" '
                                     f'y="{ry + 6}" width="11" height="5" fill="{CYAN}"/>')
                    else:
                        parts.append(f'<rect x="{cell_x}" y="{ry + 6}" width="11" height="5" fill="{DIM}" fill-opacity=".3"/>')

        # Telemetry ------------------------------------------------------------
        x, y = 540, 108
        parts.append(_panel(x, y, 230, 196, tx["telemetry"], lang))
        readouts = [("commits", tx["commits"], fmt_int(stats.total_commits)), ("stars", tx["stars"], fmt_int(stats.total_stars)),
                    ("prs", tx["prs"], fmt_int(stats.total_prs)), ("followers", tx["crew"], fmt_int(stats.followers)),
                    ("streak", tx["streak"], tx["days"].format(n=stats.streak_days)),
                    ("repos", tx["fleet"], fmt_int(stats.public_repos)),
                    ("age", tx["service"], tx["years"].format(n=stats.account_age_years))]
        readouts = [r for r in readouts if opts.show(r[0])][:6]
        for i, (_, label, value) in enumerate(readouts):
            value = fit(value, 70, 13)
            ry = y + 36 + i * 27
            parts.append(self._readout_line(x + 18, ry, label, value, x + 150, x + 212,
                                            194 - _px(value, 13) - 24))

        # Targets --------------------------------------------------------------
        if opts.show("top_repos"):
            parts.append(_panel(248, 320, 522, 84, tx["targets"], lang))
            for i, repo in enumerate(stats.top_repos[:3]):
                rx = 262 + i * 170
                meta = f"★ {fmt_compact(repo.stars)}  ⑂ {fmt_compact(repo.forks)}"
                if repo.primary_language:
                    meta += "  " + fit_units(repo.primary_language, 10).upper()
                parts.append(
                    f'<polygon points="{chamfer_points(rx, 336, 160, 56, 8)}" fill="{ORANGE}" fill-opacity=".06" stroke="{ORANGE}" stroke-opacity=".6"/>'
                    f'<text x="{rx + 12}" y="360" class="m t" font-size="12" font-weight="700">{esc(fit(repo.name, 140, 12))}</text>'
                    f'<text x="{rx + 12}" y="380" class="m o" font-size="10">{esc(fit(meta, 140, 10))}</text>'
                )
            if not stats.top_repos:
                parts.append(f'<text x="268" y="366" class="m dim" font-size="12">{esc(tx["no_targets"])}</text>')
        return svg_document(w, h, "".join(parts), style=STYLE, title=tx["title"].format(user=stats.username),
                            desc=tx["desc"].format(name=stats.display_name, commits=stats.total_commits,
                                                   stars=stats.total_stars))

    # ------------------------------------------------------------------ full

    def _defense(self, stats: UserStats, opts: RenderOptions, tx: dict, x: float, y: float, w: float, h: float) -> str:
        prs, issues = stats.total_prs, stats.total_issues
        active = sum(1 for d in stats.recent_activity if d > 0)
        gauges = []
        if opts.show("prs"):
            shield = prs / (prs + issues) if prs + issues else 0.0
            gauges.append((shield, CYAN, tx["shield"], f"{shield * 100:.0f}%", tx["pr_ratio"]))
        if opts.show("activity"):
            hull = active / len(stats.recent_activity) if stats.recent_activity else 0.0
            reactor = log_score(stats.contributions_last_year, 2000)
            gauges.append((hull, ORANGE, tx["hull"], f"{hull * 100:.0f}%", tx["consist"]))
            gauges.append((reactor, "#A78BFA", tx["reactor"], f"{reactor * 100:.0f}%", tx["output"]))
        out = [_panel(x, y, w, h, tx["grid"], opts.lang)]
        if not gauges:
            out.append(f'<text x="{x + 20}" y="{y + 44}" class="m dim" font-size="12">{esc(tx["offline"])}</text>')
        slot = w / 3
        for i, (pct, color, label, value, sub) in enumerate(gauges):
            out.append(_gauge(x + slot * (i + 0.5), y + 66, 36, pct, color, label, value, 0.1 + i * 0.2, sub,
                              opts.lang, slot - 12))
        return "".join(out)

    def _telemetry(self, stats: UserStats, opts: RenderOptions, tx: dict, x: float, y: float, w: float, h: float) -> str:
        readouts = [("commits", tx["commits"], fmt_int(stats.total_commits)), ("stars", tx["stars"], fmt_int(stats.total_stars)),
                    ("prs", tx["prs"], fmt_int(stats.total_prs)), ("issues", tx["issues"], fmt_int(stats.total_issues)),
                    ("forks", tx["forks"], fmt_int(stats.total_forks)), ("followers", tx["crew"], fmt_int(stats.followers)),
                    ("repos", tx["fleet"], fmt_int(stats.public_repos)),
                    ("age", tx["service"], tx["years"].format(n=stats.account_age_years))]
        readouts = [r for r in readouts if opts.show(r[0])]
        out = [_panel(x, y, w, h, tx["telemetry"], opts.lang)]
        if not readouts:
            out.append(f'<text x="{x + 20}" y="{y + 44}" class="m dim" font-size="12">{esc(tx["no_link"])}</text>')
        col_w = (w - 20) / 2
        for i, (_, label, value) in enumerate(readouts):
            cx, ry = x + 10 + (i // 4) * col_w, y + 36 + (i % 4) * 28
            value_text = fit(value, 64, 13)
            value_px = _px(value_text, 13)
            out.append(self._readout_line(cx + 8, ry, label, value_text, cx + col_w - 18 - value_px,
                                          cx + col_w - 10, col_w - 30 - value_px - 14))
        return "".join(out)

    def _targets(self, stats: UserStats, tx: dict, lang: str, x: float, y: float, w: float, h: float) -> str:
        repos = stats.top_repos[:10]
        out = [_panel(x, y, w, h, tx["acquisition"], lang)]
        locked = tx["locked_one" if len(repos) == 1 else "locked_many"].format(n=len(repos))
        out.append(f'<text x="{x + w - 18}" y="{y + 4}" text-anchor="end" class="m o ping" font-size="10" font-weight="700">'
                   f'{esc(locked)}</text>')
        if not repos:
            cx, cy = x + w / 2, y + h / 2 + 4
            out.append(
                f'<circle cx="{cx}" cy="{cy}" r="70" fill="none" stroke="{CYAN}" stroke-opacity=".2"/>'
                f'<circle cx="{cx}" cy="{cy}" r="44" fill="none" stroke="{CYAN}" stroke-opacity=".2" stroke-dasharray="3 5"/>'
                f'<line x1="{cx - 80}" y1="{cy}" x2="{cx + 80}" y2="{cy}" stroke="{CYAN}" stroke-opacity=".15"/>'
                f'<line x1="{cx}" y1="{cy - 80}" x2="{cx}" y2="{cy + 80}" stroke="{CYAN}" stroke-opacity=".15"/>'
                f'<rect x="{cx - 200}" y="{cy - 26}" width="400" height="46" fill="{BG}"/>'
                f'<text x="{cx}" y="{cy - 6}" text-anchor="middle" class="m o" font-size="14" font-weight="700"{_ls(lang, 2)}>'
                f'{esc(tx["no_targets"])}</text>'
                f'<text x="{cx}" y="{cy + 12}" text-anchor="middle" class="m dim" font-size="11">{esc(fit(tx["clear"], 396, 11))}</text>'
            )
            return "".join(out)
        cols = {"id": x + 22, "ret": x + 76, "name": x + 92, "bar": x + 300, "stars": x + 548, "forks": x + 618, "cls": x + 634}
        hy = y + 30
        ls = _ls(lang, 1)
        head = f'class="m dim" font-size="9.5"{ls}'
        out.append(
            f'<text x="{cols["id"]}" y="{hy}" {head}>{esc(fit(tx["col_id"], 46, 9.5))}</text>'
            f'<text x="{cols["name"]}" y="{hy}" {head}>{esc(fit(tx["col_name"], 196, 9.5))}</text>'
            f'<text x="{cols["bar"]}" y="{hy}" {head}>{esc(fit(tx["col_threat"], 180, 9.5))}</text>'
            f'<text x="{cols["stars"]}" y="{hy}" text-anchor="end" {head}>{esc(fit(tx["col_stars"], 64, 9.5))}</text>'
            f'<text x="{cols["forks"]}" y="{hy}" text-anchor="end" {head}>{esc(fit(tx["col_forks"], 62, 9.5))}</text>'
            f'<text x="{cols["cls"]}" y="{hy}" {head}>{esc(fit(tx["col_class"], x + w - 20 - cols["cls"], 9.5))}</text>'
            f'<line x1="{x + 14}" y1="{hy + 7}" x2="{x + w - 14}" y2="{hy + 7}" stroke="{CYAN}" stroke-opacity=".3"/>'
        )
        top = max(1, repos[0].stars)
        cells = 16
        for i in range(10):
            ry = y + 58 + i * 26
            stripe = (f'<rect x="{x + 14}" y="{ry - 16}" width="{w - 28}" height="22" fill="{CYAN}" fill-opacity=".035"/>'
                      if i % 2 == 0 else "")
            if i >= len(repos):
                out.append(
                    stripe
                    + f'<text x="{cols["id"]}" y="{ry}" class="m dim" font-size="11" opacity=".6">T-{i + 1:02d}</text>'
                    + f'<text x="{cols["name"]}" y="{ry}" class="m dim" font-size="11" opacity=".6">{esc(fit(tx["no_contact"], 196, 11))}</text>'
                    + "".join(f'<rect x="{cols["bar"] + c * 13}" y="{ry - 8}" width="10" height="6" fill="{DIM}" fill-opacity=".15"/>'
                              for c in range(cells))
                )
                continue
            repo = repos[i]
            hot = i < 3
            color = ORANGE if hot else CYAN
            filled = segments(100 * log_score(repo.stars, top) if repo.stars else 0, cells)
            rx, rcy = cols["ret"], ry - 4
            rlang = repo.primary_language
            cls_px = x + w - 20 - cols["cls"]
            out.append(
                f'<g class="charge" style="animation-delay:{0.15 + i * 0.07:.2f}s">{stripe}'
                f'<text x="{cols["id"]}" y="{ry}" class="m" font-size="11" font-weight="700" fill="{color}">T-{i + 1:02d}</text>'
                f'<g{" class=\"ping\"" if i == 0 else ""}>'
                f'<circle cx="{rx}" cy="{rcy}" r="6.5" fill="none" stroke="{color}" stroke-width="1.2"/>'
                f'<path d="M{rx - 10},{rcy}h5M{rx + 5},{rcy}h5M{rx},{rcy - 10}v5M{rx},{rcy + 5}v5" stroke="{color}" stroke-width="1.2"/>'
                f'<circle cx="{rx}" cy="{rcy}" r="2.6" fill="{esc(repo.language_color)}"/></g>'
                f'<text x="{cols["name"]}" y="{ry}" class="m t" font-size="12.5" font-weight="700">{esc(fit(repo.name, 196, 12.5))}</text>'
                + "".join(
                    f'<rect x="{cols["bar"] + c * 13}" y="{ry - 8}" width="10" height="6" '
                    + (f'fill="{color}"/>' if c < filled else f'fill="{DIM}" fill-opacity=".3"/>')
                    for c in range(cells)
                )
                + f'<text x="{cols["stars"]}" y="{ry}" text-anchor="end" class="m t" font-size="12" font-weight="700">'
                f'{esc(fmt_compact(repo.stars))}</text>'
                f'<text x="{cols["forks"]}" y="{ry}" text-anchor="end" class="m dim" font-size="12">{esc(fmt_compact(repo.forks))}</text>'
                f'<text x="{cols["cls"]}" y="{ry}" class="m" font-size="10.5" fill="{"#94A3B8" if rlang else DIM}">'
                f'{esc(fit(rlang.upper() if rlang else tx["unknown"], cls_px, 10.5))}</text></g>'
            )
        return "".join(out)

    def _arsenal(self, stats: UserStats, tx: dict, lang: str, x: float, y: float, w: float, h: float) -> str:
        out = [_panel(x, y, w, h, tx["arsenal"], lang)]
        if not stats.languages:
            out.append(f'<text x="{x + 20}" y="{y + 44}" class="m dim" font-size="12">{esc(tx["no_weapons"])}</text>')
        cells = int((w - 92) / 14)
        for i, lng in enumerate(stats.languages[:5]):
            ry = y + 36 + i * 31
            filled = segments(lng.percentage, cells)
            out.append(
                f'<polygon points="{chamfer_points(x + 16, ry - 12, 10, 16, 3)}" fill="{esc(lng.color)}"/>'
                f'<text x="{x + 34}" y="{ry}" class="m t" font-size="12" font-weight="700">{esc(fit(lng.name.upper(), 190, 12))}</text>'
                f'<text x="{x + w - 16}" y="{ry}" text-anchor="end" class="m c" font-size="11">{lng.percentage:.1f}%</text>'
            )
            for cell in range(cells):
                cell_x = x + 34 + cell * 14
                if cell < filled:
                    out.append(f'<rect class="charge" style="animation-delay:{0.2 + i * 0.1 + cell * 0.03:.2f}s" x="{cell_x}" '
                               f'y="{ry + 6}" width="11" height="5" fill="{CYAN}"/>')
                else:
                    out.append(f'<rect x="{cell_x}" y="{ry + 6}" width="11" height="5" fill="{DIM}" fill-opacity=".3"/>')
        return "".join(out)

    def _activity(self, stats: UserStats, opts: RenderOptions, tx: dict, x: float, y: float, w: float, h: float) -> str:
        """12-week sensor sweep (heatmap) plus streak readouts and a weekday histogram."""
        out = [_panel(x, y, w, h, tx["sweep"], opts.lang)]
        activity = stats.recent_activity
        gx, gy, cell, gap = x + 34, y + 30, 11, 3
        wd = tx["wd"]
        if not activity:
            out.append(f'<text x="{x + 20}" y="{y + 44}" class="m dim" font-size="12">{esc(tx["no_sensor"])}</text>')
        else:
            try:
                end = date.fromisoformat(stats.recent_activity_end) if stats.recent_activity_end else date.today()
            except ValueError:
                end = date.today()
            start = end - timedelta(days=len(activity) - 1)
            first_monday = start - timedelta(days=start.weekday())
            peak = max(activity) or 1
            for row in (0, 2, 4, 6):
                out.append(f'<text x="{x + 16}" y="{gy + row * (cell + gap) + 9}" class="m dim" font-size="8">{esc(wd[row])}</text>')
            for i, count in enumerate(activity):
                day = start + timedelta(days=i)
                col = (day - first_monday).days // 7
                level = 0 if count == 0 else min(4, 1 + int(3 * count / peak))
                out.append(f'<rect x="{gx + col * (cell + gap)}" y="{gy + day.weekday() * (cell + gap)}" '
                           f'width="{cell}" height="{cell}" fill="{HEAT[level]}"/>')
            active = sum(1 for d in activity if d > 0)
            ly = gy + 7 * (cell + gap) + 18
            low, high = fit(tx["low"], 40, 9), fit(tx["high"], 52, 9)
            sx = gx + _px(low, 9) + 6
            out.append(
                f'<text x="{gx}" y="{ly}" class="m dim" font-size="9">{esc(low)}</text>'
                + "".join(f'<rect x="{sx + k * 13:.1f}" y="{ly - 8}" width="10" height="8" fill="{HEAT[k]}"/>' for k in range(5))
                + f'<text x="{sx + 68:.1f}" y="{ly}" class="m dim" font-size="9">{esc(high)}</text>'
                f'<text x="{gx + 186}" y="{ly}" text-anchor="end" class="m c" font-size="9">'
                f'{esc(tx["days"].format(n=f"{active}/{len(activity)}"))}</text>'
            )
        # readouts
        rx = x + w - 140
        totals = stats.weekday_totals
        peak_day = max(range(7), key=lambda d: totals[d]) if any(totals) else None
        readouts = []
        if opts.show("streak"):
            readouts += [(tx["longest"], tx["days"].format(n=stats.longest_streak_days)),
                         (tx["current"], tx["days"].format(n=stats.streak_days))]
        readouts += [(tx["sorties"], fmt_int(stats.contributions_last_year)),
                     (tx["peak"], weekday_name(peak_day, opts.lang).upper() if peak_day is not None else "---")]
        for i, (label, value) in enumerate(readouts):
            ry = y + 38 + i * 22
            value = fit(value, 60, 12)
            out.append(
                f'<text x="{rx}" y="{ry}" class="m dim" font-size="10">{esc(fit(label, 118 - _px(value, 12), 10))}</text>'
                f'<text x="{rx + 124}" y="{ry}" text-anchor="end" class="m t" font-size="12" font-weight="700">{esc(value)}</text>'
            )
        # weekday histogram
        if peak_day is not None:
            base, max_h, slot = y + h - 22, 34, 124 / 7
            top = totals[peak_day]
            for d, total in enumerate(totals):
                bx = rx + d * slot + 2
                bh = max(1.5, max_h * total / top)
                color = ORANGE if d == peak_day else CYAN
                out.append(
                    f'<rect x="{bx:.1f}" y="{base - max_h}" width="{slot - 4:.1f}" height="{max_h}" fill="{DIM}" fill-opacity=".15"/>'
                    f'<rect class="rise" style="animation-delay:{0.3 + d * 0.05:.2f}s" x="{bx:.1f}" y="{base - bh:.1f}" '
                    f'width="{slot - 4:.1f}" height="{bh:.1f}" fill="{color}" fill-opacity="{1 if d == peak_day else 0.65}"/>'
                    f'<text x="{bx + (slot - 4) / 2:.1f}" y="{base + 11}" text-anchor="middle" class="m {"o" if d == peak_day else "dim"}" '
                    f'font-size="8">{esc(wd[d])}</text>'
                )
        return "".join(out)

    def _render_full(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        w, lang = self.width, opts.lang
        show_targets = opts.show("top_repos")
        h = self.full_height - (0 if show_targets else self.targets_height)
        parts = [DEFS, _visor(w, h, "scanf")]
        parts += self._header(stats, opts, tx, full=True)

        parts.append(self._defense(stats, opts, tx, 30, 108, 380, 150))
        parts.append(self._telemetry(stats, opts, tx, 428, 108, 342, 150))
        y = 280
        if show_targets:
            parts.append(self._targets(stats, tx, lang, 30, y, 740, 318))
            y += self.targets_height
        bottom = []
        if opts.show("languages"):
            bottom.append("languages")
        if opts.show("activity"):
            bottom.append("activity")
        if bottom == ["languages", "activity"]:
            parts.append(self._arsenal(stats, tx, lang, 30, y, 330, 196))
            parts.append(self._activity(stats, opts, tx, 378, y, 392, 196))
        elif bottom == ["languages"]:
            parts.append(self._arsenal(stats, tx, lang, 30, y, 740, 196))
        elif bottom == ["activity"]:
            parts.append(self._activity(stats, opts, tx, 30, y, 740, 196))
        else:
            h -= 214
            parts[1] = _visor(w, h, "scanf")
        return svg_document(w, h, "".join(parts), style=STYLE, title=tx["title"].format(user=stats.username),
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
            DEFS + _visor(w, h)
            + f'<text x="{w / 2}" y="66" text-anchor="middle" class="m o ping" font-size="12" font-weight="700"{_ls(opts.lang, 3)}>'
            + f'{esc(tx["alert"])}</text>'
            + f'<text x="{w / 2}" y="104" text-anchor="middle" class="s t" font-size="28" font-weight="600">{esc(fit_units(title, 36))}</text>'
            + f'<text x="{w / 2}" y="136" text-anchor="middle" class="m c" font-size="13">{esc(fit(detail, 700, 13))}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = 560, 64
        prefix = tx["visitor"]
        text = prefix + fit(label, 480 - _px(prefix, 13), 13)
        body = (
            DEFS
            + f'<polygon points="{chamfer_points(2, 2, w - 4, h - 4, 12)}" fill="{BG}" stroke="{CYAN}" stroke-width="2"/>'
            + f'<circle cx="32" cy="32" r="12" fill="none" stroke="{CYAN}"/><circle cx="32" cy="32" r="5" fill="none" stroke="{CYAN}" stroke-opacity=".5"/>'
            + f'<circle class="ping" cx="36" cy="28" r="3" fill="{ORANGE}"/>'
            + f'<text x="56" y="37" class="m t" font-size="13" font-weight="700">{esc(text)}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=text)
