import math
import unicodedata
from datetime import date, timedelta

from ..i18n import fit as fit_units
from ..i18n import is_wide, pick, weekday_name
from ..models import UserStats
from .base import (
    SANS, RenderOptions, Theme, archetype, esc, fmt_compact, fmt_int, log_score, svg_document, truncate,
)

BG = "#16131E"
GOLD = "#D4AF37"
ARCANE = "#3B82F6"
RUBY = "#EF4444"
INK = "#E8DCC0"
DIM = "#A89F8A"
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
    },
}

STYLE = (
    f".s{{font-family:{SANS}}}.r{{font-family:{SERIF}}}"
    f".ink{{fill:{INK}}}.dim{{fill:{DIM}}}.gold{{fill:{GOLD}}}"
    ".fill{transform-box:fill-box;transform-origin:left;animation:fill 1.2s ease-out both}"
    "@keyframes fill{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
    ".glint{animation:glint 3s ease-in-out infinite}@keyframes glint{0%,100%{opacity:.35}50%{opacity:1}}"
    ".rise{transform-box:fill-box;transform-origin:bottom;animation:rise 1s ease-out both}"
    "@keyframes rise{from{transform:scaleY(0)}to{transform:scaleY(1)}}"
    ".appear{animation:appear .5s ease-out both}@keyframes appear{from{opacity:0}to{opacity:1}}"
)

TRACK = "#2A2336"
PANEL = "#0F0C16"
HEAT = (TRACK, "#4A3B1C", "#7A6024", "#B08A2C", GOLD)
NUMERALS = ("I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X")
# (min stars, rarity index in TEXT["rarities"], color): item rarity of a repository, by stars.
RARITIES = ((500, 0, "#F59E0B"), (100, 1, "#C084FC"), (25, 2, "#60A5FA"), (5, 3, "#4ADE80"), (0, 4, INK))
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

DEFS = (
    "<defs>"
    '<linearGradient id="xp" x1="0" x2="1"><stop offset="0" stop-color="#1D4ED8"/>'
    f'<stop offset="1" stop-color="{ARCANE}"/></linearGradient>'
    '<radialGradient id="vig" cx=".5" cy=".4" r=".8"><stop offset="0" stop-color="#231D30"/>'
    f'<stop offset="1" stop-color="{BG}"/></radialGradient>'
    "</defs>"
)


def level_info(stats: UserStats) -> tuple[int, int, int, int]:
    """(level, xp, xp at current level, xp needed for next level)."""
    xp = stats.total_commits + stats.total_prs * 3 + stats.total_issues * 2 + stats.total_stars * 5
    level = min(99, int(math.sqrt(xp / 5)) + 1)
    return level, xp, 5 * (level - 1) ** 2, 5 * level ** 2


def _frame(width: int, height: int) -> str:
    out = [
        f'<rect width="{width}" height="{height}" rx="10" fill="url(#vig)"/>',
        f'<rect x="8" y="8" width="{width - 16}" height="{height - 16}" rx="6" fill="none" stroke="{GOLD}" stroke-width="2"/>',
        f'<rect x="15" y="15" width="{width - 30}" height="{height - 30}" rx="4" fill="none" stroke="{GOLD}" stroke-opacity=".35"/>',
    ]
    for cx, cy in ((15, 15), (width - 15, 15), (15, height - 15), (width - 15, height - 15)):
        out.append(
            f'<polygon points="{cx},{cy - 9} {cx + 9},{cy} {cx},{cy + 9} {cx - 9},{cy}" fill="{BG}" stroke="{GOLD}" stroke-width="1.5"/>'
            f'<circle cx="{cx}" cy="{cy}" r="2.5" fill="{GOLD}"/>'
        )
    return "".join(out)


def _heading(x: float, y: float, text: str, width: float, lang: str = "en") -> str:
    return (
        f'<text x="{x}" y="{y}" class="r gold" font-size="13" font-weight="700"{spacing(lang, 3)}>{esc(text)}</text>'
        f'<line x1="{x}" y1="{y + 8}" x2="{x + width}" y2="{y + 8}" stroke="{GOLD}" stroke-opacity=".4"/>'
        f'<polygon points="{x + width},{y + 4} {x + width + 4},{y + 8} {x + width},{y + 12} {x + width - 4},{y + 8}" fill="{GOLD}"/>'
    )


