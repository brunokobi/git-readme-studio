import unicodedata
from datetime import date, timedelta

from ..i18n import fit as fit_units
from ..i18n import is_wide, pick, text_units, weekday_name
from ..models import UserStats
from .base import (
    SANS, RenderOptions, Theme, archetype, esc, fit_name, fmt_compact, fmt_int, name_of, svg_document,
)

SERIF = "'Palatino Linotype','Book Antiqua',Palatino,Georgia,'Times New Roman',serif"
INK = "#F1F5F9"
DIM = "#94A3B8"
PANEL = "#12141C"

# name, light, dark, accent
RARITIES = {
    "RARE": ("#93C5FD", "#1E3A8A", "#2563EB"),
    "EPIC": ("#D8B4FE", "#581C87", "#9333EA"),
    "LEGENDARY": ("#FDE68A", "#92400E", "#F59E0B"),
}

# Every human-readable string of the theme, per language (see app/i18n.py).
# "HP", "PR", "XP", "IS" and "FK" stay as they are: trading-card games print HP/XP untranslated
# in every one of these markets, and PR/issue/fork are GitHub terms.
TEXT = {
    "en": {
        "rarity": {"RARE": "Rare", "EPIC": "Epic", "LEGENDARY": "Legendary"},
        "types": {"data": "Data Sorcerer", "frontend": "Pixel Illusionist", "backend": "API Guardian",
                  "systems": "Metal Golem", "enterprise": "Enterprise Knight", "devops": "Pipeline Ranger",
                  "mobile": "Pocket Bard", "general": "Code Wanderer"},
        "type_line": "Developer — {type}", "year_code": "Y", "abilities": "ABILITIES",
        "lang_hint": "Languages appear once code is pushed.",
        "no_abilities": "This card has no abilities yet.", "strike": "{lang} Strike", "dmg": "DMG",
        "deals": "Deals damage equal to {p}% of the codebase.", "hidden": "Abilities hidden.",
        "flavor": "Shipping code for {n} years.", "relics": "RELICS", "atk": "ATK", "def": "DEF",
        "prs_line": "{n} PRs", "streak_line": "{n}d streak", "battle": "BATTLE STATS",
        "codes": {"commits": "HP", "prs": "PR", "issues": "IS", "stars": "ATK", "forks": "FK", "followers": "DEF",
                  "activity": "XP", "streak": "SPD", "best": "MAX", "age": "AGE"},
        "labels": {"commits": "COMMITS", "prs": "PULL REQS", "issues": "ISSUES", "stars": "STARS", "forks": "FORKS",
                   "followers": "FOLLOWERS", "activity": "THIS YEAR", "streak": "STREAK", "best": "BEST STREAK",
                   "age": "YEARS"},
        "sealed": "Stats are sealed in the booster pack.", "charge": "CHARGE LOG · 12 WEEKS",
        "charge_hidden": "Charge log hidden.", "no_mana": "No mana charged yet",
        "peak": "Peak day {day} · {n} this year", "contrib": "{n} contributions this year",
        "deck": "DECK LIST · TOP 10 RELICS", "face_down": "The deck list is kept face down.",
        "no_relics": "No relics in this collection yet.", "publish": "Publish a repository to draw your first card.",
        "empty": "EMPTY SLOT", "unknown": "Unknown element",
        "missing": "This card is missing from the collection: {detail}", "visitor": "New collector from {label}",
        "title": "GitHub stats of @{user}", "desc": "{tier} card: {commits} HP, {repos} mana",
        "desc_full": "{tier} card: {commits} HP, {repos} mana, deck of {n} repositories",
        "wd": ("M", "T", "W", "T", "F", "S", "S"),
    },
    "pt": {
        "rarity": {"RARE": "Rara", "EPIC": "Épica", "LEGENDARY": "Lendária"},
        "types": {"data": "Feiticeiro de Dados", "frontend": "Ilusionista de Pixels", "backend": "Guardião de APIs",
                  "systems": "Golem de Metal", "enterprise": "Cavaleiro Corporativo", "devops": "Patrulheiro de Pipelines",
                  "mobile": "Bardo de Bolso", "general": "Andarilho do Código"},
        "type_line": "Dev — {type}", "year_code": "A", "abilities": "HABILIDADES",
        "lang_hint": "As linguagens aparecem quando houver código publicado.",
        "no_abilities": "Esta carta ainda não tem habilidades.", "strike": "Golpe de {lang}", "dmg": "DANO",
        "deals": "Causa dano igual a {p}% do código.", "hidden": "Habilidades ocultas.",
        "flavor": "Entregando código há {n} anos.", "relics": "RELÍQUIAS", "atk": "ATQ", "def": "DEF",
        "prs_line": "{n} PRs", "streak_line": "sequência de {n}d", "battle": "ATRIBUTOS DE BATALHA",
        "codes": {"commits": "HP", "prs": "PR", "issues": "IS", "stars": "ATQ", "forks": "FK", "followers": "DEF",
                  "activity": "XP", "streak": "VEL", "best": "MÁX", "age": "ERA"},
        "labels": {"commits": "COMMITS", "prs": "PULL REQS", "issues": "ISSUES", "stars": "ESTRELAS", "forks": "FORKS",
                   "followers": "SEGUIDORES", "activity": "ESTE ANO", "streak": "SEQUÊNCIA", "best": "MELHOR SEQ.",
                   "age": "ANOS"},
        "sealed": "Os atributos estão lacrados no booster.", "charge": "CARGAS · 12 SEMANAS",
        "charge_hidden": "Registro de cargas oculto.", "no_mana": "Nenhuma mana carregada",
        "peak": "Dia de pico {day} · {n} este ano", "contrib": "{n} contribuições este ano",
        "deck": "LISTA DO DECK · TOP 10 RELÍQUIAS", "face_down": "A lista do deck está virada para baixo.",
        "no_relics": "Ainda não há relíquias nesta coleção.",
        "publish": "Publique um repositório para comprar sua primeira carta.",
        "empty": "ESPAÇO VAZIO", "unknown": "Elemento desconhecido",
        "missing": "Esta carta não está na coleção: {detail}", "visitor": "Novo colecionador de {label}",
        "title": "Estatísticas do GitHub de @{user}", "desc": "Carta {tier}: {commits} HP, {repos} de mana",
        "desc_full": "Carta {tier}: {commits} HP, {repos} de mana, deck de {n} repositórios",
        "wd": ("S", "T", "Q", "Q", "S", "S", "D"),
    },
    "de": {
        "rarity": {"RARE": "Selten", "EPIC": "Episch", "LEGENDARY": "Legendär"},
        "types": {"data": "Datenzauberer", "frontend": "Pixel-Illusionist", "backend": "API-Wächter",
                  "systems": "Metallgolem", "enterprise": "Konzernritter", "devops": "Pipeline-Waldläufer",
                  "mobile": "Taschenbarde", "general": "Code-Wanderer"},
        "type_line": "Entwickler — {type}", "year_code": "J", "abilities": "FÄHIGKEITEN",
        "lang_hint": "Sprachen erscheinen, sobald Code gepusht wird.",
        "no_abilities": "Diese Karte hat noch keine Fähigkeiten.", "strike": "{lang}-Schlag", "dmg": "SCHADEN",
        "deals": "Verursacht Schaden in Höhe von {p} % der Codebasis.", "hidden": "Fähigkeiten verborgen.",
        "flavor": "Liefert seit {n} Jahren Code aus.", "relics": "RELIKTE", "atk": "ANG", "def": "VER",
        "prs_line": "{n} PRs", "streak_line": "{n} Tage Serie", "battle": "KAMPFWERTE",
        "codes": {"commits": "HP", "prs": "PR", "issues": "IS", "stars": "ANG", "forks": "FK", "followers": "VER",
                  "activity": "XP", "streak": "TMP", "best": "MAX", "age": "ALT"},
        "labels": {"commits": "COMMITS", "prs": "PULL REQS", "issues": "ISSUES", "stars": "STERNE", "forks": "FORKS",
                   "followers": "FOLLOWER", "activity": "DIESES JAHR", "streak": "SERIE", "best": "BESTE SERIE",
                   "age": "JAHRE"},
        "sealed": "Die Werte sind im Booster versiegelt.", "charge": "MANALOG · 12 WOCHEN",
        "charge_hidden": "Manalog verborgen.", "no_mana": "Noch kein Mana geladen",
        "peak": "Spitzentag {day} · {n} dieses Jahr", "contrib": "{n} Beiträge dieses Jahr",
        "deck": "DECKLISTE · TOP 10 RELIKTE", "face_down": "Die Deckliste liegt verdeckt.",
        "no_relics": "Noch keine Relikte in dieser Sammlung.",
        "publish": "Veröffentliche ein Repository, um deine erste Karte zu ziehen.",
        "empty": "LEERER PLATZ", "unknown": "Unbekanntes Element",
        "missing": "Diese Karte fehlt in der Sammlung: {detail}", "visitor": "Neuer Sammler aus {label}",
        "title": "GitHub-Statistiken von @{user}", "desc": "{tier}e Karte: {commits} HP, {repos} Mana",
        "desc_full": "{tier}e Karte: {commits} HP, {repos} Mana, Deck mit {n} Repositories",
        "wd": ("M", "D", "M", "D", "F", "S", "S"),
    },
    "hi": {
        "rarity": {"RARE": "दुर्लभ", "EPIC": "महाकाव्य", "LEGENDARY": "पौराणिक"},
        "types": {"data": "डेटा जादूगर", "frontend": "पिक्सेल मायावी", "backend": "API रक्षक",
                  "systems": "धातु गोलेम", "enterprise": "एंटरप्राइज़ योद्धा", "devops": "पाइपलाइन रेंजर",
                  "mobile": "पॉकेट चारण", "general": "कोड यायावर"},
        "type_line": "डेवलपर — {type}", "year_code": "व", "abilities": "क्षमताएँ",
        "lang_hint": "कोड पुश होते ही भाषाएँ दिखेंगी।",
        "no_abilities": "इस कार्ड में अभी कोई क्षमता नहीं है।", "strike": "{lang} प्रहार", "dmg": "क्षति",
        "deals": "कोडबेस के {p}% के बराबर क्षति देता है।", "hidden": "क्षमताएँ छिपी हैं।",
        "flavor": "{n} साल से कोड शिप कर रहे हैं।", "relics": "अवशेष", "atk": "आक्र", "def": "रक्षा",
        "prs_line": "{n} PR", "streak_line": "{n} दिन की स्ट्रीक", "battle": "युद्ध आँकड़े",
        "codes": {"commits": "HP", "prs": "PR", "issues": "IS", "stars": "आक्र", "forks": "FK", "followers": "रक्षा",
                  "activity": "XP", "streak": "गति", "best": "अधि", "age": "आयु"},
        "labels": {"commits": "कमिट", "prs": "पुल रिक्वेस्ट", "issues": "इश्यू", "stars": "स्टार", "forks": "फ़ोर्क",
                   "followers": "फ़ॉलोअर", "activity": "इस साल", "streak": "स्ट्रीक", "best": "बेस्ट स्ट्रीक",
                   "age": "वर्ष"},
        "sealed": "आँकड़े बूस्टर पैक में बंद हैं।", "charge": "चार्ज लॉग · 12 हफ़्ते",
        "charge_hidden": "चार्ज लॉग छिपा है।", "no_mana": "अभी कोई ऊर्जा नहीं",
        "peak": "शीर्ष दिन {day} · इस साल {n}", "contrib": "इस साल {n} योगदान",
        "deck": "डेक सूची · टॉप 10 अवशेष", "face_down": "डेक सूची उलटी रखी है।",
        "no_relics": "इस संग्रह में अभी कोई अवशेष नहीं।",
        "publish": "अपना पहला कार्ड खींचने के लिए एक रिपॉज़िटरी प्रकाशित करें।",
        "empty": "ख़ाली स्लॉट", "unknown": "अज्ञात तत्व",
        "missing": "यह कार्ड संग्रह में नहीं है: {detail}", "visitor": "{label} से नया संग्राहक",
        "title": "@{user} के GitHub आँकड़े", "desc": "{tier} कार्ड: {commits} HP, {repos} ऊर्जा",
        "desc_full": "{tier} कार्ड: {commits} HP, {repos} ऊर्जा, {n} रिपॉज़िटरी का डेक",
        "wd": ("सो", "मं", "बु", "गु", "शु", "श", "र"),
    },
    "zh": {
        "rarity": {"RARE": "稀有", "EPIC": "史诗", "LEGENDARY": "传说"},
        "types": {"data": "数据术士", "frontend": "像素幻术师", "backend": "API 守护者", "systems": "金属魔像",
                  "enterprise": "企业骑士", "devops": "管线游侠", "mobile": "口袋吟游诗人", "general": "代码浪人"},
        "type_line": "开发者 — {type}", "year_code": "年", "abilities": "能力",
        "lang_hint": "推送代码后，语言就会出现。",
        "no_abilities": "这张卡还没有任何能力。", "strike": "{lang} 冲击", "dmg": "伤害",
        "deals": "造成相当于代码库 {p}% 的伤害。", "hidden": "能力已隐藏。",
        "flavor": "已持续交付代码 {n} 年。", "relics": "遗物", "atk": "攻", "def": "防",
        "prs_line": "{n} 个 PR", "streak_line": "连续 {n} 天", "battle": "战斗属性",
        "codes": {"commits": "HP", "prs": "PR", "issues": "IS", "stars": "攻", "forks": "FK", "followers": "防",
                  "activity": "XP", "streak": "速", "best": "最高", "age": "龄"},
        "labels": {"commits": "提交", "prs": "拉取请求", "issues": "议题", "stars": "星标", "forks": "复刻",
                   "followers": "关注者", "activity": "今年", "streak": "连续", "best": "最长连续", "age": "年"},
        "sealed": "属性封存在补充包里。", "charge": "充能记录 · 12 周", "charge_hidden": "充能记录已隐藏。",
        "no_mana": "尚未充能", "peak": "高峰日 {day} · 今年 {n}", "contrib": "今年 {n} 次贡献",
        "deck": "卡组列表 · 前 10 遗物", "face_down": "卡组列表背面朝上。", "no_relics": "这个收藏中还没有遗物。",
        "publish": "发布一个仓库，抽出你的第一张卡。", "empty": "空槽位", "unknown": "未知属性",
        "missing": "收藏中缺少这张卡：{detail}", "visitor": "来自 {label} 的新收藏家",
        "title": "@{user} 的 GitHub 统计", "desc": "{tier}卡：{commits} HP，{repos} 法力",
        "desc_full": "{tier}卡：{commits} HP，{repos} 法力，{n} 个仓库组成的卡组",
        "wd": ("一", "二", "三", "四", "五", "六", "日"),
    },
    "ja": {
        "rarity": {"RARE": "レア", "EPIC": "エピック", "LEGENDARY": "レジェンド"},
        "types": {"data": "データの魔術師", "frontend": "ピクセル幻術師", "backend": "APIの守護者",
                  "systems": "メタルゴーレム", "enterprise": "エンタープライズ騎士", "devops": "パイプラインレンジャー",
                  "mobile": "ポケット吟遊詩人", "general": "コードの旅人"},
        "type_line": "開発者 — {type}", "year_code": "年", "abilities": "アビリティ",
        "lang_hint": "コードをプッシュすると言語が現れる。",
        "no_abilities": "このカードにはまだアビリティがない。", "strike": "{lang}ストライク", "dmg": "ダメージ",
        "deals": "コードベースの {p}% に等しいダメージを与える。", "hidden": "アビリティは非公開。",
        "flavor": "{n}年間コードを出荷し続けている。", "relics": "レリック", "atk": "攻", "def": "守",
        "prs_line": "PR {n} 件", "streak_line": "{n}日連続", "battle": "バトルステータス",
        "codes": {"commits": "HP", "prs": "PR", "issues": "IS", "stars": "攻", "forks": "FK", "followers": "守",
                  "activity": "XP", "streak": "速", "best": "最大", "age": "歴"},
        "labels": {"commits": "コミット", "prs": "プルリク", "issues": "イシュー", "stars": "スター", "forks": "フォーク",
                   "followers": "フォロワー", "activity": "今年", "streak": "連続", "best": "最長連続", "age": "年"},
        "sealed": "ステータスはブースターパックに封印されている。", "charge": "チャージ記録 · 12週",
        "charge_hidden": "チャージ記録は非公開。", "no_mana": "まだマナがない",
        "peak": "ピーク {day} · 今年 {n}", "contrib": "今年の貢献 {n}",
        "deck": "デッキリスト · トップ10レリック", "face_down": "デッキリストは裏向きのまま。",
        "no_relics": "このコレクションにはまだレリックがない。", "publish": "リポジトリを公開して最初のカードを引こう。",
        "empty": "空きスロット", "unknown": "不明な属性",
        "missing": "このカードはコレクションにない: {detail}", "visitor": "{label} から新しいコレクター",
        "title": "@{user} の GitHub 統計", "desc": "{tier}カード: {commits} HP、マナ {repos}",
        "desc_full": "{tier}カード: {commits} HP、マナ {repos}、{n} リポジトリのデッキ",
        "wd": ("月", "火", "水", "木", "金", "土", "日"),
    },
}

