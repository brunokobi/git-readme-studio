import math
import unicodedata
from datetime import date, timedelta

from ..i18n import fit as fit_units
from ..i18n import is_wide, pick, weekday_name
from ..models import UserStats
from .base import fit_name, name_of, name_width  # never cut the owner's name or login
from .base import (
    SANS, RenderOptions, Theme, archetype, esc, fmt_compact, fmt_int, log_score, pixel_frame, svg_document,
    truncate,
)

SERIF = "'Palatino Linotype','Book Antiqua',Palatino,Georgia,'Times New Roman',serif"

TEXT = {
    "en": {
        "classes": {"data": "Data Alchemist", "frontend": "Frontend Illusionist", "backend": "Backend Cleric",
                    "systems": "Systems Paladin", "enterprise": "Enterprise Knight", "devops": "DevOps Ranger",
                    "mobile": "Mobile Bard", "general": "Wandering Coder"},
        "rarities": ("Legendary", "Epic", "Rare", "Uncommon", "Common"),
        "days": ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"),
        "level_line": "Level {level} {role}",
        "epithet": "of {place}",
        "xp": "XP",
        "attributes": "ATTRIBUTES", "attributes_hidden": "Attributes concealed",
        "str": ("STR", "Strength"), "int": ("INT", "Intellect"), "cha": ("CHA", "Charisma"), "dex": ("DEX", "Dexterity"),
        "str_detail": "{n} commits", "int_detail": "{n} languages mastered",
        "cha_detail": "{stars} stars · {followers} followers", "dex_detail": "{prs} PRs · {streak}d streak",
        "spellbook": "SPELLBOOK", "no_spells": "No spells learned yet",
        "items": "LEGENDARY ITEMS", "items_empty": "Inventory empty",
        "chronicle": "CHRONICLE", "chronicle_sealed": "The chronicle is sealed",
        "longest_streak": "LONGEST STREAK", "n_days": "{n} days", "deeds_year": "DEEDS THIS YEAR",
        "favored_day": "FAVORED DAY", "none_yet": "None yet", "forks_spawned": "FORKS SPAWNED",
        "companions": "COMPANIONS", "years_adventuring": "YEARS ADVENTURING",
        "inventory": "INVENTORY · LEGENDARY ITEMS", "inventory_empty": "The inventory is empty",
        "inventory_hint": "Forge a public repository and it will appear here as your first legendary item",
        "empty_slot": "— empty slot —",
        "quest_log": "QUEST LOG", "no_quests": "No quests recorded yet",
        "days_on_quest": "DAYS ON QUEST", "best_day": "BEST DAY", "n_deeds": "{n} deeds",
        "favored_days": "FAVORED DAYS", "no_tales": "The calendar holds no tales yet",
        "footer": "Adventuring for {years} years · {repos} quests · {followers} companions",
        "footer_curses": " · {issues} curses lifted",
        "title": "GitHub stats of @{user}",
        "desc": "{commits} commits, {stars} stars",
        "desc_full": "top {n} repositories, {commits} commits, {stars} stars",
        "oracle": "The oracle speaks: {detail}",
        "visitor": "A traveler arrives from {place}",
        "hp": "HP", "mp": "MP",
        "hp_title": "HP: {n} contributions in the last year", "mp_title": "MP: {cur}-day streak, record {best}",
    },
    "pt": {
        "classes": {"data": "Alquimista de Dados", "frontend": "Ilusionista do Frontend", "backend": "Clérigo do Backend",
                    "systems": "Paladino de Sistemas", "enterprise": "Cavaleiro Corporativo", "devops": "Patrulheiro DevOps",
                    "mobile": "Bardo Mobile", "general": "Programador Errante"},
        "rarities": ("Lendário", "Épico", "Raro", "Incomum", "Comum"),
        "days": ("Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"),
        "level_line": "{role} nível {level}",
        "epithet": "de {place}",
        "xp": "XP",
        "attributes": "ATRIBUTOS", "attributes_hidden": "Atributos ocultos",
        "str": ("FOR", "Força"), "int": ("INT", "Inteligência"), "cha": ("CAR", "Carisma"), "dex": ("DES", "Destreza"),
        "str_detail": "{n} commits", "int_detail": "{n} linguagens dominadas",
        "cha_detail": "{stars} estrelas · {followers} seguidores", "dex_detail": "{prs} PRs · sequência de {streak}d",
        "spellbook": "GRIMÓRIO", "no_spells": "Nenhum feitiço aprendido ainda",
        "items": "ITENS LENDÁRIOS", "items_empty": "Inventário vazio",
        "chronicle": "CRÔNICA", "chronicle_sealed": "A crônica está selada",
        "longest_streak": "MAIOR SEQUÊNCIA", "n_days": "{n} dias", "deeds_year": "FEITOS NO ANO",
        "favored_day": "DIA FAVORITO", "none_yet": "Nenhum", "forks_spawned": "FORKS GERADOS",
        "companions": "COMPANHEIROS", "years_adventuring": "ANOS DE AVENTURA",
        "inventory": "INVENTÁRIO · ITENS LENDÁRIOS", "inventory_empty": "O inventário está vazio",
        "inventory_hint": "Forje um repositório público e ele aparecerá aqui como seu primeiro item lendário",
        "empty_slot": "— espaço vazio —",
        "quest_log": "DIÁRIO DE MISSÕES", "no_quests": "Nenhuma missão registrada ainda",
        "days_on_quest": "DIAS EM MISSÃO", "best_day": "MELHOR DIA", "n_deeds": "{n} feitos",
        "favored_days": "DIAS FAVORITOS", "no_tales": "O calendário ainda não guarda histórias",
        "footer": "Em aventura há {years} anos · {repos} missões · {followers} companheiros",
        "footer_curses": " · {issues} maldições quebradas",
        "title": "Estatísticas do GitHub de @{user}",
        "desc": "{commits} commits, {stars} estrelas",
        "desc_full": "top {n} repositórios, {commits} commits, {stars} estrelas",
        "oracle": "O oráculo diz: {detail}",
        "visitor": "Um viajante chega de {place}",
        "hp": "HP", "mp": "MP",
        "hp_title": "HP: {n} contribuições no último ano", "mp_title": "MP: sequência de {cur} dias, recorde {best}",
    },
    "hi": {
        "classes": {"data": "डेटा कीमियागर", "frontend": "फ्रंटएंड मायावी", "backend": "बैकएंड पुरोहित",
                    "systems": "सिस्टम्स पलाडिन", "enterprise": "एंटरप्राइज़ योद्धा", "devops": "DevOps रेंजर",
                    "mobile": "मोबाइल चारण", "general": "घुमंतू कोडर"},
        "rarities": ("पौराणिक", "महाकाव्य", "दुर्लभ", "असामान्य", "सामान्य"),
        "days": ("सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"),
        "level_line": "स्तर {level} {role}",
        "epithet": "{place} से",
        "xp": "XP",
        "attributes": "गुण", "attributes_hidden": "गुण छिपे हुए हैं",
        "str": ("बल", "शक्ति"), "int": ("बुद्धि", "बुद्धिमत्ता"), "cha": ("आभा", "आकर्षण"), "dex": ("फुर्ती", "चपलता"),
        "str_detail": "{n} कमिट", "int_detail": "{n} भाषाओं में महारत",
        "cha_detail": "{stars} स्टार · {followers} फ़ॉलोअर", "dex_detail": "{prs} PR · {streak} दिन की स्ट्रीक",
        "spellbook": "मंत्र-पुस्तक", "no_spells": "अभी कोई मंत्र नहीं सीखा",
        "items": "पौराणिक वस्तुएँ", "items_empty": "भंडार ख़ाली",
        "chronicle": "गाथा", "chronicle_sealed": "गाथा मुहरबंद है",
        "longest_streak": "सबसे लंबी स्ट्रीक", "n_days": "{n} दिन", "deeds_year": "इस साल के कारनामे",
        "favored_day": "प्रिय दिन", "none_yet": "अभी नहीं", "forks_spawned": "बने फ़ोर्क",
        "companions": "साथी", "years_adventuring": "रोमांच के वर्ष",
        "inventory": "भंडार · पौराणिक वस्तुएँ", "inventory_empty": "भंडार ख़ाली है",
        "inventory_hint": "एक सार्वजनिक रिपॉज़िटरी गढ़ें, वह यहाँ आपकी पहली पौराणिक वस्तु बनकर दिखेगी",
        "empty_slot": "— ख़ाली खाना —",
        "quest_log": "अभियान डायरी", "no_quests": "अभी कोई अभियान दर्ज नहीं",
        "days_on_quest": "अभियान के दिन", "best_day": "सबसे अच्छा दिन", "n_deeds": "{n} कारनामे",
        "favored_days": "प्रिय दिन", "no_tales": "कैलेंडर में अभी कोई कथा नहीं",
        "footer": "{years} वर्षों से रोमांच पर · {repos} अभियान · {followers} साथी",
        "footer_curses": " · {issues} शाप तोड़े",
        "title": "@{user} के GitHub आँकड़े",
        "desc": "{commits} कमिट, {stars} स्टार",
        "desc_full": "शीर्ष {n} रिपॉज़िटरी, {commits} कमिट, {stars} स्टार",
        "oracle": "भविष्यवक्ता कहता है: {detail}",
        "visitor": "{place} से एक यात्री आया है",
        "hp": "HP", "mp": "MP",
        "hp_title": "HP: पिछले साल {n} योगदान", "mp_title": "MP: {cur} दिन की स्ट्रीक, रिकॉर्ड {best}",
    },
    "zh": {
        "classes": {"data": "数据炼金术士", "frontend": "前端幻术师", "backend": "后端牧师",
                    "systems": "系统圣骑士", "enterprise": "企业骑士", "devops": "DevOps 游侠",
                    "mobile": "移动吟游诗人", "general": "流浪码士"},
        "rarities": ("传说", "史诗", "稀有", "优秀", "普通"),
        "days": ("星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"),
        "level_line": "{level} 级{role}",
        "epithet": "来自{place}",
        "xp": "经验",
        "attributes": "属性", "attributes_hidden": "属性已隐藏",
        "str": ("力", "力量"), "int": ("智", "智力"), "cha": ("魅", "魅力"), "dex": ("敏", "敏捷"),
        "str_detail": "{n} 次提交", "int_detail": "精通 {n} 种语言",
        "cha_detail": "{stars} 星标 · {followers} 关注者", "dex_detail": "{prs} 个 PR · 连续 {streak} 天",
        "spellbook": "魔法书", "no_spells": "尚未习得任何法术",
        "items": "传说装备", "items_empty": "背包空空",
        "chronicle": "编年史", "chronicle_sealed": "编年史已封存",
        "longest_streak": "最长连续", "n_days": "{n} 天", "deeds_year": "今年事迹",
        "favored_day": "吉日", "none_yet": "暂无", "forks_spawned": "衍生复刻",
        "companions": "同伴", "years_adventuring": "冒险年数",
        "inventory": "背包 · 传说装备", "inventory_empty": "背包空空如也",
        "inventory_hint": "锻造一个公开仓库，它就会作为你的第一件传说装备出现在这里",
        "empty_slot": "— 空栏位 —",
        "quest_log": "任务日志", "no_quests": "尚无任务记录",
        "days_on_quest": "冒险天数", "best_day": "最佳单日", "n_deeds": "{n} 项事迹",
        "favored_days": "吉日", "no_tales": "日历上尚无传说",
        "footer": "冒险 {years} 年 · {repos} 个任务 · {followers} 位同伴",
        "footer_curses": " · 解除 {issues} 个诅咒",
        "title": "@{user} 的 GitHub 统计",
        "desc": "{commits} 次提交，{stars} 星标",
        "desc_full": "前 {n} 个仓库，{commits} 次提交，{stars} 星标",
        "oracle": "神谕：{detail}",
        "visitor": "一位旅人自{place}而来",
        "hp": "HP", "mp": "MP",
        "hp_title": "HP：过去一年 {n} 次贡献", "mp_title": "MP：连续 {cur} 天，最高 {best} 天",
    },
    "ja": {
        "classes": {"data": "データ錬金術師", "frontend": "フロントエンド幻術師", "backend": "バックエンド僧侶",
                    "systems": "システム聖騎士", "enterprise": "エンタープライズ騎士", "devops": "DevOps レンジャー",
                    "mobile": "モバイル吟遊詩人", "general": "放浪のコーダー"},
        "rarities": ("レジェンド", "エピック", "レア", "アンコモン", "コモン"),
        "days": ("月曜日", "火曜日", "水曜日", "木曜日", "金曜日", "土曜日", "日曜日"),
        "level_line": "レベル{level} {role}",
        "epithet": "{place}出身",
        "xp": "EXP",
        "attributes": "ステータス", "attributes_hidden": "ステータスは秘匿されている",
        "str": ("力", "ちから"), "int": ("知", "かしこさ"), "cha": ("魅", "みりょく"), "dex": ("速", "すばやさ"),
        "str_detail": "{n} コミット", "int_detail": "{n} 言語を習得",
        "cha_detail": "{stars} スター · {followers} フォロワー", "dex_detail": "{prs} PR · {streak}日連続",
        "spellbook": "魔導書", "no_spells": "まだ呪文を覚えていない",
        "items": "伝説の装備", "items_empty": "所持品なし",
        "chronicle": "年代記", "chronicle_sealed": "年代記は封印されている",
        "longest_streak": "最長連続", "n_days": "{n} 日", "deeds_year": "今年の功績",
        "favored_day": "得意な曜日", "none_yet": "まだなし", "forks_spawned": "派生フォーク",
        "companions": "仲間", "years_adventuring": "冒険の年数",
        "inventory": "所持品 · 伝説の装備", "inventory_empty": "所持品は空っぽだ",
        "inventory_hint": "公開リポジトリを鍛え上げれば、最初の伝説の装備としてここに現れる",
        "empty_slot": "— 空きスロット —",
        "quest_log": "冒険の記録", "no_quests": "まだ冒険の記録はない",
        "days_on_quest": "冒険した日", "best_day": "最高の日", "n_deeds": "功績 {n}",
        "favored_days": "得意な曜日", "no_tales": "暦にはまだ物語がない",
        "footer": "冒険歴 {years} 年 · クエスト {repos} · 仲間 {followers}",
        "footer_curses": " · 解いた呪い {issues}",
        "title": "@{user} の GitHub 統計",
        "desc": "{commits} コミット、{stars} スター",
        "desc_full": "上位 {n} リポジトリ、{commits} コミット、{stars} スター",
        "oracle": "神託いわく：{detail}",
        "visitor": "{place}から旅人が来訪",
        "hp": "HP", "mp": "MP",
        "hp_title": "HP：過去1年の貢献 {n}", "mp_title": "MP：{cur}日連続（最高 {best}日）",
    },
    "de": {
        "classes": {"data": "Daten-Alchemist", "frontend": "Frontend-Illusionist", "backend": "Backend-Kleriker",
                    "systems": "System-Paladin", "enterprise": "Konzern-Ritter", "devops": "DevOps-Waldläufer",
                    "mobile": "Mobile-Barde", "general": "Wandernder Coder"},
        "rarities": ("Legendär", "Episch", "Selten", "Ungewöhnlich", "Gewöhnlich"),
        "days": ("Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"),
        "level_line": "{role} der Stufe {level}",
        "epithet": "aus {place}",
        "xp": "EP",
        "attributes": "ATTRIBUTE", "attributes_hidden": "Attribute verborgen",
        "str": ("STÄ", "Stärke"), "int": ("INT", "Intelligenz"), "cha": ("CHA", "Charisma"), "dex": ("GES", "Geschick"),
        "str_detail": "{n} Commits", "int_detail": "{n} Sprachen gemeistert",
        "cha_detail": "{stars} Sterne · {followers} Follower", "dex_detail": "{prs} PRs · {streak} Tage Serie",
        "spellbook": "ZAUBERBUCH", "no_spells": "Noch keine Zauber erlernt",
        "items": "LEGENDÄRE SCHÄTZE", "items_empty": "Inventar leer",
        "chronicle": "CHRONIK", "chronicle_sealed": "Die Chronik ist versiegelt",
        "longest_streak": "LÄNGSTE SERIE", "n_days": "{n} Tage", "deeds_year": "TATEN DIESES JAHR",
        "favored_day": "LIEBLINGSTAG", "none_yet": "Noch keiner", "forks_spawned": "FORKS ERZEUGT",
        "companions": "GEFÄHRTEN", "years_adventuring": "JAHRE AUF REISEN",
        "inventory": "INVENTAR · SCHÄTZE", "inventory_empty": "Das Inventar ist leer",
        "inventory_hint": "Schmiede ein öffentliches Repository und es erscheint hier als dein erster legendärer Schatz",
        "empty_slot": "— leerer Platz —",
        "quest_log": "QUESTBUCH", "no_quests": "Noch keine Quests verzeichnet",
        "days_on_quest": "TAGE AUF QUEST", "best_day": "BESTER TAG", "n_deeds": "{n} Taten",
        "favored_days": "LIEBLINGSTAGE", "no_tales": "Der Kalender kennt noch keine Geschichten",
        "footer": "Seit {years} Jahren auf Abenteuer · {repos} Quests · {followers} Gefährten",
        "footer_curses": " · {issues} Flüche gebrochen",
        "title": "GitHub-Statistiken von @{user}",
        "desc": "{commits} Commits, {stars} Sterne",
        "desc_full": "Top {n} Repositories, {commits} Commits, {stars} Sterne",
        "oracle": "Das Orakel spricht: {detail}",
        "visitor": "Ein Reisender kommt aus {place}",
        "hp": "HP", "mp": "MP",
        "hp_title": "HP: {n} Beiträge im letzten Jahr", "mp_title": "MP: {cur} Tage Serie, Rekord {best}",
    },
}