def _italic(x: float, y: float, text: str) -> str:
    return f'<text x="{x}" y="{y}" class="r dim" font-size="12" font-style="italic">{esc(text)}</text>'


class RpgTheme(Theme):
    id = "rpg"
    name = "Fantasy RPG Sheet"
    group = "games"
    description = ("Ficha de personagem: classe pela linguagem dominante, nível, XP, atributos, grimório e itens lendários. "
                   "layout=full mostra o inventário com o top 10, crônica e diário de missões.")
    layouts = ("compact", "full")

    width = 800
    height = 440
    full_height = 840
    inventory_height = 206  # vertical space the inventory takes in the full layout
    quest_height = 170  # ... and the quest log / favored days row

    def _attributes(self, stats: UserStats, opts: RenderOptions, tx: dict, x: float, y: float) -> str:
        langs = len(stats.languages)
        rows = [
            ("commits", tx["str"], log_score(stats.total_commits, 5000),
             tx["str_detail"].format(n=fmt_int(stats.total_commits)), RUBY),
            ("languages", tx["int"], min(1, langs / 5) * 0.7 + log_score(stats.total_code_bytes, 5_000_000) * 0.3,
             tx["int_detail"].format(n=langs), ARCANE),
            ("stars", tx["cha"], log_score(stats.total_stars + stats.followers, 2000),
             tx["cha_detail"].format(stars=fmt_compact(stats.total_stars), followers=fmt_compact(stats.followers)), GOLD),
            ("prs", tx["dex"], log_score(stats.total_prs + stats.streak_days * 5, 1000),
             tx["dex_detail"].format(prs=fmt_int(stats.total_prs), streak=stats.streak_days), "#22C55E"),
        ]
        rows = [r for r in rows if opts.show(r[0])]
        out = [_heading(x, y, tx["attributes"], 330, opts.lang)]
        if not rows and opts.layout == "full":
            out.append(_italic(x, y + 36, tx["attributes_hidden"]))
        for i, (_, (abbr, label), norm, detail, color) in enumerate(rows):
            ry = y + 34 + i * 56
            score = max(1, round(3 + 17 * norm))
            out.append(
                f'<polygon points="{x + 22},{ry} {x + 44},{ry + 10} {x + 44},{ry + 30} {x + 22},{ry + 42} {x},{ry + 30} {x},{ry + 10}" '
                f'fill="#0F0C16" stroke="{color}" stroke-width="1.8"/>'
                f'<text x="{x + 22}" y="{ry + 26}" text-anchor="middle" class="r ink" font-size="13" font-weight="700">{esc(abbr)}</text>'
                f'<text x="{x + 58}" y="{ry + 14}" class="r ink" font-size="14" font-weight="700">{esc(fit(label, 230, 14))}</text>'
                f'<text x="{x + 330}" y="{ry + 14}" text-anchor="end" class="r" font-size="18" font-weight="700" fill="{color}">{score}</text>'
                f'<rect x="{x + 58}" y="{ry + 21}" width="240" height="7" rx="3.5" fill="#2A2336"/>'
                f'<rect class="fill" style="animation-delay:{i * 0.15:.2f}s" x="{x + 58}" y="{ry + 21}" '
                f'width="{max(4, 240 * score / 20):.1f}" height="7" rx="3.5" fill="{color}"/>'
                f'<text x="{x + 58}" y="{ry + 42}" class="s dim" font-size="10.5">{esc(fit(detail, 272, 10.5))}</text>'
            )
        return "".join(out)

    def _spellbook(self, stats: UserStats, tx: dict, lang: str, x: float, y: float) -> str:
        out = [_heading(x, y, tx["spellbook"], 340, lang)]
        if not stats.languages:
            out.append(_italic(x, y + 36, tx["no_spells"]))
        for i, item in enumerate(stats.languages[:5]):
            ry = y + 32 + i * 25
            out.append(
                f'<polygon points="{x + 6},{ry - 10} {x + 12},{ry - 4} {x + 6},{ry + 2} {x},{ry - 4}" fill="{esc(item.color)}" stroke="{GOLD}" stroke-width=".8"/>'
                f'<text x="{x + 20}" y="{ry}" class="r ink" font-size="13">{esc(truncate(item.name, 18))}</text>'
                f'<rect x="{x + 160}" y="{ry - 7}" width="130" height="5" rx="2.5" fill="#2A2336"/>'
                f'<rect class="fill" style="animation-delay:{0.3 + i * 0.1:.2f}s" x="{x + 160}" y="{ry - 7}" '
                f'width="{max(3, 130 * item.percentage / 100):.1f}" height="5" rx="2.5" fill="{GOLD}"/>'
                f'<text x="{x + 340}" y="{ry}" text-anchor="end" class="s dim" font-size="11">{item.percentage:.1f}%</text>'
            )
        return "".join(out)

    def _items(self, stats: UserStats, tx: dict, lang: str, x: float, y: float) -> str:
        out = [_heading(x, y, tx["items"], 340, lang)]
        if not stats.top_repos:
            out.append(_italic(x, y + 36, tx["items_empty"]))
        for i, repo in enumerate(stats.top_repos[:3]):
            ry = y + 32 + i * 24
            out.append(
                f'<path d="M{x + 1},{ry + 1} L{x + 11},{ry - 9} M{x + 3},{ry - 5} L{x + 7},{ry - 1}" stroke="{GOLD}" stroke-width="1.8" stroke-linecap="round"/>'
                f'<text x="{x + 20}" y="{ry}" class="r ink" font-size="13" font-weight="700">{esc(truncate(repo.name, 28))}</text>'
                f'<text x="{x + 340}" y="{ry}" text-anchor="end" class="s gold" font-size="11">★ {esc(fmt_compact(repo.stars))}</text>'
            )
        return "".join(out)

    def _header(self, stats: UserStats, opts: RenderOptions, tx: dict, level: int, xp: int, low: int, high: int,
                role: str) -> list[str]:
        w = self.width
        parts = []

        name_x = 40
        if opts.show("avatar") and stats.avatar_b64:
            parts.append(
                '<clipPath id="av"><circle cx="74" cy="70" r="36"/></clipPath>'
                f'<image href="{esc(stats.avatar_b64)}" x="38" y="34" width="72" height="72" clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>'
                f'<circle cx="74" cy="70" r="37" fill="none" stroke="{GOLD}" stroke-width="3"/>'
                f'<circle cx="74" cy="70" r="42" fill="none" stroke="{GOLD}" stroke-opacity=".35" stroke-dasharray="2 4"/>'
            )
            name_x = 128
        epithet = opts.custom_title or (tx["epithet"].format(place=stats.location) if stats.location else "")
        # The level line ends before the "XP n / m" caption at the right edge.
        level_line = fit(tx["level_line"].format(level=level, role=role), w - 180 - name_x, 14)
        room = w - 180 - name_x - text_px(level_line + "  ·  ", 14)
        tail = f"  ·  {fit(epithet, room, 14)}" if epithet and room > 60 else ""
        parts.append(
            f'<text x="{name_x}" y="56" class="r ink" font-size="25" font-weight="700">'
            f'{esc(fit(stats.display_name, w - 140 - name_x, 25))}</text>'
            f'<text x="{name_x}" y="80" class="r gold" font-size="15" font-style="italic">{esc(level_line + tail)}</text>'
        )
        # XP bar
        progress = (xp - low) / max(1, high - low)
        bar_x, bar_w = name_x, w - 40 - name_x
        parts.append(
            f'<rect x="{bar_x}" y="94" width="{bar_w}" height="10" rx="5" fill="#2A2336" stroke="{GOLD}" stroke-opacity=".5"/>'
            f'<rect class="fill" x="{bar_x}" y="94" width="{max(6, bar_w * progress):.1f}" height="10" rx="5" fill="url(#xp)"/>'
            f'<text x="{w - 40}" y="84" text-anchor="end" class="s dim" font-size="10.5">{esc(tx["xp"])} {fmt_int(xp)} / {fmt_int(high)}</text>'
        )
        # Level crest top-right
        parts.append(
            f'<polygon class="glint" points="{w - 66},26 {w - 44},36 {w - 44},56 {w - 66},66 {w - 88},56 {w - 88},36" fill="none" stroke="{GOLD}" stroke-width="1.5"/>'
            f'<text x="{w - 66}" y="52" text-anchor="middle" class="r gold" font-size="16" font-weight="700">{level}</text>'
        )
        return parts

    def _footer(self, w: int, h: int, text: str) -> str:
        return (f'<text x="{w / 2}" y="{h - 26}" text-anchor="middle" class="r dim" font-size="11" font-style="italic">'
                f'{esc(fit(text, w - 80, 11))}</text>')

    def _render_compact(self, stats: UserStats, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = self.width, self.height
        level, xp, low, high = level_info(stats)
        role = tx["classes"][archetype(stats)]
        parts = [DEFS, _frame(w, h)]
        parts += self._header(stats, opts, tx, level, xp, low, high, role)

        parts.append(self._attributes(stats, opts, tx, 40, 140))
        right_y = 140
        if opts.show("languages"):
            parts.append(self._spellbook(stats, tx, opts.lang, 410, right_y))
            right_y += 32 + min(5, max(1, len(stats.languages))) * 25 + 22
        if opts.show("top_repos"):
            parts.append(self._items(stats, tx, opts.lang, 410, right_y))
        quest = tx["footer"].format(years=stats.account_age_years, repos=fmt_int(stats.public_repos),
                                    followers=fmt_compact(stats.followers))
        parts.append(self._footer(w, h, quest))
        level_line = tx["level_line"].format(level=level, role=role)
        return svg_document(w, h, "".join(parts), style=STYLE, title=tx["title"].format(user=stats.username),
                            desc=f'{level_line}: {tx["desc"].format(commits=stats.total_commits, stars=stats.total_stars)}')

    # ------------------------------------------------------------------ full

    def _chronicle(self, stats: UserStats, opts: RenderOptions, tx: dict, x: float, y: float) -> str:
        out = [_heading(x, y, tx["chronicle"], 340, opts.lang)]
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
        bw, bh = 110, 42
        for i, (_, label, value) in enumerate(cells):
            bx, by = x + (i % 3) * (bw + 10), y + 20 + (i // 3) * (bh + 8)
            out.append(
                f'<g class="appear" style="animation-delay:{0.4 + i * 0.08:.2f}s">'
                f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="4" fill="{PANEL}" stroke="{GOLD}" stroke-opacity=".35"/>'
                f'<text x="{bx + bw / 2}" y="{by + 20}" text-anchor="middle" class="r gold" font-size="16" font-weight="700">'
                f'{esc(fit(value, bw - 8, 16))}</text>'
                f'<text x="{bx + bw / 2}" y="{by + 34}" text-anchor="middle" class="s dim" font-size="8.5"{spacing(opts.lang, .6)}>'
                f'{esc(fit_units(label, 19))}</text></g>'
            )
        return "".join(out)

    def _inventory(self, stats: UserStats, tx: dict, lang: str, x: float, y: float) -> str:
        width = self.width - 2 * x
        repos = stats.top_repos[:10]
        legend = "".join(
            f'<tspan fill="{color}">◆ {esc(tx["rarities"][index])}</tspan>{"   " if index < 4 else ""}'
            for _, index, color in RARITIES
        )
        out = [
            _heading(x, y, tx["inventory"], width, lang),
            f'<text x="{x + width}" y="{y}" text-anchor="end" class="s" font-size="9.5">{legend}</text>',
        ]
        if not repos:
            out.append(
                f'<rect x="{x}" y="{y + 26}" width="{width}" height="150" rx="6" fill="{PANEL}" stroke="{GOLD}" '
                f'stroke-opacity=".35" stroke-dasharray="4 5"/>'
                f'<text x="{x + width / 2}" y="{y + 96}" text-anchor="middle" class="r ink" font-size="16" font-style="italic">'
                f'{esc(tx["inventory_empty"])}</text>'
                f'<text x="{x + width / 2}" y="{y + 120}" text-anchor="middle" class="r dim" font-size="12" font-style="italic">'
                f'{esc(fit(tx["inventory_hint"], width - 20, 11))}</text>'
            )
            return "".join(out)
        col_w = (width - 20) / 2
        for i in range(10):
            cx = x + (i // 5) * (col_w + 20)
            ry = y + 30 + (i % 5) * 31
            if i >= len(repos):
                out.append(
                    f'<rect x="{cx}" y="{ry}" width="{col_w}" height="26" rx="4" fill="none" stroke="{DIM}" '
                    f'stroke-opacity=".3" stroke-dasharray="3 4"/>'
                    f'<text x="{cx + 18}" y="{ry + 17}" text-anchor="middle" class="r dim" font-size="11" opacity=".5">{NUMERALS[i]}</text>'
                    f'<text x="{cx + col_w / 2}" y="{ry + 17}" text-anchor="middle" class="r dim" font-size="11" '
                    f'font-style="italic" opacity=".6">{esc(tx["empty_slot"])}</text>'
                )
                continue
            repo = repos[i]
            name, color = rarity(repo.stars, tx)
            gx, gy = cx + 44, ry + 13
            out.append(
                f'<g class="appear" style="animation-delay:{0.2 + i * 0.07:.2f}s">'
                f'<rect x="{cx}" y="{ry}" width="{col_w}" height="26" rx="4" fill="{PANEL}" stroke="{color}" stroke-opacity=".45"/>'
                f'<rect x="{cx}" y="{ry}" width="3" height="26" rx="1.5" fill="{color}"/>'
                f'<text x="{cx + 18}" y="{ry + 17}" text-anchor="middle" class="r gold" font-size="11.5" font-weight="700">{NUMERALS[i]}</text>'
                f'<polygon points="{gx},{gy - 7} {gx + 6},{gy} {gx},{gy + 7} {gx - 6},{gy}" fill="{esc(repo.language_color)}" '
                f'stroke="{color}" stroke-width="1.2"/>'
                f'<text x="{cx + 58}" y="{ry + 17.5}" class="r" font-size="13" font-weight="700" fill="{color}">'
                f'{esc(fit(repo.name, col_w - 172, 13))}</text>'
                f'<text x="{cx + col_w - 58}" y="{ry + 17}" text-anchor="end" class="s gold" font-size="11">★ {esc(fmt_compact(repo.stars))}</text>'
                f'<text x="{cx + col_w - 10}" y="{ry + 17}" text-anchor="end" class="s dim" font-size="11">⑂ {esc(fmt_compact(repo.forks))}</text>'
                f'<title>{esc(name)} · {esc(truncate(repo.name, 60))}</title></g>'
            )
        return "".join(out)

    def _quest_log(self, stats: UserStats, tx: dict, lang: str, x: float, y: float) -> str:
        """12-week contribution grid (one column per week, Mon..Sun rows)."""
        activity = stats.recent_activity
        out = [_heading(x, y, tx["quest_log"], 330, lang)]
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
        gx, gy = x + 22, y + 24
        for row in (0, 2, 4, 6):
            out.append(f'<text x="{x}" y="{gy + row * (cell + gap) + 10}" class="s dim" font-size="8.5">'
                       f'{esc(weekday_name(row, lang))}</text>')
        columns = 0
        for i, count in enumerate(activity):
            day = start + timedelta(days=i)
            col = (day - first_monday).days // 7
            columns = max(columns, col + 1)
            level = 0 if count == 0 else min(4, 1 + int(3 * count / peak))
            out.append(
                f'<rect x="{gx + col * (cell + gap)}" y="{gy + day.weekday() * (cell + gap)}" width="{cell}" height="{cell}" '
                f'rx="2" fill="{HEAT[level]}"/>'
            )
        grid_w = columns * (cell + gap) - gap
        tx_x = gx + grid_w + 16
        room = x + 340 - tx_x
        active = sum(1 for d in activity if d > 0)
        out.append(
            f'<text x="{tx_x}" y="{gy + 12}" class="s dim" font-size="9"{spacing(lang, .6)}>{esc(fit(tx["days_on_quest"], room, 8.5))}</text>'
            f'<text x="{tx_x}" y="{gy + 34}" class="r gold" font-size="20" font-weight="700">{active}'
            f'<tspan class="dim" font-size="12"> / {len(activity)}</tspan></text>'
            f'<text x="{tx_x}" y="{gy + 60}" class="s dim" font-size="9"{spacing(lang, .6)}>{esc(fit(tx["best_day"], room, 8.5))}</text>'
            f'<text x="{tx_x}" y="{gy + 78}" class="r ink" font-size="14" font-weight="700">'
            f'{esc(fit(tx["n_deeds"].format(n=max(activity)), room, 14))}</text>'
            + "".join(f'<rect x="{tx_x + k * 13}" y="{gy + 92}" width="10" height="10" rx="2" fill="{HEAT[k]}"/>' for k in range(5))
        )
        return "".join(out)

    def _favored_days(self, stats: UserStats, tx: dict, lang: str, x: float, y: float) -> str:
        totals = stats.weekday_totals
        out = [_heading(x, y, tx["favored_days"], 340, lang)]
        if not any(totals):
            out.append(_italic(x, y + 36, tx["no_tales"]))
            return "".join(out)
        top = max(totals)
        peak = totals.index(top)
        slot, bar_w, max_h, base = 340 / 7, 26, 72, y + 108
        for d, total in enumerate(totals):
            bx = x + d * slot + (slot - bar_w) / 2
            bh = max(2, max_h * total / top)
            color = GOLD if d == peak else ARCANE
            out.append(
                f'<rect x="{bx:.1f}" y="{base - max_h}" width="{bar_w}" height="{max_h}" rx="3" fill="{TRACK}" fill-opacity=".6"/>'
                f'<rect class="rise" style="animation-delay:{0.3 + d * 0.06:.2f}s" x="{bx:.1f}" y="{base - bh:.1f}" '
                f'width="{bar_w}" height="{bh:.1f}" rx="3" fill="{color}" fill-opacity="{1 if d == peak else 0.7}"/>'
                f'<text x="{bx + bar_w / 2:.1f}" y="{base - max_h - 6}" text-anchor="middle" class="s {"gold" if d == peak else "dim"}" '
                f'font-size="9.5">{esc(fmt_compact(total))}</text>'
                f'<text x="{bx + bar_w / 2:.1f}" y="{base + 14}" text-anchor="middle" class="r {"gold" if d == peak else "ink"}" '
                f'font-size="11" font-weight="{700 if d == peak else 400}">{esc(weekday_name(d, lang))}</text>'
            )
        return "".join(out)

    def _render_full(self, stats: UserStats, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        lang = opts.lang
        w = self.width
        show_inventory = opts.show("top_repos")
        h = (self.full_height - (0 if show_inventory else self.inventory_height)
             - (0 if opts.show("activity") else self.quest_height))
        level, xp, low, high = level_info(stats)
        role = tx["classes"][archetype(stats)]
        parts = [DEFS, _frame(w, h)]
        parts += self._header(stats, opts, tx, level, xp, low, high, role)

        parts.append(self._attributes(stats, opts, tx, 40, 140))
        if opts.show("languages"):
            parts.append(self._spellbook(stats, tx, lang, 410, 140))
            parts.append(self._chronicle(stats, opts, tx, 410, 306 if stats.languages else 216))
        else:
            parts.append(self._chronicle(stats, opts, tx, 410, 140))

        y = 446
        if show_inventory:
            parts.append(self._inventory(stats, tx, lang, 40, y))
            y += self.inventory_height
        if opts.show("activity"):
            parts.append(self._quest_log(stats, tx, lang, 40, y))
            parts.append(self._favored_days(stats, tx, lang, 410, y))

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
        body = (
            DEFS + _frame(w, h)
            + f'<text x="{w / 2}" y="86" text-anchor="middle" class="r" font-size="30" font-weight="700" fill="{RUBY}">'
            + f'{esc(fit(title, w - 80, 30))}</text>'
            + f'<text x="{w / 2}" y="120" text-anchor="middle" class="r ink" font-size="14" font-style="italic">'
            + f'{esc(fit(tx["oracle"].format(detail=detail), w - 80, 13))}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = 540, 64
        text = fit(tx["visitor"].format(place=fit_units(label, 32)), w - 76, 13.5)
        body = (
            DEFS
            + f'<rect width="{w}" height="{h}" rx="8" fill="url(#vig)" stroke="{GOLD}" stroke-width="2"/>'
            + f'<circle cx="32" cy="32" r="13" fill="none" stroke="{GOLD}" stroke-width="1.5"/>'
            + f'<polygon class="glint" points="32,21 35,32 32,43 29,32" fill="{RUBY}"/>'
            + f'<text x="56" y="38" class="r ink" font-size="15" font-style="italic">{esc(text)}</text>'
        )
        return svg_document(w, h, body, style=STYLE, title=text)