NO_SPACING = ("hi", "zh", "ja")  # letter-spacing breaks Devanagari conjuncts and looks wrong in CJK

STYLE = (
    f".s{{font-family:{SANS}}}.r{{font-family:{SERIF}}}.ink{{fill:{INK}}}.dim{{fill:{DIM}}}"
    ".holo{animation:holo 4s linear infinite}@keyframes holo{from{transform:translateX(-800px)}to{transform:translateX(800px)}}"
    ".orb{transform-box:fill-box;transform-origin:center;animation:orb 2.4s ease-in-out infinite}"
    "@keyframes orb{50%{transform:scale(1.06)}}"
    ".tw{transform-box:fill-box;transform-origin:center;animation:tw 2.6s ease-in-out infinite both}"
    "@keyframes tw{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.25;transform:scale(.55)}}"
    ".sweep{animation:sweep 5s ease-in-out infinite}"
    "@keyframes sweep{0%,55%{transform:translateX(-360px)}100%{transform:translateX(1200px)}}"
)

# Foil strength per tier: how much rainbow shows over the metal frame (a vivid holo border on every card).
FOIL = {"RARE": 0.62, "EPIC": 0.72, "LEGENDARY": 0.82}
# Sparkles (x, y, radius, delay) in a 800-wide card; y < 0 counts from the bottom.
SPARKLES = (
    (14, 120, 7, 0.0), (10, 300, 4, 1.1), (18, 520, 6, 0.6), (12, -150, 5, 1.7), (786, 90, 6, 0.9), (790, 260, 4, 0.2),
    (784, 470, 7, 1.4), (788, -110, 5, 0.5), (120, 10, 5, 1.2), (330, 12, 4, 0.3), (560, 9, 6, 1.9), (700, 13, 4, 0.8),
    (90, -10, 6, 0.4), (300, -12, 4, 1.5), (520, -9, 5, 0.1), (690, -12, 6, 1.0),
)