# --------------------------------------------------------------------------- look
# Classic menu-window look: deep blue vertical gradient, silver double border, gold filigree corners,
# serif text in white/cream with gold headings. Everything is drawn here (no fonts or images besides
# the avatar data URI).

WHITE = "#FFFFFF"
CREAM = "#F4ECD2"
SILVER = "#C9D3EE"
NAVY = "#0B1440"  # inner panels
TRACK = "#0A1230"  # empty part of bars
SOFT = "#B8C4EA"  # secondary text on blue
HEAD_GOLD = "#EAC45C"
GREEN = "#34C46B"

STYLE = (
    f".s{{font-family:{SANS}}}.r{{font-family:{SERIF}}}"
    f".ink{{fill:{WHITE}}}.cream{{fill:{CREAM}}}.dim{{fill:{SOFT}}}.gold{{fill:{HEAD_GOLD}}}"
    ".fill{transform-box:fill-box;transform-origin:left;animation:fill 1.2s ease-out both}"
    "@keyframes fill{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
    ".glint{animation:glint 2.6s ease-in-out infinite both}@keyframes glint{0%,100%{opacity:1}50%{opacity:.2}}"
    ".rise{transform-box:fill-box;transform-origin:bottom;animation:rise 1s ease-out both}"
    "@keyframes rise{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
    ".appear{animation:appear .5s ease-out both}@keyframes appear{from{opacity:0}to{opacity:1}}"
    ".glove{animation:bob .9s ease-in-out infinite both}"
    "@keyframes bob{0%,100%{transform:translateX(0)}50%{transform:translateX(-5px)}}"
    ".px{image-rendering:optimizeSpeed;image-rendering:crisp-edges;image-rendering:pixelated}"
)