def _ls(lang: str, value: float) -> str:
    """letter-spacing attribute, dropped for scripts where tracking hurts."""
    return "" if lang in NO_SPACING else f' letter-spacing="{value:g}"'


def rarity(stats: UserStats) -> str:
    power = stats.total_stars + stats.followers * 2 + stats.total_commits / 20
    if power >= 2000:
        return "LEGENDARY"
    if power >= 500:
        return "EPIC"
    return "RARE"


def _defs(tier: str) -> str:
    light, dark, accent = RARITIES[tier]
    return (
        "<defs>"
        f'<linearGradient id="metal" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{light}"/>'
        f'<stop offset=".5" stop-color="{accent}"/><stop offset="1" stop-color="{dark}"/></linearGradient>'
        '<linearGradient id="shine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        '<radialGradient id="mana" cx=".35" cy=".35" r=".7"><stop offset="0" stop-color="#BFDBFE"/>'
        '<stop offset=".6" stop-color="#2563EB"/><stop offset="1" stop-color="#1E1B4B"/></radialGradient>'
        '<linearGradient id="art" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1E293B"/>'
        f'<stop offset="1" stop-color="{dark}"/></linearGradient>'
        '<linearGradient id="foil" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FF5F6D"/>'
        '<stop offset=".18" stop-color="#FFC371"/><stop offset=".34" stop-color="#FFF6A5"/><stop offset=".5" stop-color="#7CF5C7"/>'
        '<stop offset=".66" stop-color="#6EC8FF"/><stop offset=".82" stop-color="#B28CFF"/><stop offset="1" stop-color="#FF8AD8"/></linearGradient>'
        '<linearGradient id="holoart" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FF8A8A"/>'
        '<stop offset=".25" stop-color="#FFD27A"/><stop offset=".5" stop-color="#9BF0D0"/><stop offset=".75" stop-color="#8FB8FF"/>'
        '<stop offset="1" stop-color="#E29BFF"/></linearGradient>'
        '<linearGradient id="deep" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#141729"/>'
        '<stop offset=".6" stop-color="#16122A"/><stop offset="1" stop-color="#22123A"/></linearGradient>'
        '<linearGradient id="gold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FDE68A"/>'
        '<stop offset=".55" stop-color="#F59E0B"/><stop offset="1" stop-color="#B45309"/></linearGradient>'
        "</defs>"
    )


def _sparkle(cx: float, cy: float, r: float, delay: float, color: str = "#FFFBEA") -> str:
    """Four-point star that twinkles."""
    k = r * 0.22
    return (f'<path class="tw" style="animation-delay:{delay:.1f}s" d="M{cx:.1f},{cy - r:.1f} L{cx + k:.1f},{cy - k:.1f} '
            f'L{cx + r:.1f},{cy:.1f} L{cx + k:.1f},{cy + k:.1f} L{cx:.1f},{cy + r:.1f} L{cx - k:.1f},{cy + k:.1f} '
            f'L{cx - r:.1f},{cy:.1f} L{cx - k:.1f},{cy - k:.1f} Z" fill="{color}"/>')


def _foil_card(w: int, h: int, rx: float, tier: str) -> str:
    """Metal frame with a rainbow holo foil, a moving shine and twinkling sparkles; dark purple panel inside."""
    sparkles = "".join(_sparkle(x, y if y >= 0 else h + y, r, d) for x, y, r, d in SPARKLES)
    dots = "".join(f'<circle cx="{40 + (i * 137) % (w - 80)}" cy="{40 + (i * 89) % (h - 80)}" r="{0.6 + (i % 3) * 0.3:.1f}" '
                   f'fill="#fff" opacity="{0.08 + (i % 4) * 0.04:.2f}"/>' for i in range(46))
    return (
        f'<rect width="{w}" height="{h}" rx="{rx}" fill="url(#metal)"/>'
        f'<rect width="{w}" height="{h}" rx="{rx}" fill="url(#foil)" opacity="{FOIL[tier]}"/>'
        f'<clipPath id="card"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>'
        f'<g clip-path="url(#card)"><g class="holo"><rect x="0" y="0" width="300" height="{h}" '
        'fill="url(#shine)" transform="skewX(-20)"/></g></g>'
        f'<rect x="16" y="16" width="{w - 32}" height="{h - 32}" rx="16" fill="url(#deep)"/>'
        f'<g>{dots}</g>'
        f'<rect x="16" y="16" width="{w - 32}" height="{h - 32}" rx="16" fill="none" stroke="#FDE68A" stroke-opacity=".5" stroke-width="1.5"/>'
        + sparkles
    )


def _sweep(w: int, h: int, rx: float) -> str:
    """A band of light that crosses the whole card every few seconds, over everything else."""
    return (
        '<defs><linearGradient id="sweepg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        '<stop offset=".5" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<clipPath id="sweepclip"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath></defs>'
        f'<g clip-path="url(#sweepclip)" pointer-events="none"><g class="sweep">'
        f'<rect x="0" y="-40" width="160" height="{h + 80}" fill="url(#sweepg)" transform="skewX(-20)"/></g></g>'
    )


def _bolt(cx: float, cy: float) -> str:
    return (f'<circle cx="{cx}" cy="{cy}" r="8" fill="#FACC15" stroke="#713F12" stroke-width="1"/>'
            f'<path d="M{cx + 1},{cy - 5} L{cx - 3},{cy + 1} H{cx} L{cx - 1},{cy + 5} L{cx + 3},{cy - 1} H{cx} Z" fill="#713F12"/>')


def _emblem(x: float, y: float, size: float, accent: str) -> str:
    cx, cy, r = x + size / 2, y + size / 2, size * 0.32
    return (f'<polygon points="{cx},{cy - r} {cx + r},{cy} {cx},{cy + r} {cx - r},{cy}" fill="none" stroke="{accent}" stroke-width="3"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * .45:.1f}" fill="{accent}" fill-opacity=".6"/>')


MANA_HEAT = ("#1E2433", "#1E3A8A", "#2563EB", "#60A5FA", "#BFDBFE")

FULL_STYLE = (
    ".grow{transform-box:fill-box;transform-origin:left;animation:grow 1s ease-out both}"
    "@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
    ".deal{animation:deal .5s ease-out both}@keyframes deal{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}"
)


def _text_px(text: str, size: float) -> float:
    """Rough rendered width of `text` at `size` px (bold UI font); errs on the wide side.
    Wide (CJK) glyphs count a full em, combining marks nothing."""
    wide, narrow = "MWmw@%#&", "iljI.,:;'|!() "
    em = 0.0
    for ch in text:
        if unicodedata.category(ch) == "Mn":
            continue
        em += (1.0 if is_wide(ch) else 0.75 if "\u0900" <= ch <= "\u097f" else 0.95 if ch in wide else 0.32 if ch in narrow
               else 0.72 if ch.isupper() or ch.isdigit() else 0.6)
    return em * size


def _fit(text: str | None, max_px: float, size: float) -> str:
    """Truncate so the text stays within `max_px` at font size `size`."""
    text = " ".join((text or "").split())
    if _text_px(text, size) <= max_px:
        return text
    while len(text) > 1 and _text_px(text + "…", size) > max_px:
        text = text[:-1]
    return text.rstrip() + "…"


def _full_defs() -> str:
    return ('<defs><linearGradient id="slot" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#1C2030"/>'
            '<stop offset="1" stop-color="#141722"/></linearGradient></defs>')


def _gem(cx: float, cy: float, r: float, fill: str, edge: str) -> str:
    return (f'<polygon points="{cx:.1f},{cy - r:.1f} {cx + r:.1f},{cy:.1f} {cx:.1f},{cy + r:.1f} {cx - r:.1f},{cy:.1f}" '
            f'fill="{fill}" stroke="{edge}" stroke-width="1.2"/>'
            f'<polygon points="{cx:.1f},{cy - r:.1f} {cx + r:.1f},{cy:.1f} {cx:.1f},{cy:.1f}" fill="#fff" fill-opacity=".3"/>')


def _section(x: float, y: float, label: str, accent: str, lang: str, max_px: float = 440) -> str:
    label = _fit(label, max_px, 11 if lang in NO_SPACING else 13)
    return (f'<text x="{x}" y="{y}" class="s" font-size="11" font-weight="700"{_ls(lang, 2)} '
            f'fill="{accent}">{esc(label)}</text>')


def _repo_rarity(stars: int) -> str:
    if stars >= 100:
        return "LEGENDARY"
    if stars >= 25:
        return "EPIC"
    return "RARE"


def _set_line(tx: dict, tier: str, stats: UserStats, limit: int) -> str:
    return (f"{tx['rarity'][tier].upper()} · GH-{stats.account_age_years:02d}{tx['year_code']} · "
            f"@{stats.username}")