PANEL = NAVY
HEAT = ("#1A2658", "#5C4A1E", "#8F7226", "#C29B33", "#F2CC55")  # gold heatmap on navy
NUMERALS = ("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X")
# (min stars, rarity index in TEXT["rarities"], color): item rarity of a repository by stars: legendary, epic or rare.
RARITIES = ((100, 0, "#F5A524"), (25, 1, "#C77DFF"), (0, 2, "#5AA9FF"))
NO_SPACING = ("hi", "zh", "ja")  # letter-spacing breaks Devanagari conjuncts and looks wrong in CJK


def spacing(lang: str, value: float) -> str:
    return "" if lang in NO_SPACING else f' letter-spacing="{value:g}"'


def text_px(text: str, size: float) -> float:
    """Approximate rendered width of `text` (bold serif/sans): CJK about one em, combining marks zero."""
    total = 0.0
    for c in text:
        if unicodedata.category(c) in ("Mn", "Me"):
            continue
        total += size * (1.0 if is_wide(c) else 0.95 if c in "WMmw@%" else 0.72 if c.isupper() or c.isdigit()
                         else 0.32 if c in "il.,:;|!'" else 0.58)
    return total


def fit(text: str, max_px: float, size: float) -> str:
    """Truncate `text` so its approximate rendered width stays under `max_px`."""
    text = " ".join((text or "").split())
    if text_px(text, size) <= max_px:
        return text
    while text and text_px(text + "…", size) > max_px:
        text = text[:-1]
    return text.rstrip() + "…"


def rarity(stars: int, tx: dict) -> tuple[str, str]:
    return next((tx["rarities"][index], color) for floor, index, color in RARITIES if stars >= floor)


# Gold filigree corner, drawn once for the top-left corner and mirrored with <use> for the others.
CORNER = (
    '<g id="rc">'
    '<path d="M-3,-3 H50 L43,7 H15 Q7,7 7,15 V43 L-3,50 Z" fill="url(#rgold)" stroke="#4A3208" stroke-width="1.1"/>'
    '<path d="M2,2 H40 M2,2 V40" stroke="#FFF6CF" stroke-opacity=".7" stroke-width="1.2"/>'
    '<path d="M16,7 C19,19 33,22 41,13 C45,9 40,4 36,8 M7,16 C19,19 22,33 13,41 C9,45 4,40 8,36" fill="none" '
    'stroke="#4A3208" stroke-width="4.6" stroke-linecap="round"/>'
    '<path d="M16,7 C19,19 33,22 41,13 C45,9 40,4 36,8 M7,16 C19,19 22,33 13,41 C9,45 4,40 8,36" fill="none" '
    'stroke="url(#rgold)" stroke-width="2.8" stroke-linecap="round"/>'
    '<path d="M12,12 C24,14 29,20 31,31 C20,29 14,24 12,12 Z" fill="url(#rgold)" stroke="#4A3208" stroke-width=".9"/>'
    '<path d="M15,15 L27,27" stroke="#4A3208" stroke-width=".7" stroke-opacity=".6"/>'
    '<circle cx="31" cy="31" r="2.6" fill="url(#rgold)" stroke="#4A3208" stroke-width=".8"/>'
    '<circle cx="12" cy="12" r="6" fill="url(#rgold)" stroke="#4A3208" stroke-width="1.1"/>'
    '<circle cx="12" cy="12" r="3.2" fill="#C0392B" stroke="#5A0F0F" stroke-width=".6"/>'
    '<circle cx="11" cy="11" r="1" fill="#FFFFFF" fill-opacity=".8"/>'
    "</g>"
)

DEFS = (
    "<defs>"
    '<linearGradient id="rwin" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2D4DA6"/>'
    '<stop offset=".55" stop-color="#1B3283"/><stop offset="1" stop-color="#0E1B55"/></linearGradient>'
    '<linearGradient id="rgold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF0A8"/>'
    '<stop offset=".45" stop-color="#E2B544"/><stop offset="1" stop-color="#8E6216"/></linearGradient>'
    '<linearGradient id="rhp" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#FF8A80"/>'
    '<stop offset=".5" stop-color="#E5484D"/><stop offset="1" stop-color="#A3202A"/></linearGradient>'
    '<linearGradient id="rmp" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#9CC3FF"/>'
    '<stop offset=".5" stop-color="#4C8DF6"/><stop offset="1" stop-color="#2050B8"/></linearGradient>'
    f"{CORNER}</defs>"
)


def level_info(stats: UserStats) -> tuple[int, int, int, int]:
    """(level, xp, xp at current level, xp needed for next level)."""
    xp = stats.total_commits + stats.total_prs * 3 + stats.total_issues * 2 + stats.total_stars * 5
    level = min(99, int(math.sqrt(xp / 5)) + 1)
    return level, xp, 5 * (level - 1) ** 2, 5 * level ** 2