class TcgCardTheme(Theme):
    id = "tcg_card"
    name = "War Cards"
    group = "games"
    description = "Carta colecionável: raridade pela relevância, mana = repositórios, HP = commits, linguagens viram ataques."

    width = 800
    height = 440
    layouts = ("compact", "full")
    full_height = 840

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        if opts.layout == "full":
            return self._render_full(stats, opts, tx)
        return self._render_compact(stats, opts, tx)

    @staticmethod
    def _pt_box(stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        pt = []
        if opts.show("stars"):
            pt.append(f"{tx['atk']} {fmt_compact(stats.total_stars)}")
        if opts.show("followers"):
            pt.append(f"{tx['def']} {fmt_compact(stats.followers)}")
        return " / ".join(pt)

    def _render_compact(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        w, h, lang = self.width, self.height, opts.lang
        tier = rarity(stats)
        light, dark, accent = RARITIES[tier]
        parts = [_defs(tier)]
        parts.append(_foil_card(w, h, 24, tier))

        # Name plate + HP + mana --------------------------------------------------
        parts.append(
            f'<rect x="30" y="28" width="{w - 60}" height="44" rx="10" fill="#000" fill-opacity=".35" stroke="url(#gold)" stroke-width="2.5"/>'
            f'<rect x="30" y="28" width="{w - 60}" height="44" rx="10" fill="url(#metal)" fill-opacity=".14"/>'
            + _sparkle(w - 230, 40, 8, 0.3) + _sparkle(w - 262, 60, 5, 1.2) + _sparkle(w - 196, 66, 4, 0.7)
            + f'<text x="46" y="58" class="r ink"{fit_name(name_of(stats), 520, 23, bold=True)} font-weight="700">{esc(name_of(stats))}</text>'
        )
        if opts.show("commits"):
            parts.append(
                f'<text x="{w - 92}" y="58" text-anchor="end" class="s" font-size="13" font-weight="700" fill="#FCA5A5">HP '
                f'<tspan font-size="22" fill="{INK}">{esc(fmt_compact(stats.total_commits))}</tspan></text>'
            )
        if opts.show("repos"):
            parts.append(
                f'<circle class="orb" cx="{w - 58}" cy="50" r="19" fill="url(#mana)" stroke="{light}" stroke-width="2"/>'
                f'<text x="{w - 58}" y="57" text-anchor="middle" class="s ink" font-size="17" font-weight="800">{min(stats.public_repos, 999)}</text>'
            )

        # Art window -------------------------------------------------------------
        ax, ay, asz = 40, 88, 236
        parts.append(f'<rect x="{ax - 4}" y="{ay - 4}" width="{asz + 8}" height="{asz + 8}" rx="10" fill="url(#gold)"/>'
                     f'<rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="7" fill="url(#art)"/>')
        if opts.show("avatar") and stats.avatar_b64:
            parts.append(
                f'<clipPath id="av"><rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="7"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="{ax}" y="{ay}" width="{asz}" height="{asz}" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>'
            )
        else:
            parts.append(f'<rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="7" fill="url(#holoart)" opacity=".9"/>'
                         f'<rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="7" fill="url(#shine)" opacity=".6"/>'
                         + _emblem(ax, ay, asz, "#B7791F") + _sparkle(ax + 26, ay + 28, 11, 0.4) + _sparkle(ax + asz - 40, ay + asz - 36, 7, 1.3))
        type_line = tx["type_line"].format(type=tx["types"][archetype(stats)])
        parts.append(
            f'<rect x="{ax - 4}" y="{ay + asz + 12}" width="{asz + 8}" height="28" rx="8" fill="url(#metal)" fill-opacity=".22" stroke="{accent}" stroke-opacity=".6"/>'
            f'<text x="{ax + 8}" y="{ay + asz + 31}" class="r ink" font-size="13" font-style="italic">{esc(fit_units(type_line, 34))}</text>'
        )
        # Rarity seal + set number
        parts.append(
            f'<polygon points="{ax + asz - 18},{ay + 10} {ax + asz - 6},{ay + 22} {ax + asz - 18},{ay + 34} {ax + asz - 30},{ay + 22}" '
            f'fill="{accent}" stroke="{light}" stroke-width="1.5"/>'
            f'<text x="{ax}" y="{h - 34}" class="s dim"{fit_name(_set_line(tx, tier, stats, 18), asz + 4, 10)}{_ls(lang, 1)}>'
            f'{esc(_set_line(tx, tier, stats, 18))}</text>'
        )

        # Abilities ------------------------------------------------------------
        bx = 300
        parts.append(_section(bx, 104, tx["abilities"], accent, lang))
        if opts.show("languages"):
            if not stats.languages:
                parts.append(f'<text x="{bx}" y="136" class="r dim" font-size="13" font-style="italic">{esc(tx["no_abilities"])}</text>')
            for i, lng in enumerate(stats.languages[:3]):
                ry = 136 + i * 62
                cost = 3 if lng.percentage >= 40 else 2 if lng.percentage >= 15 else 1
                parts.append("".join(_bolt(bx + 9 + k * 19, ry - 5) for k in range(cost)))
                name_x = bx + 9 + cost * 19 + 4
                dmg = f"{round(lng.percentage)} {tx['dmg']}"
                strike = tx["strike"].format(lang=fit_units(lng.name, 20))
                parts.append(
                    f'<text x="{name_x}" y="{ry}" class="r ink" font-size="17" font-weight="700">'
                    f'{esc(_fit(strike, w - 44 - name_x - _text_px(dmg, 14) - 16, 17))}</text>'
                    f'<text x="{w - 44}" y="{ry}" text-anchor="end" class="s ink" font-size="20" font-weight="800">{round(lng.percentage)}'
                    f'<tspan font-size="11" fill="{DIM}"> {esc(tx["dmg"])}</tspan></text>'
                    f'<text x="{bx}" y="{ry + 21}" class="r dim" font-size="12" font-style="italic">'
                    f'{esc(fit_units(tx["deals"].format(p=f"{lng.percentage:.1f}"), 72))}</text>'
                    f'<line x1="{bx}" y1="{ry + 36}" x2="{w - 44}" y2="{ry + 36}" stroke="{accent}" stroke-opacity=".25"/>'
                )
        else:
            parts.append(f'<text x="{bx}" y="136" class="r dim" font-size="13" font-style="italic">{esc(tx["hidden"])}</text>')

        # Flavor + relics ----------------------------------------------------------
        flavor = stats.bio or tx["flavor"].format(n=stats.account_age_years)
        parts.append(f'<text x="{bx}" y="334" class="r dim" font-size="12.5" font-style="italic">“{esc(fit_units(flavor, 64))}”</text>')
        if opts.show("top_repos") and stats.top_repos:
            relics = " · ".join(fit_units(r.name, 18) for r in stats.top_repos[:3])
            relics = _fit(relics, w - 44 - bx - _text_px(tx["relics"], 11) - 10, 11)
            parts.append(f'<text x="{bx}" y="358" class="s" font-size="11" fill="{accent}">{esc(tx["relics"])} '
                         f'<tspan class="ink">{esc(relics)}</tspan></text>')

        # Power / toughness box -----------------------------------------------------
        text = self._pt_box(stats, opts, tx)
        bw = 0.0
        if text:
            bw = _text_px(text, 15) + 28
            parts.append(
                f'<rect x="{w - 44 - bw:.1f}" y="{h - 72}" width="{bw:.1f}" height="34" rx="17" fill="url(#gold)" stroke="#FEF3C7"/>'
                f'<text x="{w - 44 - bw / 2:.1f}" y="{h - 49}" text-anchor="middle" class="s" font-size="16" font-weight="800" fill="#3B2203">{esc(text)}</text>'
            )
        if opts.show("prs") or opts.show("streak"):
            extra = []
            if opts.show("prs"):
                extra.append(tx["prs_line"].format(n=fmt_int(stats.total_prs)))
            if opts.show("streak"):
                extra.append(tx["streak_line"].format(n=stats.streak_days))
            parts.append(f'<text x="{bx}" y="{h - 49}" class="s dim" font-size="11">'
                         f'{esc(_fit(" · ".join(extra), w - 44 - bw - bx - 12, 11))}</text>')
        if opts.custom_title:
            parts.append(f'<text x="{w / 2}" y="{h - 4}" text-anchor="middle" class="s" font-size="9" fill="{PANEL}"'
                         f'{_ls(lang, 2)}>{esc(fit_units(opts.custom_title.upper(), 60))}</text>')
        parts.append(_sweep(w, h, 24))
        return svg_document(w, h, "".join(parts), style=STYLE, title=tx["title"].format(user=stats.username),
                            desc=tx["desc"].format(tier=tx["rarity"][tier], commits=stats.total_commits,
                                                   repos=stats.public_repos))

    # ------------------------------------------------------------------ full layout

    def _render_full(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        w, h, lang = self.width, self.full_height, opts.lang
        tier = rarity(stats)
        light, dark, accent = RARITIES[tier]
        parts = [_defs(tier), _full_defs()]
        parts.append(_foil_card(w, h, 26, tier))

        # Name plate ------------------------------------------------------------
        parts.append(
            f'<rect x="30" y="28" width="{w - 60}" height="48" rx="10" fill="#000" fill-opacity=".35" stroke="url(#gold)" stroke-width="2.5"/>'
            f'<rect x="30" y="28" width="{w - 60}" height="48" rx="10" fill="url(#metal)" fill-opacity=".14"/>'
            + _sparkle(w - 230, 40, 8, 0.3) + _sparkle(w - 262, 60, 5, 1.2) + _sparkle(w - 196, 66, 4, 0.7)
            + f'<text x="46" y="60" class="r ink"{fit_name(name_of(stats), 520, 24, bold=True)} font-weight="700">{esc(name_of(stats))}</text>'
        )
        if opts.show("commits"):
            parts.append(
                f'<text x="{w - 94}" y="61" text-anchor="end" class="s" font-size="13" font-weight="700" fill="#FCA5A5">HP '
                f'<tspan font-size="23" fill="{INK}">{esc(fmt_compact(stats.total_commits))}</tspan></text>'
            )
        if opts.show("repos"):
            parts.append(
                f'<circle class="orb" cx="{w - 58}" cy="52" r="20" fill="url(#mana)" stroke="{light}" stroke-width="2"/>'
                f'<text x="{w - 58}" y="59" text-anchor="middle" class="s ink" font-size="17" font-weight="800">{min(stats.public_repos, 999)}</text>'
            )

        # Art window + type line ------------------------------------------------
        ax, ay, asz = 40, 92, 236
        parts.append(f'<rect x="{ax - 4}" y="{ay - 4}" width="{asz + 8}" height="{asz + 8}" rx="10" fill="url(#gold)"/>'
                     f'<rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="7" fill="url(#art)"/>')
        if opts.show("avatar") and stats.avatar_b64:
            parts.append(
                f'<clipPath id="av"><rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="7"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="{ax}" y="{ay}" width="{asz}" height="{asz}" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>'
            )
        else:
            parts.append(f'<rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="7" fill="url(#holoart)" opacity=".9"/>'
                         f'<rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="7" fill="url(#shine)" opacity=".6"/>'
                         + _emblem(ax, ay, asz, "#B7791F") + _sparkle(ax + 26, ay + 28, 11, 0.4) + _sparkle(ax + asz - 40, ay + asz - 36, 7, 1.3))
        parts.append(_gem(ax + asz - 18, ay + 22, 12, accent, light))
        type_line = tx["type_line"].format(type=tx["types"][archetype(stats)])
        parts.append(
            f'<rect x="{ax - 4}" y="{ay + asz + 12}" width="{asz + 8}" height="28" rx="8" fill="url(#metal)" fill-opacity=".22" stroke="{accent}" stroke-opacity=".6"/>'
            f'<text x="{ax + 8}" y="{ay + asz + 31}" class="r ink" font-size="13" font-style="italic">{esc(fit_units(type_line, 34))}</text>'
        )

        # Abilities (all languages) -------------------------------------------------
        bx, right = 300, w - 44
        parts.append(_section(bx, 106, tx["abilities"], accent, lang))
        if not opts.show("languages"):
            parts.append(f'<text x="{bx}" y="138" class="r dim" font-size="13" font-style="italic">{esc(tx["hidden"])}</text>')
        elif not stats.languages:
            parts.append(f'<rect x="{bx}" y="120" width="{right - bx}" height="196" rx="10" fill="none" stroke="{accent}" stroke-opacity=".3" stroke-dasharray="6 5"/>'
                         f'<text x="{(bx + right) / 2}" y="214" text-anchor="middle" class="r dim" font-size="14" font-style="italic">{esc(tx["no_abilities"])}</text>'
                         f'<text x="{(bx + right) / 2}" y="234" text-anchor="middle" class="s dim" font-size="10.5">{esc(tx["lang_hint"])}</text>')
        for i, lng in enumerate(stats.languages[:5] if opts.show("languages") else []):
            ry = 136 + i * 44
            cost = 3 if lng.percentage >= 40 else 2 if lng.percentage >= 15 else 1
            parts.append("".join(_bolt(bx + 9 + k * 19, ry - 5) for k in range(cost)))
            name_x = bx + 9 + cost * 19 + 4
            dmg = f"{round(lng.percentage)} {tx['dmg']}"
            strike = tx["strike"].format(lang=fit_units(lng.name, 20))
            parts.append(
                f'<text x="{name_x}" y="{ry}" class="r ink" font-size="16" font-weight="700">'
                f'{esc(_fit(strike, right - name_x - _text_px(dmg, 13) - 16, 16))}</text>'
                f'<text x="{right}" y="{ry}" text-anchor="end" class="s ink" font-size="19" font-weight="800">{round(lng.percentage)}'
                f'<tspan font-size="10" fill="{DIM}"> {esc(tx["dmg"])}</tspan></text>'
                f'<rect x="{bx}" y="{ry + 9}" width="{right - bx}" height="4" rx="2" fill="#fff" fill-opacity=".06"/>'
                f'<rect class="grow" style="animation-delay:{0.1 * i:.1f}s" x="{bx}" y="{ry + 9}" '
                f'width="{max(2.0, (right - bx) * lng.percentage / 100):.1f}" height="4" rx="2" fill="{esc(lng.color)}"/>'
            )
        flavor = stats.bio or tx["flavor"].format(n=stats.account_age_years)
        parts.append(
            f'<line x1="{bx}" y1="{ay + asz + 4}" x2="{right}" y2="{ay + asz + 4}" stroke="{accent}" stroke-opacity=".25"/>'
            f'<text x="{bx}" y="{ay + asz + 31}" class="r dim" font-size="12.5" font-style="italic">“{esc(fit_units(flavor, 64))}”</text>'
        )

        # Battle stats tiles ---------------------------------------------------------
        parts.append(self._battle_stats(stats, opts, tx, bx, 388, right, accent))

        # Charge log heatmap + weekday bars ------------------------------------------
        parts.append(self._charge_log(stats, opts, tx, ax - 4, 388, accent))

        # Deck list (top 10) ----------------------------------------------------------
        parts.append(self._deck_list(stats, opts, tx, 36, 548, w - 72, accent))

        # Footer: set line + power/toughness -------------------------------------------
        fy = h - 52
        parts.append(f'<line x1="36" y1="{fy - 24}" x2="{w - 36}" y2="{fy - 24}" stroke="{accent}" stroke-opacity=".25"/>')
        parts.append(
            f'<text x="40" y="{fy}" class="s dim"{fit_name(_set_line(tx, tier, stats, 22), 420, 10)}{_ls(lang, 1)}>'
            f'{esc(_set_line(tx, tier, stats, 22))}</text>'
        )
        text = self._pt_box(stats, opts, tx)
        if text:
            bw = _text_px(text, 14) + 28
            parts.append(
                f'<rect x="{w - 44 - bw:.1f}" y="{fy - 17}" width="{bw:.1f}" height="30" rx="15" fill="url(#gold)" stroke="#FEF3C7"/>'
                f'<text x="{w - 44 - bw / 2:.1f}" y="{fy + 4}" text-anchor="middle" class="s" font-size="15" font-weight="800" fill="#3B2203">{esc(text)}</text>'
            )
        if opts.custom_title:
            parts.append(f'<text x="{w / 2}" y="{h - 4}" text-anchor="middle" class="s" font-size="9" fill="{PANEL}"'
                         f'{_ls(lang, 2)}>{esc(fit_units(opts.custom_title.upper(), 60))}</text>')
        shown = min(10, len(stats.top_repos))
        parts.append(_sweep(w, h, 26))
        return svg_document(w, h, "".join(parts), style=STYLE + FULL_STYLE, title=tx["title"].format(user=stats.username),
                            desc=tx["desc_full"].format(tier=tx["rarity"][tier], commits=stats.total_commits,
                                                        repos=stats.public_repos, n=shown))

    def _battle_stats(self, stats: UserStats, opts: RenderOptions, tx: dict, x: float, y: float, right: float,
                      accent: str) -> str:
        codes, labels = tx["codes"], tx["labels"]
        items = [
            ("commits", "commits", stats.total_commits, "#FCA5A5"),
            ("prs", "prs", stats.total_prs, "#93C5FD"),
            ("issues", "issues", stats.total_issues, "#FDBA74"),
            ("stars", "stars", stats.total_stars, "#FDE68A"),
            ("forks", "forks", stats.total_forks, "#A7F3D0"),
            ("followers", "followers", stats.followers, "#C4B5FD"),
            ("activity", "activity", stats.contributions_last_year, "#86EFAC"),
            ("streak", "streak", stats.streak_days, "#F9A8D4"),
            ("streak", "best", stats.longest_streak_days, "#F9A8D4"),
            ("age", "age", stats.account_age_years, "#CBD5E1"),
        ]
        items = [i for i in items if opts.show(i[0])]
        lang = opts.lang
        out = [_section(x, y, tx["battle"], accent, lang)]
        if not items:
            out.append(f'<text x="{x}" y="{y + 32}" class="r dim" font-size="13" font-style="italic">{esc(tx["sealed"])}</text>')
            return "".join(out)
        cols, gap = 5, 6
        tw = (right - x - gap * (cols - 1)) / cols
        label_size = 7.5 if lang not in NO_SPACING else 8
        for i, (_, key, value, color) in enumerate(items):
            col, row = i % cols, i // cols
            tx_, ty = x + col * (tw + gap), y + 12 + row * 56
            label = _fit(labels[key], tw - 8, label_size + (0 if lang in NO_SPACING else 1))
            out.append(
                f'<g class="deal" style="animation-delay:{0.04 * i:.2f}s">'
                f'<rect x="{tx_:.1f}" y="{ty}" width="{tw:.1f}" height="50" rx="7" fill="{color}" fill-opacity=".07" stroke="{color}" stroke-opacity=".75" stroke-width="1.3"/>'
                f'<text x="{tx_ + 8:.1f}" y="{ty + 15}" class="s" font-size="9" font-weight="800" fill="{color}">{esc(codes[key])}</text>'
                f'<text x="{tx_ + tw / 2:.1f}" y="{ty + 33}" text-anchor="middle" class="s ink" font-size="17" font-weight="800">{esc(fmt_compact(value))}</text>'
                f'<text x="{tx_ + tw / 2:.1f}" y="{ty + 45}" text-anchor="middle" class="s dim" font-size="{label_size:g}" font-weight="700"'
                f'{_ls(lang, 0.8)}>{esc(label)}</text></g>'
            )
        return "".join(out)

    def _charge_log(self, stats: UserStats, opts: RenderOptions, tx: dict, x: float, y: float, accent: str) -> str:
        lang = opts.lang
        out = [_section(x + 4, y, tx["charge"], accent, lang, max_px=232)]
        if not opts.show("activity"):
            out.append(f'<text x="{x + 4}" y="{y + 32}" class="r dim" font-size="13" font-style="italic">{esc(tx["charge_hidden"])}</text>')
            return "".join(out)
        cell, gap = 10, 3
        gx, gy = x + 18, y + 14
        days = tx["wd"]
        for d in range(7):
            out.append(f'<text x="{x + 4}" y="{gy + d * (cell + gap) + 8.5}" class="s dim" font-size="7.5" font-weight="700">{esc(days[d])}</text>')
        activity = stats.recent_activity[-84:]
        if not activity or not any(activity):
            for d in range(7):
                for c in range(13):
                    out.append(f'<rect x="{gx + c * (cell + gap)}" y="{gy + d * (cell + gap)}" width="{cell}" height="{cell}" rx="2" fill="#fff" fill-opacity=".05"/>')
            msg = _fit(tx["no_mana"], 160, 11.5)
            mw = _text_px(msg, 10.5) + 20
            out.append(f'<rect x="{gx + 85 - mw / 2:.1f}" y="{gy + 34}" width="{mw:.1f}" height="22" rx="6" fill="{PANEL}" fill-opacity=".9"/>')
            out.append(f'<text x="{gx + 85}" y="{gy + 49}" text-anchor="middle" class="r ink" font-size="11.5" font-style="italic">{esc(msg)}</text>')
        else:
            try:
                end = date.fromisoformat(stats.recent_activity_end) if stats.recent_activity_end else date.today()
            except ValueError:
                end = date.today()
            start = end - timedelta(days=len(activity) - 1)
            first_monday = start - timedelta(days=start.weekday())
            peak = max(activity)
            for d in range(7):
                for c in range(13):
                    out.append(f'<rect x="{gx + c * (cell + gap)}" y="{gy + d * (cell + gap)}" width="{cell}" height="{cell}" rx="2" fill="#fff" fill-opacity=".03"/>')
            for i, count in enumerate(activity):
                day = start + timedelta(days=i)
                col = (day - first_monday).days // 7
                if col > 12:
                    continue
                level = 0 if count == 0 else min(4, 1 + int(3 * count / peak))
                out.append(f'<rect x="{gx + col * (cell + gap)}" y="{gy + day.weekday() * (cell + gap)}" width="{cell}" height="{cell}" '
                           f'rx="2" fill="{MANA_HEAT[level]}"/>')
        # weekday "mana curve": one bar per row, peak day highlighted
        totals = list(stats.weekday_totals[:7]) + [0] * max(0, 7 - len(stats.weekday_totals))
        top = max(totals) if any(totals) else 0
        bx0 = gx + 13 * (cell + gap) + 6
        for d, total in enumerate(totals):
            bw = 40 * total / top if top else 0
            is_peak = top and total == top
            out.append(f'<rect x="{bx0}" y="{gy + d * (cell + gap) + 2}" width="40" height="{cell - 4}" rx="3" fill="#fff" fill-opacity=".05"/>')
            if bw:
                out.append(f'<rect class="grow" x="{bx0}" y="{gy + d * (cell + gap) + 2}" width="{max(bw, 2):.1f}" height="{cell - 4}" rx="3" '
                           f'fill="{"#FACC15" if is_peak else "#60A5FA"}" fill-opacity="{1 if is_peak else .7}"/>')
        foot_y = gy + 7 * (cell + gap) + 12
        year = esc(fmt_compact(stats.contributions_last_year))
        if top:
            peak_day = esc(weekday_name(totals.index(top), lang))
            # The template is ours (no markup), so escape it and drop the bold values in afterwards.
            line = esc(tx["peak"]).format(day=f'<tspan class="ink" font-weight="700">{peak_day}</tspan>',
                                          n=f'<tspan class="ink" font-weight="700">{year}</tspan>')
        else:
            line = esc(tx["contrib"]).format(n=year)
        out.append(f'<text x="{x + 4}" y="{foot_y}" class="s dim" font-size="10">{line}</text>')
        return "".join(out)

    def _deck_list(self, stats: UserStats, opts: RenderOptions, tx: dict, x: float, y: float, width: float,
                   accent: str) -> str:
        lang = opts.lang
        repos = stats.top_repos[:10] if opts.show("top_repos") else []
        count = f"{len(repos)}/10" if opts.show("top_repos") else ""
        out = [_section(x + 4, y, tx["deck"], accent, lang, max_px=width - 60),
               f'<text x="{x + width - 4}" y="{y}" text-anchor="end" class="s dim" font-size="10" font-weight="700" letter-spacing="1">{count}</text>']
        if not opts.show("top_repos"):
            out.append(f'<text x="{x + width / 2}" y="{y + 100}" text-anchor="middle" class="r dim" font-size="14" font-style="italic">'
                       f'{esc(tx["face_down"])}</text>')
            return "".join(out)
        if not repos:
            out.append(
                f'<rect x="{x}" y="{y + 14}" width="{width}" height="186" rx="10" fill="none" stroke="{accent}" stroke-opacity=".35" stroke-dasharray="6 5"/>'
                f'<text x="{x + width / 2}" y="{y + 100}" text-anchor="middle" class="r ink" font-size="16" font-style="italic">{esc(tx["no_relics"])}</text>'
                f'<text x="{x + width / 2}" y="{y + 122}" text-anchor="middle" class="s dim" font-size="11">{esc(tx["publish"])}</text>'
            )
            return "".join(out)
        gap, rh = 12, 34
        cw = (width - gap) / 2
        for i in range(10):
            col, row = i // 5, i % 5
            cx, cy = x + col * (cw + gap), y + 14 + row * (rh + 4)
            if i >= len(repos):
                out.append(
                    f'<rect x="{cx:.1f}" y="{cy}" width="{cw:.1f}" height="{rh}" rx="7" fill="none" stroke="{DIM}" stroke-opacity=".25" stroke-dasharray="4 4"/>'
                    f'<text x="{cx + cw / 2:.1f}" y="{cy + 21}" text-anchor="middle" class="s dim" font-size="9.5"{_ls(lang, 2)} '
                    f'fill-opacity=".6">{esc(tx["empty"])}</text>'
                )
                continue
            repo = repos[i]
            r_tier = _repo_rarity(repo.stars)
            r_light, _, r_accent = RARITIES[r_tier]
            meta = f"{_fit(repo.primary_language or tx['unknown'], cw - 210, 9)} · {tx['rarity'][r_tier]}"
            out.append(
                f'<g class="deal" style="animation-delay:{0.25 + 0.05 * i:.2f}s">'
                f'<rect x="{cx:.1f}" y="{cy}" width="{cw:.1f}" height="{rh}" rx="7" fill="url(#slot)" stroke="{r_accent}" stroke-width="1.5"/>'
                f'<rect x="{cx + 3:.1f}" y="{cy + 3}" width="4" height="{rh - 6}" rx="2" fill="{esc(repo.language_color)}"/>'
                f'<text x="{cx + 26:.1f}" y="{cy + 22}" text-anchor="middle" class="r" font-size="15" font-weight="700" fill="{r_light}">{i + 1}</text>'
                + _gem(cx + 46, cy + rh / 2, 6, r_accent, r_light)
                + f'<text x="{cx + 60:.1f}" y="{cy + 15}" class="r ink" font-size="13" font-weight="700">{esc(_fit(repo.name, cw - 150, 13))}</text>'
                f'<text x="{cx + 60:.1f}" y="{cy + 28}" class="s dim" font-size="9">{esc(_fit(meta, cw - 140, 9))}</text>'
                f'<text x="{cx + cw - 10:.1f}" y="{cy + 15}" text-anchor="end" class="s" font-size="12" font-weight="800" fill="#FDE68A">★ {esc(fmt_compact(repo.stars))}</text>'
                f'<text x="{cx + cw - 10:.1f}" y="{cy + 28}" text-anchor="end" class="s dim" font-size="9.5">⑂ {esc(fmt_compact(repo.forks))}</text></g>'
            )
        return "".join(out)

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = self.width, 200
        prefix_units = text_units(tx["missing"].format(detail=""))
        line = tx["missing"].format(detail=fit_units(detail, max(20, 96 - prefix_units)))
        body = (
            _defs("RARE")
            + f'<rect width="{w}" height="{h}" rx="22" fill="url(#metal)"/>'
            + f'<rect x="14" y="14" width="{w - 28}" height="{h - 28}" rx="14" fill="{PANEL}"/>'
            + f'<text x="{w / 2}" y="84" text-anchor="middle" class="r ink" font-size="28" font-weight="700">{esc(fit_units(title, 36))}</text>'
            + f'<text x="{w / 2}" y="116" text-anchor="middle" class="r dim" font-size="14" font-style="italic">'
            + f'{esc(_fit(line, w - 60, 12))}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = 540, 64
        text = tx["visitor"].format(label=fit_units(label, 30))
        body = (
            _defs("EPIC")
            + f'<rect width="{w}" height="{h}" rx="14" fill="url(#metal)"/>'
            + f'<rect x="5" y="5" width="{w - 10}" height="{h - 10}" rx="10" fill="{PANEL}"/>'
            + '<circle class="orb" cx="34" cy="32" r="13" fill="url(#mana)"/>'
            + f'<text x="58" y="38" class="r ink" font-size="15" font-weight="700">{esc(_fit(text, w - 80, 13))}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=text)