def nice_max(value: int) -> int:
    """A round maximum just above `value` (1,342 -> 1,500), so a bar is never quite full."""
    if value <= 0:
        return 10
    magnitude = 10 ** max(0, len(str(value)) - 2)
    return (value // magnitude + 2) * magnitude if value >= 10 else 10


def _window(width: float, height: float, x: float = 0, y: float = 0, corners: bool = True, scale: float = 1) -> str:
    """Blue gradient window with a silver double border and (optionally) gold corners."""
    out = [
        f'<rect x="{x + 1}" y="{y + 1}" width="{width - 2}" height="{height - 2}" rx="9" fill="#070B22"/>',
        f'<rect x="{x + 4}" y="{y + 4}" width="{width - 8}" height="{height - 8}" rx="7" fill="url(#rwin)" '
        f'stroke="#F4F7FF" stroke-width="2.5"/>',
        f'<rect x="{x + 8.5}" y="{y + 8.5}" width="{width - 17}" height="{height - 17}" rx="4" fill="none" '
        f'stroke="{SILVER}" stroke-opacity=".75"/>',
    ]
    if corners:
        r, b = x + width, y + height
        out.append(
            f'<use href="#rc" transform="translate({x + 4},{y + 4}) scale({scale:g})"/>'
            f'<use href="#rc" transform="translate({r - 4},{y + 4}) scale({-scale:g},{scale:g})"/>'
            f'<use href="#rc" transform="translate({x + 4},{b - 4}) scale({scale:g},{-scale:g})"/>'
            f'<use href="#rc" transform="translate({r - 4},{b - 4}) scale({-scale:g})"/>'
        )
    return "".join(out)


def _glove(x: float, y: float, delay: float = 0) -> str:
    """White pointing glove (fingertip at x+30, y+5), bobbing left and right."""
    stroke = 'stroke="#141B3C" stroke-width="1.3" stroke-linejoin="round"'
    return (
        f'<g transform="translate({x:g},{y:g}) scale(1.15)"><g class="glove" style="animation-delay:{delay:g}s">'
        f'<path d="M0,2 H6 V17 H0 Z" fill="#E4E8F4" {stroke}/>'
        f'<path d="M6,3 Q8,1 12,1 H28 Q31,1 31,4.5 Q31,8 28,8 H17 V16 Q17,19 14,19 H9 Q6,19 6,16 Z" fill="#FFFFFF" {stroke}/>'
        f'<path d="M15,8 H20 Q22,8 22,10 Q22,12 20,12 H16 M16,12 H19.5 Q21.5,12 21.5,14 Q21.5,16 19.5,16 H16" '
        f'fill="#FFFFFF" {stroke}/>'
        '<path d="M9,5 H13 M8,10 V15" stroke="#B9C1D9" stroke-width="1.2" stroke-linecap="round"/>'
        "</g></g>"
    )


def _gem(x: float, y: float, r: float, color: str, rim: str = "#FFF3C4", delay: float = 0) -> str:
    """Faceted gem centred on (x, y) with a glinting highlight."""
    return (
        f'<polygon points="{x:g},{y - r:g} {x + r * .8:g},{y - r * .25:g} {x + r * .55:g},{y + r:g} '
        f'{x - r * .55:g},{y + r:g} {x - r * .8:g},{y - r * .25:g}" fill="{esc(color)}" stroke="{rim}" stroke-width=".9"/>'
        f'<polygon points="{x:g},{y - r:g} {x + r * .8:g},{y - r * .25:g} {x:g},{y + r * .1:g} {x - r * .8:g},{y - r * .25:g}" '
        'fill="#FFFFFF" fill-opacity=".35"/>'
        f'<circle class="glint" style="animation-delay:{delay:.2f}s" cx="{x - r * .3:g}" cy="{y - r * .45:g}" '
        f'r="{max(1, r * .22):.1f}" fill="#FFFFFF"/>'
    )


def _hex(cx: float, cy: float, r: float, color: str, fill: str = NAVY) -> str:
    """Flat-top hexagon badge with a double outline."""
    def pts(rad: float) -> str:
        h = rad * 0.866
        return (f"{cx - rad:g},{cy:g} {cx - rad / 2:g},{cy - h:.1f} {cx + rad / 2:g},{cy - h:.1f} "
                f"{cx + rad:g},{cy:g} {cx + rad / 2:g},{cy + h:.1f} {cx - rad / 2:g},{cy + h:.1f}")
    return (f'<polygon points="{pts(r)}" fill="{fill}" stroke="{color}" stroke-width="2.4"/>'
            f'<polygon points="{pts(r - 4)}" fill="none" stroke="{color}" stroke-opacity=".45"/>')


def _bar(x: float, y: float, w: float, h: float, ratio: float, fill: str, delay: float = 0) -> str:
    """Bar with a silver-rimmed track, filled part and a glossy top highlight."""
    filled = max(h, w * max(0.0, min(1.0, ratio)))
    return (
        f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{h / 2:g}" fill="{TRACK}" stroke="#6F80B8" '
        'stroke-opacity=".7"/>'
        f'<g class="fill" style="animation-delay:{delay:.2f}s">'
        f'<rect x="{x:g}" y="{y:g}" width="{filled:.1f}" height="{h:g}" rx="{h / 2:g}" fill="{fill}"/>'
        f'<rect x="{x + 2:g}" y="{y + 1:g}" width="{max(0, filled - 4):.1f}" height="{h * .35:.1f}" rx="{h * .17:.1f}" '
        'fill="#FFFFFF" fill-opacity=".3"/></g>'
    )


def _shadow_text(x: float, y: float, text: str, attrs: str, fill: str = WHITE) -> str:
    """Text with a hard dark drop shadow (the classic menu look)."""
    return (f'<text x="{x + 1.5:g}" y="{y + 1.5:g}" {attrs} fill="#060A24" fill-opacity=".75">{esc(text)}</text>'
            f'<text x="{x:g}" y="{y:g}" {attrs} fill="{fill}">{esc(text)}</text>')


def _heading(x: float, y: float, text: str, width: float, lang: str = "en") -> str:
    """Gold section heading over a gold rule that ends in a diamond."""
    return (
        _shadow_text(x, y, text, f'class="r" font-size="14" font-weight="700"{spacing(lang, 2.5)}', HEAD_GOLD)
        + f'<line x1="{x}" y1="{y + 8}" x2="{x + width - 6}" y2="{y + 8}" stroke="{HEAD_GOLD}" stroke-opacity=".75"/>'
        f'<polygon points="{x + width - 5},{y + 8} {x + width},{y + 4} {x + width + 5},{y + 8} {x + width},{y + 12}" '
        f'fill="{HEAD_GOLD}" stroke="#4A3208" stroke-width=".6"/>'
    )


def _italic(x: float, y: float, text: str) -> str:
    return f'<text x="{x}" y="{y}" class="r dim" font-size="12.5" font-style="italic">{esc(text)}</text>'


# Generic pixel hero (hooded adventurer), shown when the profile has no avatar. 16x16, one char per pixel.
HERO = (
    ".....HHHHHH.....",
    "....HHHHHHHH....",
    "...HHHHHHHHHH...",
    "...HHSSSSSSHH...",
    "...HSSESSESSH...",
    "...HSSSSSSSSH...",
    "....SSSMMSSS....",
    "..CCCTTTTTTCCC..",
    ".CCTTTTGGTTTTCC.",
    ".CSTTTTGGTTTTSC.",
    ".C.SBBBBBBBBS.C.",
    "...TTTTTTTTTT...",
    "....LLL..LLL....",
    "....LLL..LLL....",
    "...KKKK..KKKK...",
    "...KKKK..KKKK...",
)
HERO_COLORS = {"H": "#2E8B74", "S": "#F1C9A0", "E": "#141B3C", "M": "#C46A5A", "C": "#B23A48", "T": "#3E6FD8",
               "G": "#EAC45C", "B": "#5A3A22", "L": "#2A2F55", "K": "#4A2E1A"}


def _pixel_hero(x: float, y: float, size: float) -> str:
    px = size / 16
    out = []
    for row, line in enumerate(HERO):
        col = 0
        while col < 16:
            ch = line[col]
            run = 1
            while col + run < 16 and line[col + run] == ch:
                run += 1
            if ch != ".":
                out.append(f'<rect x="{x + col * px:g}" y="{y + row * px:g}" width="{run * px:g}" height="{px:g}" '
                           f'fill="{HERO_COLORS[ch]}"/>')
            col += run
    return "".join(out)


def _portrait(stats: UserStats, x: float, y: float, size: float) -> str:
    """The avatar as pixel art (the 32px version scaled up without smoothing) in a stepped gold frame;
    a generic pixel hero when there is no avatar."""
    pad = 5
    out = [
        f'<polygon points="{pixel_frame(x - pad, y - pad, size + 2 * pad, size + 2 * pad, 3)}" fill="#0A1030" '
        f'stroke="url(#rgold)" stroke-width="2.5"/>'
    ]
    src = stats.avatar_small_b64 or stats.avatar_b64
    if src:
        out.append(
            f'<clipPath id="rav"><rect x="{x}" y="{y}" width="{size}" height="{size}"/></clipPath>'
            f'<image class="px" href="{esc(src)}" x="{x}" y="{y}" width="{size}" height="{size}" '
            f'clip-path="url(#rav)" preserveAspectRatio="xMidYMid slice" image-rendering="optimizeSpeed"/>'
        )
    else:
        out.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" fill="#16245E"/>'
                   + _pixel_hero(x + size * .06, y + size * .06, size * .88))
    return "".join(out)


class RpgTheme(Theme):
    id = "rpg"
    name = "Fantasy RPG"
    # light mode: the blue window becomes a pale periwinkle sheet (the automatic flip would keep it mid-blue)
    light_overrides = {"#2D4DA6": "#F1F4FF", "#1B3283": "#E3E9FF", "#0E1B55": "#CBD5FB"}
    group = "games"
    description = ("Ficha de personagem em janela de menu de RPG clássico: classe pela linguagem dominante, nível, "
                   "HP/MP, atributos, grimório e itens lendários. layout=full mostra o inventário com o top 10, "
                   "crônica e diário de missões.")
    layouts = ("compact", "full")

    width = 800
    height = 490
    full_height = 880
    inventory_height = 210  # vertical space the inventory takes in the full layout
    quest_height = 172  # ... and the quest log / favored days row
    left, right, col_w = 46, 420, 334

    def _attributes(self, stats: UserStats, opts: RenderOptions, tx: dict, x: float, y: float) -> str:
        langs = len(stats.languages)
        rows = [
            ("commits", tx["str"], log_score(stats.total_commits, 5000),
             tx["str_detail"].format(n=fmt_int(stats.total_commits)), "#E5484D"),
            ("languages", tx["int"], min(1, langs / 5) * 0.7 + log_score(stats.total_code_bytes, 5_000_000) * 0.3,
             tx["int_detail"].format(n=langs), "#4C8DF6"),
            ("stars", tx["cha"], log_score(stats.total_stars + stats.followers, 2000),
             tx["cha_detail"].format(stars=fmt_compact(stats.total_stars), followers=fmt_compact(stats.followers)),
             HEAD_GOLD),
            ("prs", tx["dex"], log_score(stats.total_prs + stats.streak_days * 5, 1000),
             tx["dex_detail"].format(prs=fmt_int(stats.total_prs), streak=stats.streak_days), GREEN),
        ]
        rows = [r for r in rows if opts.show(r[0])]
        w = self.col_w
        out = [_heading(x, y, tx["attributes"], w, opts.lang)]
        if not rows:
            out.append(_italic(x, y + 36, tx["attributes_hidden"]))
            return "".join(out)
        out.append(_glove(x - 40, y + 39))
        for i, (_, (abbr, label), norm, detail, color) in enumerate(rows):
            ry = y + 22 + i * 58
            score = max(1, round(3 + 17 * norm))
            abbr_size = 13 if text_px(abbr, 13) <= 32 else 10.5
            out.append(
                _hex(x + 24, ry + 24, 23, color)
                + f'<text x="{x + 24}" y="{ry + 24 + abbr_size * .36:.1f}" text-anchor="middle" class="r ink" '
                f'font-size="{abbr_size}" font-weight="700">{esc(fit(abbr, 34, abbr_size))}</text>'
                + _shadow_text(x + 62, ry + 16, fit(label, w - 110, 17), 'class="r" font-size="17" font-weight="700"')
                + f'<text x="{x + w - 4}" y="{ry + 17}" text-anchor="end" class="r" font-size="19" font-weight="700" '
                f'fill="{color}">{score}</text>'
                + _bar(x + 62, ry + 24, w - 90, 8, score / 20, color, i * 0.15)
                + f'<text x="{x + 62}" y="{ry + 47}" class="r cream" font-size="12" fill-opacity=".9">'
                f'{esc(fit(detail, w - 66, 12))}</text>'
            )
        return "".join(out)

    def _spellbook(self, stats: UserStats, tx: dict, lang: str, x: float, y: float) -> str:
        w = self.col_w
        out = [_heading(x, y, tx["spellbook"], w, lang)]
        if not stats.languages:
            out.append(_italic(x, y + 36, tx["no_spells"]))
        for i, item in enumerate(stats.languages[:5]):
            ry = y + 33 + i * 25
            out.append(
                _gem(x + 8, ry - 5, 7, item.color, delay=i * 0.4)
                + _shadow_text(x + 24, ry, fit(item.name, 130, 15), 'class="r" font-size="15" font-weight="700"')
                + _bar(x + 168, ry - 9, w - 230, 6, item.percentage / 100, "url(#rgold)", 0.3 + i * 0.1)
                + f'<text x="{x + w}" y="{ry}" text-anchor="end" class="s cream" font-size="11.5">{item.percentage:.1f}%</text>'
            )
        return "".join(out)

    def _items(self, stats: UserStats, tx: dict, lang: str, x: float, y: float) -> str:
        """Compact layout: the top 3 repositories as small inventory rows."""
        w = self.col_w
        out = [_heading(x, y, tx["items"], w, lang)]
        if not stats.top_repos:
            out.append(_italic(x, y + 36, tx["items_empty"]))
        for i, repo in enumerate(stats.top_repos[:3]):
            ry = y + 20 + i * 29
            out.append(self._item_row(repo, tx, i, x, ry, w, 25))
        return "".join(out)

    def _item_row(self, repo, tx: dict, i: int, x: float, ry: float, w: float, h: float) -> str:
        name, color = rarity(repo.stars, tx)
        mid = ry + h / 2
        stars, forks = f"★ {fmt_compact(repo.stars)}", f"⑂ {fmt_compact(repo.forks)}"
        right_w = text_px(stars, 11.5) + text_px(forks, 11.5) + 22
        return (
            f'<g class="appear" style="animation-delay:{0.2 + i * 0.07:.2f}s">'
            f'<rect x="{x}" y="{ry}" width="{w}" height="{h}" rx="3" fill="{PANEL}" fill-opacity=".8" stroke="#8C9BC8" '
            'stroke-opacity=".55"/>'
            f'<rect x="{x}" y="{ry}" width="4" height="{h}" rx="1.5" fill="{color}"/>'
            f'<text x="{x + 22}" y="{mid + 4.5:.1f}" text-anchor="middle" class="r gold" font-size="12" font-weight="700">'
            f'{NUMERALS[i]}</text>'
            + _gem(x + 50, mid, 6.5, repo.language_color, rim=color, delay=i * 0.3)
            + f'<text x="{x + 64}" y="{mid + 5:.1f}" class="r" font-size="14" font-weight="700" fill="{color}">'
            f'{esc(fit(repo.name, w - 74 - right_w, 14))}</text>'
            f'<text x="{x + w - 12 - text_px(forks, 11.5) - 10:.1f}" y="{mid + 4:.1f}" text-anchor="end" class="s gold" '
            f'font-size="11.5" font-weight="700">{esc(stars)}</text>'
            f'<text x="{x + w - 10}" y="{mid + 4:.1f}" text-anchor="end" class="s cream" font-size="11.5">{esc(forks)}</text>'
            f'<title>{esc(name)} · {esc(truncate(repo.name, 60))}</title></g>'
        )

    def _header(self, stats: UserStats, opts: RenderOptions, tx: dict, level: int, xp: int, high: int,
                role: str) -> list[str]:
        w = self.width
        parts = []
        name_x = self.left
        if opts.show("avatar"):
            parts.append(_portrait(stats, 50, 36, 80))
            name_x = 152
        # level crest and XP at the top right
        cx = w - 82
        parts.append(
            f'<g class="glint" style="animation-duration:4s">{_hex(cx, 56, 25, HEAD_GOLD, "#101A4C")}</g>'
            + _shadow_text(cx, 63, str(level), 'text-anchor="middle" class="r" font-size="20" font-weight="700"', HEAD_GOLD)
        )
        xp_text = f'{tx["xp"]} {fmt_int(xp)} / {fmt_int(high)}'
        parts.append(f'<text x="{w - 46}" y="{100}" text-anchor="end" class="r cream" font-size="12">{esc(xp_text)}</text>')
        top_room = cx - 34 - name_x
        epithet = opts.custom_title or (tx["epithet"].format(place=stats.location) if stats.location else "")
        level_line = fit(tx["level_line"].format(level=level, role=role), w - 70 - name_x - text_px(xp_text, 12), 16)
        room = w - 70 - name_x - text_px(xp_text, 12) - text_px(level_line + " • ", 16)
        tail = f" • {fit(epithet, room, 16)}" if epithet and room > 60 else ""
        parts.append(
            _shadow_text(name_x, 70, name_of(stats), 'class="r"' + fit_name(name_of(stats), top_room, 30, bold=True) + ' font-weight="700"')
            + _shadow_text(name_x, 96, level_line + tail, 'class="r" font-size="16"', HEAD_GOLD)
        )
        # HP (contributions in the last year) and MP (current streak against the record)
        row_w = w - 46 - name_x
        hp_n, hp_max = stats.contributions_last_year, nice_max(stats.contributions_last_year)
        mp_n, mp_max = stats.streak_days, max(stats.longest_streak_days, stats.streak_days, 1)
        hp_val, mp_val = f"{fmt_int(hp_n)} / {fmt_int(hp_max)}", f"{mp_n} / {mp_max}"
        hp_w = row_w * 0.55
        y = 112
        for label, title, value, ratio, grad, bx, bw, color in (
            (tx["hp"], tx["hp_title"].format(n=fmt_int(hp_n)), hp_val, hp_n / hp_max, "url(#rhp)", name_x, hp_w - 22,
             "#FF6B6B"),
            (tx["mp"], tx["mp_title"].format(cur=mp_n, best=mp_max), mp_val, mp_n / mp_max, "url(#rmp)",
             name_x + hp_w, row_w - hp_w, "#7FB2FF"),
        ):
            label_w = text_px(label, 15) + 8
            value_w = text_px(value, 13) * 0.8 + 10
            parts.append(
                f"<g><title>{esc(title)}</title>"
                + _shadow_text(bx, y + 12, label, 'class="r" font-size="15" font-weight="700"', color)
                + _bar(bx + label_w, y + 2, bw - label_w - value_w, 10, ratio, grad, 0.2)
                + _shadow_text(bx + bw, y + 12, value, 'text-anchor="end" class="r" font-size="13" font-weight="700"')
                + "</g>"
            )
        return parts

    def _footer(self, w: int, h: int, text: str) -> str:
        return _shadow_text(w / 2, h - 28, fit(text, w - 120, 12),
                            'text-anchor="middle" class="r" font-size="12" font-style="italic"', CREAM)

    def _render_compact(self, stats: UserStats, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = self.width, self.height
        level, xp, _, high = level_info(stats)
        role = tx["classes"][archetype(stats)]
        parts = [DEFS, _window(w, h)]
        parts += self._header(stats, opts, tx, level, xp, high, role)

        top = 158
        parts.append(self._attributes(stats, opts, tx, self.left, top))
        right_y = top
        if opts.show("languages"):
            parts.append(self._spellbook(stats, tx, opts.lang, self.right, right_y))
            right_y += 33 + min(5, max(1, len(stats.languages))) * 25 + 14
        if opts.show("top_repos"):
            parts.append(self._items(stats, tx, opts.lang, self.right, right_y))
        quest = tx["footer"].format(years=stats.account_age_years, repos=fmt_int(stats.public_repos),
                                    followers=fmt_compact(stats.followers))
        parts.append(self._footer(w, h, quest))
        level_line = tx["level_line"].format(level=level, role=role)
        return svg_document(w, h, "".join(parts), style=STYLE, title=tx["title"].format(user=stats.username),
                            desc=f'{level_line}: {tx["desc"].format(commits=stats.total_commits, stars=stats.total_stars)}')

    # ------------------------------------------------------------------ full

    def _chronicle(self, stats: UserStats, opts: RenderOptions, tx: dict, x: float, y: float) -> str:
        w = self.col_w
        out = [_heading(x, y, tx["chronicle"], w, opts.lang)]
        totals = stats.weekday_totals
        peak = tx["days"][max(range(7), key=lambda d: totals[d])] if any(totals) else tx["none_yet"]
        cells = [
            ("streak", tx["longest_streak"], tx["n_days"].format(n=stats.longest_streak_days)),
            ("activity", tx["deeds_year"], fmt_int(stats.contributions_last_year)),
            ("activity", tx["favored_day"], peak),
            ("forks", tx["forks_spawned"], fmt_compact(stats.total_forks)),
            ("followers", tx["companions"], fmt_compact(stats.followers)),
            ("age", tx["years_adventuring"], str(stats.account_age_years)),
        ]
        cells = [c for c in cells if opts.show(c[0])]
        if not cells:
            out.append(_italic(x, y + 36, tx["chronicle_sealed"]))
        gap = 9
        bw, bh = (w - 2 * gap) / 3, 46
        label_size = 8.5
        for i, (_, label, value) in enumerate(cells):
            bx, by = x + (i % 3) * (bw + gap), y + 20 + (i // 3) * (bh + 8)
            out.append(
                f'<g class="appear" style="animation-delay:{0.4 + i * 0.08:.2f}s">'
                f'<rect x="{bx:.1f}" y="{by}" width="{bw:.1f}" height="{bh}" rx="3" fill="{PANEL}" fill-opacity=".85" '
                f'stroke="{SILVER}" stroke-width="1.2" stroke-opacity=".8"/>'
                f'<rect x="{bx + 2.5:.1f}" y="{by + 2.5}" width="{bw - 5:.1f}" height="{bh - 5}" rx="2" fill="none" '
                f'stroke="{HEAD_GOLD}" stroke-opacity=".3"/>'
                + _shadow_text(bx + bw / 2, by + 22, fit(value, bw - 10, 17),
                               'text-anchor="middle" class="r" font-size="17" font-weight="700"', HEAD_GOLD)
                + f'<text x="{bx + bw / 2:.1f}" y="{by + 37}" text-anchor="middle" class="s cream" '
                f'font-size="{label_size}"{spacing(opts.lang, .5)}>{esc(fit(label, bw - 8, label_size * 0.88))}</text></g>'
            )
        return "".join(out)

    def _inventory(self, stats: UserStats, tx: dict, lang: str, x: float, y: float) -> str:
        width = self.width - 2 * x
        repos = stats.top_repos[:10]
        legend_parts, legend_w = [], 0.0
        for _, index, color in reversed(RARITIES):
            label = f"◆ {tx['rarities'][index]}"
            legend_parts.append((label, color))
            legend_w += text_px(label, 9.5) * 0.9 + 9
        heading_w = text_px(tx["inventory"], 14) + (0 if lang in NO_SPACING else 2.5 * len(tx["inventory"]))
        out = [_heading(x, y, tx["inventory"], width, lang)]
        if heading_w + legend_w + 20 < width:
            lx = x + width
            for label, color in legend_parts:
                out.append(f'<text x="{lx:.1f}" y="{y - 1}" text-anchor="end" class="s" font-size="9.5" '
                           f'font-weight="700" fill="{color}">{esc(label)}</text>')
                lx -= text_px(label, 9.5) * 0.9 + 9
        if not repos:
            out.append(
                f'<rect x="{x}" y="{y + 26}" width="{width}" height="150" rx="6" fill="{PANEL}" fill-opacity=".6" '
                f'stroke="{SILVER}" stroke-opacity=".5" stroke-dasharray="4 5"/>'
                f'<text x="{x + width / 2}" y="{y + 96}" text-anchor="middle" class="r ink" font-size="17" font-style="italic">'
                f'{esc(tx["inventory_empty"])}</text>'
                f'<text x="{x + width / 2}" y="{y + 120}" text-anchor="middle" class="r dim" font-size="12.5" font-style="italic">'
                f'{esc(fit(tx["inventory_hint"], width - 20, 11.5))}</text>'
            )
            return "".join(out)
        out.append(_glove(x - 40, y + 30, 0.45))
        col_w = (width - 22) / 2
        for i in range(10):
            cx = x + (i // 5) * (col_w + 22)
            ry = y + 22 + (i % 5) * 31
            if i >= len(repos):
                out.append(
                    f'<rect x="{cx}" y="{ry}" width="{col_w}" height="26" rx="3" fill="none" stroke="{SILVER}" '
                    f'stroke-opacity=".35" stroke-dasharray="3 4"/>'
                    f'<text x="{cx + 22}" y="{ry + 17.5}" text-anchor="middle" class="r gold" font-size="12" opacity=".5">'
                    f'{NUMERALS[i]}</text>'
                    f'<text x="{cx + col_w / 2}" y="{ry + 17.5}" text-anchor="middle" class="r dim" font-size="12" '
                    f'font-style="italic" opacity=".7">{esc(tx["empty_slot"])}</text>'
                )
                continue
            out.append(self._item_row(repos[i], tx, i, cx, ry, col_w, 26))
        return "".join(out)

    def _quest_log(self, stats: UserStats, tx: dict, lang: str, x: float, y: float) -> str:
        """12-week contribution grid (one column per week, Mon..Sun rows)."""
        activity = stats.recent_activity
        out = [_heading(x, y, tx["quest_log"], self.col_w, lang)]
        if not activity:
            out.append(_italic(x, y + 36, tx["no_quests"]))
            return "".join(out)
        try:
            end = date.fromisoformat(stats.recent_activity_end) if stats.recent_activity_end else date.today()
        except ValueError:
            end = date.today()
        start = end - timedelta(days=len(activity) - 1)
        first_monday = start - timedelta(days=start.weekday())
        peak = max(activity) or 1
        cell, gap = 12, 3
        gx, gy = x + 28, y + 24
        for row in (0, 2, 4, 6):
            out.append(f'<text x="{x}" y="{gy + row * (cell + gap) + 10}" class="r cream" font-size="10">'
                       f'{esc(weekday_name(row, lang))}</text>')
        columns = 0
        for i, count in enumerate(activity):
            day = start + timedelta(days=i)
            col = (day - first_monday).days // 7
            columns = max(columns, col + 1)
            level = 0 if count == 0 else min(4, 1 + int(3 * count / peak))
            out.append(
                f'<rect x="{gx + col * (cell + gap)}" y="{gy + day.weekday() * (cell + gap)}" width="{cell}" height="{cell}" '
                f'rx="1.5" fill="{HEAT[level]}"/>'
            )
        grid_w = columns * (cell + gap) - gap
        tx_x = gx + grid_w + 18
        room = x + self.col_w - tx_x
        active = sum(1 for d in activity if d > 0)
        out.append(
            f'<text x="{tx_x}" y="{gy + 10}" class="s cream" font-size="9"{spacing(lang, .6)}>'
            f'{esc(fit(tx["days_on_quest"], room, 9.5))}</text>'
            + f'<text x="{tx_x}" y="{gy + 34}" class="r gold" font-size="22" font-weight="700">{active}'
            f'<tspan class="cream" font-size="13"> / {len(activity)}</tspan></text>'
            f'<text x="{tx_x}" y="{gy + 58}" class="s cream" font-size="9"{spacing(lang, .6)}>'
            f'{esc(fit(tx["best_day"], room, 9.5))}</text>'
            + _shadow_text(tx_x, gy + 78, fit(tx["n_deeds"].format(n=max(activity)), room, 16),
                           'class="r" font-size="16" font-weight="700"')
            + "".join(f'<rect x="{tx_x + k * 13}" y="{gy + 90}" width="10" height="10" rx="1.5" fill="{HEAT[k]}"/>'
                      for k in range(5))
        )
        return "".join(out)

    def _favored_days(self, stats: UserStats, tx: dict, lang: str, x: float, y: float) -> str:
        totals = stats.weekday_totals
        w = self.col_w
        out = [_heading(x, y, tx["favored_days"], w, lang)]
        if not any(totals):
            out.append(_italic(x, y + 36, tx["no_tales"]))
            return "".join(out)
        top = max(totals)
        peak = totals.index(top)
        slot, bar_w, max_h, base = w / 7, 26, 74, y + 112
        for d, total in enumerate(totals):
            bx = x + d * slot + (slot - bar_w) / 2
            bh = max(2, max_h * total / top)
            fill = "url(#rgold)" if d == peak else "url(#rmp)"
            out.append(
                f'<rect x="{bx:.1f}" y="{base - max_h}" width="{bar_w}" height="{max_h}" rx="2" fill="{TRACK}" '
                'fill-opacity=".7" stroke="#6F80B8" stroke-opacity=".4"/>'
                f'<rect class="rise" style="animation-delay:{0.3 + d * 0.06:.2f}s" x="{bx:.1f}" y="{base - bh:.1f}" '
                f'width="{bar_w}" height="{bh:.1f}" rx="2" fill="{fill}"/>'
                f'<text x="{bx + bar_w / 2:.1f}" y="{base - max_h - 6}" text-anchor="middle" class="s {"gold" if d == peak else "cream"}" '
                f'font-size="10" font-weight="700">{esc(fmt_compact(total))}</text>'
                f'<text x="{bx + bar_w / 2:.1f}" y="{base + 16}" text-anchor="middle" class="r {"gold" if d == peak else "ink"}" '
                f'font-size="12" font-weight="700">{esc(fit(weekday_name(d, lang), slot - 2, 12))}</text>'
            )
        return "".join(out)

    def _render_full(self, stats: UserStats, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        lang = opts.lang
        w = self.width
        show_inventory = opts.show("top_repos")
        h = (self.full_height - (0 if show_inventory else self.inventory_height)
             - (0 if opts.show("activity") else self.quest_height))
        level, xp, _, high = level_info(stats)
        role = tx["classes"][archetype(stats)]
        parts = [DEFS, _window(w, h)]
        parts += self._header(stats, opts, tx, level, xp, high, role)

        top = 158
        parts.append(self._attributes(stats, opts, tx, self.left, top))
        if opts.show("languages"):
            parts.append(self._spellbook(stats, tx, lang, self.right, top))
            parts.append(self._chronicle(stats, opts, tx, self.right, top + 170 if stats.languages else top + 70))
        else:
            parts.append(self._chronicle(stats, opts, tx, self.right, top))

        y = 466
        if show_inventory:
            parts.append(self._inventory(stats, tx, lang, self.left, y))
            y += self.inventory_height
        if opts.show("activity"):
            parts.append(self._quest_log(stats, tx, lang, self.left, y))
            parts.append(self._favored_days(stats, tx, lang, self.right, y))

        quest = (tx["footer"].format(years=stats.account_age_years, repos=fmt_int(stats.public_repos),
                                     followers=fmt_compact(stats.followers))
                 + tx["footer_curses"].format(issues=fmt_int(stats.total_issues)))
        parts.append(self._footer(w, h, quest))
        level_line = tx["level_line"].format(level=level, role=role)
        desc = tx["desc_full"].format(n=len(stats.top_repos[:10]), commits=stats.total_commits, stars=stats.total_stars)
        return svg_document(w, h, "".join(parts), style=STYLE, title=tx["title"].format(user=stats.username),
                            desc=f"{level_line}: {desc}")

    # ------------------------------------------------------------------ API

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        if opts.layout == "full":
            return self._render_full(stats, opts)
        return self._render_compact(stats, opts)

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = self.width, 200
        oracle = fit(tx["oracle"].format(detail=detail), w - 200, 14)
        body = (
            DEFS + _window(w, h, scale=0.85)
            + _shadow_text(w / 2, 90, fit(title, w - 120, 30),
                           'text-anchor="middle" class="r" font-size="30" font-weight="700"', "#FF6B6B")
            + f'<line x1="{w / 2 - 160}" y1="108" x2="{w / 2 + 160}" y2="108" stroke="{HEAD_GOLD}" stroke-opacity=".6"/>'
            + _glove(max(24, w / 2 - text_px(oracle, 15) * 0.4 - 46), 120)
            + _shadow_text(w / 2, 134, oracle, 'text-anchor="middle" class="r" font-size="15" font-style="italic"', CREAM)
        )
        return svg_document(w, h, body, style=STYLE, title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = 540, 64
        text = fit(tx["visitor"].format(place=fit_units(label, 32)), w - 90, 14)
        body = (
            DEFS + _window(w, h, corners=False)
            + f'<use href="#rc" transform="translate(2,2) scale(.7)"/>'
            + f'<use href="#rc" transform="translate({w - 2},{h - 2}) scale(-.7,-.7)"/>'
            + _glove(20, 23)
            + _shadow_text(64, 38, text, 'class="r" font-size="15" font-style="italic"', CREAM)
        )
        return svg_document(w, h, body, style=STYLE, title=text)
