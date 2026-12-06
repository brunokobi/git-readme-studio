"""Anime Hero: the profile as a hunter's "System" status window, in the style of leveling anime.

Holographic blue windows with a [!] notice header (status, skills, daily quest, gates), a dimensional gate
glowing in the dark background, shadows pouring out of the portrait and a hunter rank from E to S.
Without an avatar, an original hooded silhouette with glowing eyes stands in. No titles or characters
of any existing work are used.
"""

import math

from ..i18n import fit as fit_units
from ..i18n import pick
from ..models import UserStats
from .base import SANS, RenderOptions, archetype, esc, fmt_compact, fmt_int, log_score, svg_document
from .rpg import level_info
from .tcg_card import NO_SPACING, SERIF, TcgCardTheme, _fit, _ls, _text_px
from .tcg_card import TEXT as TCG_TEXT

SYS = "#38BDF8"
SYS_LT = "#BAE6FD"
CYAN = SYS
VIOLET = "#A855F7"
INK = "#F0F9FF"
DIM = "#7FA6C9"
NIGHT = "#03060F"
WIN = "#071A33"

STYLE = (
    f".s{{font-family:{SANS}}}.r{{font-family:{SERIF}}}.ink{{fill:{INK}}}.dim{{fill:{DIM}}}.sys{{fill:{SYS}}}"
    ".grow{transform-box:fill-box;transform-origin:left;animation:grow 1s ease-out both}"
    "@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
    ".pop{animation:pop .6s ease-out both}@keyframes pop{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}"
    ".float{animation:float 6s linear infinite both}"
    "@keyframes float{0%{opacity:0;transform:translateY(0)}20%{opacity:.9}100%{opacity:0;transform:translateY(-70px)}}"
    ".flick{transform-box:fill-box;transform-origin:bottom;animation:flick 2.2s ease-in-out infinite alternate both}"
    "@keyframes flick{from{transform:scaleY(1) skewX(0)}to{transform:scaleY(1.08) skewX(-4deg)}}"
    ".glow{animation:glow 2.6s ease-in-out infinite alternate both}@keyframes glow{from{opacity:1}to{opacity:.55}}"
    ".rise{animation:rise 4s ease-in-out infinite alternate both}@keyframes rise{to{transform:translateY(-5px);opacity:.8}}"
    ".spin{transform-box:fill-box;transform-origin:center;animation:spin 40s linear infinite}"
    "@keyframes spin{to{transform:rotate(360deg)}}"
)

TEXT = {
    "en": {
        "title": "Status window of @{user}",
        "desc": "Hunter rank {rank}, level {level}: {commits} commits, {stars} stars and {followers} followers.",
        "player": "PLAYER", "status": "STATUS", "level": "LEVEL", "name": "NAME", "job": "JOB", "title_l": "TITLE",
        "title_fmt": "{lang} Specialist", "no_title": "Awakened Developer",
        "stats": {"str": "STRENGTH", "agi": "AGILITY", "per": "PERCEPTION", "vit": "VITALITY", "int": "INTELLIGENCE", "pts": "POINTS"},
        "hints": {"str": "stars", "agi": "pull requests", "per": "issues", "vit": "best streak", "int": "repositories", "pts": "followers"},
        "skills": "SKILLS", "passive": "PASSIVE", "active": "ACTIVE", "no_skills": "No skills unlocked yet.",
        "hidden": "Hidden by the player.", "quest": "DAILY QUEST", "quest_sub": "Become a stronger developer",
        "goals": ("Contributions this year", "Pull requests", "Issues", "Current streak (days)"),
        "done": "COMPLETE", "ongoing": "IN PROGRESS", "reward": "Reward: +1 level",
        "gates": "GATES // TOP {n}", "no_gates": "No gates opened yet.", "unknown": "unknown",
        "visitor": "[!] {label} entered the dungeon",
    },
    "pt": {
        "title": "Janela de status de @{user}",
        "desc": "Rank de caçador {rank}, nível {level}: {commits} commits, {stars} estrelas e {followers} seguidores.",
        "player": "JOGADOR", "status": "STATUS", "level": "NÍVEL", "name": "NOME", "job": "CLASSE", "title_l": "TÍTULO",
        "title_fmt": "Especialista em {lang}", "no_title": "Dev Desperto",
        "stats": {"str": "FORÇA", "agi": "AGILIDADE", "per": "PERCEPÇÃO", "vit": "VITALIDADE", "int": "INTELIGÊNCIA", "pts": "PONTOS"},
        "hints": {"str": "estrelas", "agi": "pull requests", "per": "issues", "vit": "maior sequência", "int": "repositórios", "pts": "seguidores"},
        "skills": "HABILIDADES", "passive": "PASSIVA", "active": "ATIVA", "no_skills": "Nenhuma habilidade desbloqueada.",
        "hidden": "Oculto pelo jogador.", "quest": "MISSÃO DIÁRIA", "quest_sub": "Torne-se um dev mais forte",
        "goals": ("Contribuições no ano", "Pull requests", "Issues", "Sequência atual (dias)"),
        "done": "COMPLETA", "ongoing": "EM ANDAMENTO", "reward": "Recompensa: +1 nível",
        "gates": "PORTAIS // TOP {n}", "no_gates": "Nenhum portal aberto ainda.", "unknown": "desconhecida",
        "visitor": "[!] {label} entrou na masmorra",
    },
    "de": {
        "title": "Statusfenster von @{user}",
        "desc": "Jäger-Rang {rank}, Stufe {level}: {commits} Commits, {stars} Sterne und {followers} Follower.",
        "player": "SPIELER", "status": "STATUS", "level": "STUFE", "name": "NAME", "job": "KLASSE", "title_l": "TITEL",
        "title_fmt": "{lang}-Spezialist", "no_title": "Erwachter Entwickler",
        "stats": {"str": "STÄRKE", "agi": "AGILITÄT", "per": "WAHRNEHMUNG", "vit": "VITALITÄT", "int": "INTELLIGENZ", "pts": "PUNKTE"},
        "hints": {"str": "Sterne", "agi": "Pull Requests", "per": "Issues", "vit": "längste Serie", "int": "Repositorys", "pts": "Follower"},
        "skills": "FÄHIGKEITEN", "passive": "PASSIV", "active": "AKTIV", "no_skills": "Noch keine Fähigkeiten freigeschaltet.",
        "hidden": "Vom Spieler verborgen.", "quest": "TÄGLICHE QUEST", "quest_sub": "Werde ein stärkerer Entwickler",
        "goals": ("Beiträge dieses Jahr", "Pull Requests", "Issues", "Aktuelle Serie (Tage)"),
        "done": "ABGESCHLOSSEN", "ongoing": "LÄUFT", "reward": "Belohnung: +1 Stufe",
        "gates": "TORE // TOP {n}", "no_gates": "Noch keine Tore geöffnet.", "unknown": "unbekannt",
        "visitor": "[!] {label} hat den Dungeon betreten",
    },
    "hi": {
        "title": "@{user} की स्टेटस विंडो",
        "desc": "हंटर रैंक {rank}, लेवल {level}: {commits} कमिट, {stars} स्टार और {followers} फ़ॉलोअर।",
        "player": "खिलाड़ी", "status": "स्टेटस", "level": "लेवल", "name": "नाम", "job": "वर्ग", "title_l": "उपाधि",
        "title_fmt": "{lang} विशेषज्ञ", "no_title": "जागृत डेवलपर",
        "stats": {"str": "ताक़त", "agi": "फुर्ती", "per": "बोध", "vit": "जीवनशक्ति", "int": "बुद्धि", "pts": "अंक"},
        "hints": {"str": "स्टार", "agi": "पुल रिक्वेस्ट", "per": "इश्यू", "vit": "सबसे लंबी स्ट्रीक", "int": "रिपॉज़िटरी", "pts": "फ़ॉलोअर"},
        "skills": "कौशल", "passive": "निष्क्रिय", "active": "सक्रिय", "no_skills": "अभी कोई कौशल अनलॉक नहीं हुआ।",
        "hidden": "खिलाड़ी ने छिपाया।", "quest": "दैनिक क्वेस्ट", "quest_sub": "एक मज़बूत डेवलपर बनो",
        "goals": ("इस साल के योगदान", "पुल रिक्वेस्ट", "इश्यू", "मौजूदा स्ट्रीक (दिन)"),
        "done": "पूरा", "ongoing": "जारी", "reward": "इनाम: +1 लेवल",
        "gates": "द्वार // शीर्ष {n}", "no_gates": "अभी कोई द्वार नहीं खुला।", "unknown": "अज्ञात",
        "visitor": "[!] {label} कालकोठरी में आया",
    },
    "zh": {
        "title": "@{user} 的状态窗口",
        "desc": "猎人阶级 {rank}，等级 {level}：{commits} 次提交、{stars} 个星标、{followers} 位关注者。",
        "player": "玩家", "status": "状态", "level": "等级", "name": "姓名", "job": "职业", "title_l": "称号",
        "title_fmt": "{lang} 专家", "no_title": "觉醒的开发者",
        "stats": {"str": "力量", "agi": "敏捷", "per": "感知", "vit": "体力", "int": "智力", "pts": "点数"},
        "hints": {"str": "星标", "agi": "拉取请求", "per": "议题", "vit": "最长连续", "int": "仓库", "pts": "关注者"},
        "skills": "技能", "passive": "被动", "active": "主动", "no_skills": "尚未解锁技能。",
        "hidden": "已被玩家隐藏。", "quest": "每日任务", "quest_sub": "成为更强的开发者",
        "goals": ("今年贡献", "拉取请求", "议题", "当前连续（天）"),
        "done": "已完成", "ongoing": "进行中", "reward": "奖励：等级 +1",
        "gates": "传送门 // 前 {n}", "no_gates": "还没有开启传送门。", "unknown": "未知",
        "visitor": "[!] {label} 进入了地下城",
    },
    "ja": {
        "title": "@{user} のステータスウィンドウ",
        "desc": "ハンターランク {rank}、レベル {level}：コミット {commits}、スター {stars}、フォロワー {followers}。",
        "player": "プレイヤー", "status": "ステータス", "level": "レベル", "name": "名前", "job": "職業", "title_l": "称号",
        "title_fmt": "{lang}の専門家", "no_title": "覚醒した開発者",
        "stats": {"str": "筋力", "agi": "敏捷", "per": "感覚", "vit": "体力", "int": "知力", "pts": "ポイント"},
        "hints": {"str": "スター", "agi": "プルリクエスト", "per": "Issue", "vit": "最長連続", "int": "リポジトリ", "pts": "フォロワー"},
        "skills": "スキル", "passive": "パッシブ", "active": "アクティブ", "no_skills": "まだスキルが解放されていない。",
        "hidden": "プレイヤーが非表示にした。", "quest": "デイリークエスト", "quest_sub": "より強い開発者になれ",
        "goals": ("今年の貢献", "プルリクエスト", "Issue", "現在の連続日数"),
        "done": "達成", "ongoing": "進行中", "reward": "報酬：レベル +1",
        "gates": "ゲート // トップ {n}", "no_gates": "まだゲートは開いていない。", "unknown": "不明",
        "visitor": "[!] {label} がダンジョンに入った",
    },
}

# (stat key, value getter, option that hides it)
STATS = (
    ("str", lambda s: s.total_stars, "stars"), ("agi", lambda s: s.total_prs, "prs"),
    ("per", lambda s: s.total_issues, "issues"), ("vit", lambda s: s.longest_streak_days, "streak"),
    ("int", lambda s: s.public_repos, "repos"), ("pts", lambda s: s.followers, "followers"),
)
# daily quest goals: (value getter, target, option that hides it)
GOALS = ((lambda s: s.contributions_last_year, 1000, "activity"), (lambda s: s.total_prs, 100, "prs"),
         (lambda s: s.total_issues, 50, "issues"), (lambda s: s.streak_days, 30, "streak"))
GATE_RANKS = ((500, "S"), (100, "A"), (50, "B"), (25, "C"), (5, "D"), (0, "E"))


def _defs() -> str:
    return (
        "<defs>"
        '<linearGradient id="neon" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#22D3EE"/>'
        '<stop offset=".55" stop-color="#3B82F6"/><stop offset="1" stop-color="#A855F7"/></linearGradient>'
        '<radialGradient id="aura" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#7C3AED" stop-opacity=".55"/>'
        '<stop offset="1" stop-color="#7C3AED" stop-opacity="0"/></radialGradient>'
        '<radialGradient id="aura2" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#0EA5E9" stop-opacity=".4"/>'
        '<stop offset="1" stop-color="#0EA5E9" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="flame" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#6D28D9"/>'
        '<stop offset=".6" stop-color="#A855F7" stop-opacity=".8"/><stop offset="1" stop-color="#E879F9" stop-opacity="0"/></linearGradient>'
        '<linearGradient id="artbg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#101B44"/>'
        '<stop offset="1" stop-color="#1C0F3F"/></linearGradient>'
        '<linearGradient id="steel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E0F2FE"/>'
        '<stop offset=".5" stop-color="#93C5FD"/><stop offset="1" stop-color="#3B82F6"/></linearGradient>'
        '<radialGradient id="mana" cx=".35" cy=".35" r=".7"><stop offset="0" stop-color="#BFDBFE"/>'
        '<stop offset=".6" stop-color="#2563EB"/><stop offset="1" stop-color="#1E1B4B"/></radialGradient>'
        '<filter id="nglow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3" result="b"/>'
        '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
        '<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2"/></filter>'
        "</defs>"
    )


def _flame(x: float, y: float, s: float, flip: bool = False, delay: float = 0) -> str:
    """Purple flame wisp, its base at (x, y)."""
    k = -1 if flip else 1
    d = (f"M{x},{y} C{x + k * 30 * s},{y - 30 * s} {x - k * 10 * s},{y - 60 * s} {x + k * 20 * s},{y - 100 * s} "
         f"C{x + k * 40 * s},{y - 70 * s} {x + k * 60 * s},{y - 50 * s} {x + k * 44 * s},{y - 18 * s} "
         f"C{x + k * 70 * s},{y - 40 * s} {x + k * 80 * s},{y - 10 * s} {x + k * 60 * s},{y} Z")
    return f'<path class="flick" style="animation-delay:{delay:.1f}s" d="{d}" fill="url(#flame)" opacity=".75"/>'


def _backdrop(w: int, h: int) -> str:
    """Dark void with a dimensional gate glowing at the top right, rising motes and shadow fog at the bottom."""
    gx, gy = w - 150, 150
    rings = "".join(
        f'<ellipse class="spin" cx="{gx}" cy="{gy}" rx="{150 - i * 22}" ry="{186 - i * 27}" fill="none" '
        f'stroke="{("#38BDF8", "#6366F1", "#A855F7")[i % 3]}" stroke-opacity="{.3 + i * .08:.2f}" stroke-width="{6 - i}" '
        f'stroke-dasharray="{40 + i * 9} {18 + i * 5}" style="animation-duration:{30 + i * 8}s"/>' for i in range(5)
    )
    motes = "".join(
        f'<rect class="float" style="animation-delay:{(i * .9) % 6:.1f}s" x="{(i * 113) % (w - 40) + 20}" '
        f'y="{h - 40 - (i * 71) % (h - 120)}" width="{2 + i % 2}" height="{2 + i % 2}" fill="{SYS_LT}"/>' for i in range(18)
    )
    return (
        '<defs><radialGradient id="gate" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#E0F2FE" stop-opacity=".8"/>'
        '<stop offset=".35" stop-color="#3B82F6" stop-opacity=".35"/><stop offset=".7" stop-color="#6D28D9" stop-opacity=".18"/>'
        '<stop offset="1" stop-color="#6D28D9" stop-opacity="0"/></radialGradient>'
        '<linearGradient id="fog" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1E0B3A" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#1E0B3A" stop-opacity=".9"/></linearGradient></defs>'
        f'<rect width="{w}" height="{h}" rx="14" fill="{NIGHT}"/>'
        f'<clipPath id="bd"><rect width="{w}" height="{h}" rx="14"/></clipPath><g clip-path="url(#bd)">'
        f'<ellipse cx="{gx}" cy="{gy}" rx="220" ry="260" fill="url(#gate)"/>{rings}'
        f'<rect y="{h - 140}" width="{w}" height="140" fill="url(#fog)"/>{motes}</g>'
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="none" stroke="{SYS}" stroke-opacity=".3"/>'
    )


def _window(x: float, y: float, w: float, h: float, title: str, lang: str, notice: bool = False) -> str:
    """Holographic system window: translucent blue panel, glowing edge, corner ticks and a centred title
    between two rules, with a [!] mark on the notice windows."""
    t = 9
    ticks = "".join(
        f'<path d="M{cx},{cy + dy * t} V{cy} H{cx + dx * t}" fill="none" stroke="{SYS_LT}" stroke-width="2"/>'
        for cx, cy, dx, dy in ((x, y, 1, 1), (x + w, y, -1, 1), (x, y + h, 1, -1), (x + w, y + h, -1, -1))
    )
    title = _fit(title, w - 120, 12)
    tw = _text_px(title, 12) * (1 if lang in NO_SPACING else 1.18) + (34 if notice else 0)
    cx = x + w / 2
    mark = ""
    tx = cx
    if notice:
        mx = cx - tw / 2 + 9
        mark = (f'<circle cx="{mx:.1f}" cy="{y + 21}" r="8.5" fill="none" stroke="{SYS_LT}" stroke-width="1.6"/>'
                f'<text x="{mx:.1f}" y="{y + 25.5}" text-anchor="middle" class="s" font-size="12" font-weight="900" fill="{SYS_LT}">!</text>')
        tx = cx + 13
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{WIN}" fill-opacity=".78" stroke="{SYS}" '
        'stroke-opacity=".85" stroke-width="1.4" filter="url(#nglow)"/>'
        f'<rect x="{x + 4}" y="{y + 4}" width="{w - 8}" height="{h - 8}" rx="2" fill="none" stroke="{SYS}" stroke-opacity=".18"/>'
        + ticks + mark
        + f'<line x1="{x + 18}" y1="{y + 21}" x2="{cx - tw / 2 - 10:.1f}" y2="{y + 21}" stroke="{SYS}" stroke-opacity=".5"/>'
        f'<line x1="{cx + tw / 2 + 10:.1f}" y1="{y + 21}" x2="{x + w - 18}" y2="{y + 21}" stroke="{SYS}" stroke-opacity=".5"/>'
        f'<text x="{tx:.1f}" y="{y + 25.5}" text-anchor="middle" class="s ink" font-size="12" font-weight="800"'
        f'{_ls(lang, 2.4)} filter="url(#nglow)">{esc(title)}</text>'
    )


def _hero(x: float, y: float, size: float) -> str:
    """Original hooded silhouette: aura flames behind, dark hood, glowing cyan and violet eyes."""
    cx = x + size / 2
    s = size / 236
    hood = (f"M{cx - 70 * s:.1f},{y + size:.1f} C{cx - 78 * s:.1f},{y + 150 * s:.1f} {cx - 66 * s:.1f},{y + 52 * s:.1f} "
            f"{cx:.1f},{y + 40 * s:.1f} C{cx + 66 * s:.1f},{y + 52 * s:.1f} {cx + 78 * s:.1f},{y + 150 * s:.1f} "
            f"{cx + 70 * s:.1f},{y + size:.1f} Z")
    face = (f"M{cx - 36 * s:.1f},{y + 112 * s:.1f} C{cx - 36 * s:.1f},{y + 80 * s:.1f} {cx + 36 * s:.1f},{y + 80 * s:.1f} "
            f"{cx + 36 * s:.1f},{y + 112 * s:.1f} L{cx + 26 * s:.1f},{y + 160 * s:.1f} L{cx:.1f},{y + 172 * s:.1f} "
            f"L{cx - 26 * s:.1f},{y + 160 * s:.1f} Z")
    rays = "".join(
        f'<line x1="{cx:.1f}" y1="{y + 115 * s:.1f}" x2="{cx + 200 * math.cos(a / 18 * 6.283):.1f}" '
        f'y2="{y + 115 * s + 200 * math.sin(a / 18 * 6.283):.1f}" stroke="#E0F2FE" stroke-opacity=".08" '
        f'stroke-width="2"/>' for a in range(18)
    )
    return (
        f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="6" fill="url(#artbg)"/>'
        f'<g clip-path="url(#av)">{rays}'
        f'<circle cx="{cx:.1f}" cy="{y + 130 * s:.1f}" r="{110 * s:.1f}" fill="url(#aura2)"/>'
        + _flame(cx - 112 * s, y + size, 2.0 * s, delay=0.2) + _flame(cx + 112 * s, y + size, 2.0 * s, flip=True, delay=0.9)
        + _flame(cx - 40 * s, y + 70 * s, 0.9 * s, delay=0.5) + _flame(cx + 40 * s, y + 70 * s, 0.9 * s, flip=True, delay=1.3)
        + f'<path d="{hood}" fill="#0A0F24" stroke="#22D3EE" stroke-opacity=".5" stroke-width="1.5"/>'
        f'<path d="{face}" fill="#151B3A"/>'
        f'<path d="M{cx - 40 * s:.1f},{y + 100 * s:.1f} Q{cx:.1f},{y + 70 * s:.1f} {cx + 40 * s:.1f},{y + 100 * s:.1f} '
        f'L{cx + 30 * s:.1f},{y + 112 * s:.1f} Q{cx:.1f},{y + 92 * s:.1f} {cx - 30 * s:.1f},{y + 112 * s:.1f} Z" fill="#0A0F24"/>'
        f'<ellipse class="glow" cx="{cx - 15 * s:.1f}" cy="{y + 124 * s:.1f}" rx="{7 * s:.1f}" ry="{3.2 * s:.1f}" fill="#67E8F9" filter="url(#nglow)"/>'
        f'<ellipse class="glow" style="animation-delay:.6s" cx="{cx + 15 * s:.1f}" cy="{y + 124 * s:.1f}" rx="{7 * s:.1f}" '
        f'ry="{3.2 * s:.1f}" fill="#D8B4FE" filter="url(#nglow)"/></g>'
    )


# Hunter rank from E to S: a blend of log-scaled activity, so steady work counts as much as fame.
RANKS = (("S", 0.70), ("A", 0.58), ("B", 0.46), ("C", 0.34), ("D", 0.22), ("E", 0.0))
RANK_COLORS = {"S": ("#FDE68A", "#A855F7"), "A": ("#E9D5FF", "#8B5CF6"), "B": ("#A5F3FC", "#22D3EE"),
               "C": ("#BBF7D0", "#22C55E"), "D": ("#CBD5E1", "#64748B"), "E": ("#E2E8F0", "#475569")}
RANK_LABEL = {"pt": "RANK", "en": "RANK", "de": "RANG", "hi": "रैंक", "zh": "阶级", "ja": "ランク"}


def hunter_rank(stats: UserStats) -> str:
    score = (log_score(stats.total_commits, 2000) + log_score(stats.contributions_last_year, 1000)
             + log_score(stats.total_stars, 500) + log_score(stats.followers, 200)
             + log_score(stats.total_prs, 200) + log_score(stats.account_age_years, 10)) / 6
    return next(letter for letter, floor in RANKS if score >= floor)


def _rank_badge(stats: UserStats, lang: str, cx: float, cy: float) -> str:
    letter = hunter_rank(stats)
    light, glow = RANK_COLORS[letter]
    r = 26
    hexagon = " ".join(f"{cx + r * math.cos(math.radians(60 * k - 90)):.1f},{cy + r * math.sin(math.radians(60 * k - 90)):.1f}"
                       for k in range(6))
    inner = " ".join(f"{cx + (r - 5) * math.cos(math.radians(60 * k - 90)):.1f},{cy + (r - 5) * math.sin(math.radians(60 * k - 90)):.1f}"
                     for k in range(6))
    label = RANK_LABEL.get(lang, "RANK")
    return (
        f'<g class="glow"><polygon points="{hexagon}" fill="#07020F" fill-opacity=".92" stroke="{glow}" stroke-width="2.5" '
        'filter="url(#nglow)"/>'
        f'<polygon points="{inner}" fill="none" stroke="{light}" stroke-opacity=".45"/></g>'
        f'<text x="{cx}" y="{cy + 11}" text-anchor="middle" font-family="Georgia,\'Times New Roman\',serif" font-size="32" '
        f'font-weight="700" font-style="italic" fill="{light}" filter="url(#nglow)">{letter}</text>'
        f'<rect x="{cx - 22}" y="{cy + r - 4}" width="44" height="14" rx="3" fill="{glow}"/>'
        f'<text x="{cx}" y="{cy + r + 6.5}" text-anchor="middle" class="s" font-size="8.5" font-weight="800" fill="#07020F"'
        f'{_ls(lang, 1.5)}>{label}</text>'
    )


def _shadow_defs() -> str:
    return (
        "<defs>"
        '<filter id="smoke" x="-60%" y="-60%" width="220%" height="220%">'
        '<feTurbulence type="fractalNoise" baseFrequency="0.012 0.028" numOctaves="2" seed="11" result="n"/>'
        '<feDisplacementMap in="SourceGraphic" in2="n" scale="26" xChannelSelector="R" yChannelSelector="G" result="d"/>'
        '<feGaussianBlur in="d" stdDeviation="3.6"/></filter>'
        '<filter id="haze" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="10"/></filter>'
        '<linearGradient id="sink" x1="0" y1="0" x2="0" y2="1"><stop offset=".45" stop-color="#05020C" stop-opacity="0"/>'
        '<stop offset=".8" stop-color="#05020C" stop-opacity=".55"/><stop offset="1" stop-color="#05020C" stop-opacity=".92"/></linearGradient>'
        "</defs>"
    )


def _tendril(x0: float, y0: float, x1: float, y1: float, sway: float, width: float, color: str, opacity: float) -> str:
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    return (f'<path d="M{x0:.1f},{y0:.1f} Q{mx + sway:.1f},{my:.1f} {x1:.1f},{y1:.1f}" fill="none" stroke="{color}" '
            f'stroke-opacity="{opacity}" stroke-width="{width:.1f}" stroke-linecap="round"/>')


def _shadows(ax: float, ay: float, asz: float, layer: str) -> str:
    """Wisps of shadow, displaced by turbulence into smoke. back: behind the frame and spilling past it;
    inner: rising over the bottom of the portrait; front: curling over the frame edges."""
    s = asz / 236
    bottom, right = ay + asz, ax + asz
    t = []
    if layer == "back":
        for i, (fx, top, sway, wd) in enumerate(((0.04, -14, -34, 40), (0.25, 4, 26, 30), (0.5, -14, -18, 34),
                                                (0.76, 2, 30, 32), (0.96, -12, 24, 40))):
            x = ax + asz * fx
            t.append(_tendril(x, bottom + 14, x + sway * s * .6, ay + top * s, sway * s, wd * s, "#12062A", .95))
            t.append(_tendril(x + 6, bottom, x + sway * s * .5, ay + (top + 22) * s, sway * s * .8, wd * s * .35, "#C084FC", .6))
        for side, k in ((ax, -1), (right, 1)):
            for j, fy in enumerate((0.25, 0.55, 0.85)):
                y = ay + asz * fy
                t.append(_tendril(side, y, side + k * 44 * s, y - 50 * s, k * 18 * s, (30 - j * 4) * s, "#12062A", .9))
                t.append(_tendril(side, y + 6, side + k * 36 * s, y - 38 * s, k * 14 * s, 6 * s, "#C084FC", .55))
        halo = (f'<rect x="{ax - 22}" y="{ay - 6}" width="{asz + 44}" height="{asz + 30}" rx="30" fill="#8B5CF6" fill-opacity=".75" '
                'filter="url(#haze)"/>'
                f'<ellipse cx="{ax + asz / 2}" cy="{ay + asz + 6}" rx="{asz * .62:.0f}" ry="26" fill="#A855F7" fill-opacity=".6" filter="url(#haze)"/>')
        return halo + f'<g class="rise" filter="url(#smoke)">{"".join(t)}</g>'
    if layer == "inner":
        for fx, sway in ((0.1, 20), (0.3, -24), (0.55, 18), (0.8, -20), (0.95, 14)):
            x = ax + asz * fx
            t.append(_tendril(x, bottom + 10, x + sway * s, bottom - asz * .3, sway * s, 40 * s, "#0B0418", .7))
            t.append(_tendril(x + 8, bottom + 10, x + sway * s * 1.3, bottom - asz * .2, sway * s, 7 * s, "#A855F7", .3))
        return f'<g class="rise" style="animation-delay:.8s" filter="url(#smoke)">{"".join(t)}</g>'
    for x, y, dx, dy, sway in ((ax, bottom, -30, -46, -16), (right, bottom, 30, -42, 16), (ax + asz * .5, bottom, 8, 36, 20),
                               (right, ay + asz * .45, 34, -30, 12), (ax, ay + asz * .55, -30, -28, -12)):
        t.append(_tendril(x, y, x + dx * s, y + dy * s, sway * s, 24 * s, "#0B0418", .85))
        t.append(_tendril(x, y, x + dx * s * .8, y + dy * s * .8, sway * s, 6 * s, "#C084FC", .35))
    return f'<g class="rise" style="animation-delay:1.6s" filter="url(#smoke)">{"".join(t)}</g>'




def _gate_rank(stars: int) -> str:
    return next(letter for floor, letter in GATE_RANKS if stars >= floor)


def _bar(x: float, y: float, w: float, frac: float, color: str, delay: float = 0) -> str:
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="7" rx="1.5" fill="#fff" fill-opacity=".08" '
            f'stroke="{SYS}" stroke-opacity=".35" stroke-width=".8"/>'
            f'<rect class="grow" style="animation-delay:{delay:.2f}s" x="{x:.1f}" y="{y:.1f}" '
            f'width="{max(2.0, w * frac):.1f}" height="7" rx="1.5" fill="{color}"/>')


class AnimeTheme(TcgCardTheme):
    id = "anime"
    name = "Anime Hero"
    group = "games"
    description = ("Janela de status de caçador, no estilo dos animes de subir de nível: janelas holográficas azuis, "
                   "portal dimensional, sombras saindo da foto e rank de caçador de E a S. "
                   "layout=full traz habilidades, missão diária e portais (top 10).")
    layouts = ("compact", "full")
    width = 800
    height = 440
    full_height = 830

    # ------------------------------------------------------------------ pieces

    def _player(self, stats: UserStats, opts: RenderOptions, tx: dict, x: float, y: float, w: float, h: float) -> str:
        lang = opts.lang
        out = [_window(x, y, w, h, tx["player"], lang)]
        cx, cy, rx, ry = x + w / 2, y + 150, 92, 108
        ax, ay, asz = cx - 108, cy - ry, 216
        out.append(_shadow_defs()
                   + f'<clipPath id="av"><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"/></clipPath>'
                   + f'<clipPath id="pw"><rect x="{x + 2}" y="{y + 36}" width="{w - 4}" height="{h - 38}"/></clipPath>'
                   + '<g clip-path="url(#pw)" opacity=".85">' + _shadows(ax, ay, asz, "back") + "</g>"
                   + f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#05020C"/>')
        if opts.show("avatar") and stats.avatar_b64:
            out.append(f'<image href="{esc(stats.avatar_b64)}" x="{cx - rx}" y="{cy - ry}" width="{2 * rx}" height="{2 * ry}" '
                       'clip-path="url(#av)" preserveAspectRatio="xMidYMid slice"/>')
        else:
            out.append(f'<g clip-path="url(#av)">{_hero(cx - ry, cy - ry, 2 * ry)}</g>')
        out.append(
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#sink)"/>'
            f'<g clip-path="url(#av)">{_shadows(ax, ay, asz, "inner")}</g>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{SYS_LT}" stroke-width="2" filter="url(#nglow)"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx + 6}" ry="{ry + 6}" fill="none" stroke="{VIOLET}" stroke-opacity=".55" '
            'stroke-dasharray="3 6"/>'
            + '<g clip-path="url(#pw)">' + _shadows(ax, ay, asz, "front") + "</g>"
            + _rank_badge(stats, lang, x + 40, y + 66)
        )
        handle = f"@{stats.username}"
        out.append(f'<text x="{cx}" y="{y + h - 40}" text-anchor="middle" class="s ink" font-size="15" font-weight="800">'
                   f'{esc(_fit(handle, w - 30, 15))}</text>')
        sub = stats.location or stats.company or ""
        if sub:
            out.append(f'<text x="{cx}" y="{y + h - 20}" text-anchor="middle" class="s dim" font-size="11.5">'
                       f'{esc(_fit(sub, w - 30, 11.5))}</text>')
        return "".join(out)

    def _status(self, stats: UserStats, opts: RenderOptions, tx: dict, x: float, y: float, w: float, h: float,
                 skills_line: bool) -> str:
        lang = opts.lang
        x0, x1 = x + 22, x + w - 22
        out = [_window(x, y, w, h, tx["status"], lang, notice=True)]
        level = level_info(stats)[0]
        # level block
        out.append(f'<text x="{x0 + 46}" y="{y + 60}" text-anchor="middle" class="s dim" font-size="10.5" font-weight="800"'
                   f'{_ls(lang, 1.5)}>{esc(_fit(tx["level"], 90, 10.5))}</text>'
                   f'<text x="{x0 + 46}" y="{y + 112}" text-anchor="middle" class="s ink" font-size="54" font-weight="800" '
                   f'filter="url(#nglow)">{level}</text>')
        job = pick(TCG_TEXT, lang)["types"][archetype(stats)]
        title = opts.custom_title or (tx["title_fmt"].format(lang=stats.languages[0].name) if stats.languages else tx["no_title"])
        lx = x0 + 112
        for i, (label, value) in enumerate(((tx["name"], stats.display_name), (tx["job"], job), (tx["title_l"], title))):
            ry = y + 64 + i * 24
            out.append(f'<text x="{lx}" y="{ry}" class="s dim" font-size="11" font-weight="800"{_ls(lang, 1)}>'
                       f'{esc(_fit(label, 80, 11))}:</text>'
                       f'<text x="{lx + 88}" y="{ry}" class="s ink" font-size="13.5" font-weight="700">'
                       f'{esc(_fit(value, x1 - lx - 92, 13.5))}</text>')
        out.append(f'<line x1="{x0}" y1="{y + 132}" x2="{x1}" y2="{y + 132}" stroke="{SYS}" stroke-opacity=".35"/>')
        # HP / MP
        half = (x1 - x0 - 24) / 2
        for i, (label, key, value, ref, color) in enumerate((("HP", "commits", stats.total_commits, 5000, "#F87171"),
                                                              ("MP", "activity", stats.contributions_last_year, 1500, SYS))):
            bx = x0 + i * (half + 24)
            if not opts.show(key):
                continue
            out.append(f'<text x="{bx}" y="{y + 160}" class="s" font-size="13" font-weight="900" fill="{color}">{label}</text>'
                       f'<text x="{bx + half}" y="{y + 160}" text-anchor="end" class="s ink" font-size="13" font-weight="700">'
                       f'{fmt_int(value)}</text>'
                       + _bar(bx, y + 168, half, log_score(value, ref), color, 0.2 * i))
        out.append(f'<line x1="{x0}" y1="{y + 192}" x2="{x1}" y2="{y + 192}" stroke="{SYS}" stroke-opacity=".35"/>')
        # attributes, two columns
        items = [(k, get(stats)) for k, get, opt in STATS if opts.show(opt)]
        colw = (x1 - x0) / 2
        for i, (key, value) in enumerate(items):
            col, row = i % 2, i // 2
            sx, sy = x0 + col * colw, y + 218 + row * 34
            label = _fit(tx["stats"][key], colw - 70, 12.5)
            out.append(f'<g class="pop" style="animation-delay:{0.05 * i:.2f}s">'
                       f'<text x="{sx}" y="{sy}" class="s ink" font-size="12.5" font-weight="800"{_ls(lang, 1)}>{esc(label)}:</text>'
                       f'<text x="{sx + colw - 18}" y="{sy}" text-anchor="end" class="s" font-size="15" font-weight="800" '
                       f'fill="{SYS_LT}">{esc(fmt_compact(value))}</text>'
                       f'<text x="{sx}" y="{sy + 13}" class="s dim" font-size="9.5">{esc(_fit(tx["hints"][key], colw - 30, 9.5))}</text></g>')
        if skills_line:
            sy = y + h - 30
            out.append(f'<line x1="{x0}" y1="{sy - 22}" x2="{x1}" y2="{sy - 22}" stroke="{SYS}" stroke-opacity=".35"/>')
            if opts.show("languages") and stats.languages:
                label = _fit(tx["skills"], 120, 11)
                out.append(f'<text x="{x0}" y="{sy}" class="s sys" font-size="11" font-weight="800"{_ls(lang, 1.2)}>{esc(label)}</text>')
                cx = x0 + _text_px(label, 11) * (1 if lang in NO_SPACING else 1.12) + 14
                for lng in stats.languages[:3]:
                    chip = f"{fit_units(lng.name, 14)} Lv.{max(1, round(lng.percentage))}"
                    cw = _text_px(chip, 11.5) + 18
                    if cx + cw > x1:
                        break
                    out.append(f'<rect x="{cx:.1f}" y="{sy - 14}" width="{cw:.1f}" height="20" rx="2" fill="{SYS}" fill-opacity=".1" '
                               f'stroke="{SYS}" stroke-opacity=".6"/>'
                               f'<text x="{cx + 9:.1f}" y="{sy + 1}" class="s ink" font-size="11.5" font-weight="700">{esc(chip)}</text>')
                    cx += cw + 8
        return "".join(out)

    def _skills(self, stats: UserStats, opts: RenderOptions, tx: dict, x: float, y: float, w: float, h: float) -> str:
        lang = opts.lang
        out = [_window(x, y, w, h, tx["skills"], lang)]
        x0, x1 = x + 20, x + w - 20
        if not opts.show("languages") or not stats.languages:
            msg = tx["hidden"] if not opts.show("languages") else tx["no_skills"]
            out.append(f'<text x="{x + w / 2}" y="{y + h / 2 + 10}" text-anchor="middle" class="s dim" font-size="13" '
                       f'font-style="italic">{esc(msg)}</text>')
            return "".join(out)
        for i, lng in enumerate(stats.languages[:5]):
            ry = y + 58 + i * 31
            kind = tx["active"] if lng.percentage >= 25 else tx["passive"]
            kw = _text_px(kind, 9) + 14
            out.append(f'<rect x="{x0}" y="{ry - 12}" width="{kw:.1f}" height="16" rx="2" fill="none" stroke="{VIOLET if lng.percentage >= 25 else SYS}" '
                       'stroke-opacity=".8"/>'
                       f'<text x="{x0 + kw / 2:.1f}" y="{ry}" text-anchor="middle" class="s" font-size="9" font-weight="800" '
                       f'fill="{"#D8B4FE" if lng.percentage >= 25 else SYS_LT}">{esc(kind)}</text>'
                       f'<text x="{x0 + kw + 10:.1f}" y="{ry + 1}" class="s ink" font-size="13.5" font-weight="700">'
                       f'{esc(_fit(lng.name, x1 - x0 - kw - 80, 13.5))}</text>'
                       f'<text x="{x1}" y="{ry + 1}" text-anchor="end" class="s" font-size="13" font-weight="800" fill="{SYS_LT}">'
                       f'Lv.{max(1, round(lng.percentage))}</text>'
                       + _bar(x0, ry + 7, x1 - x0, lng.percentage / 100, esc(lng.color), 0.1 * i).replace('height="7"', 'height="4"'))
        return "".join(out)

    def _quest(self, stats: UserStats, opts: RenderOptions, tx: dict, x: float, y: float, w: float, h: float) -> str:
        lang = opts.lang
        out = [_window(x, y, w, h, tx["quest"], lang, notice=True)]
        x0, x1 = x + 20, x + w - 20
        out.append(f'<text x="{x + w / 2}" y="{y + 52}" text-anchor="middle" class="s" font-size="12" font-style="italic" '
                   f'fill="{SYS_LT}">{esc(_fit(tx["quest_sub"], w - 40, 12))}</text>')
        shown = [(label, get(stats), target) for label, (get, target, opt) in zip(tx["goals"], GOALS) if opts.show(opt)]
        done_all = bool(shown)
        for i, (label, value, target) in enumerate(shown):
            ry = y + 82 + i * 26
            done = value >= target
            done_all &= done
            mark = (f'<rect x="{x0}" y="{ry - 11}" width="13" height="13" rx="2" fill="{SYS if done else "none"}" '
                    f'stroke="{SYS}" stroke-width="1.3"/>'
                    + (f'<path d="M{x0 + 3},{ry - 4.5} l3,3 l5,-6" fill="none" stroke="{WIN}" stroke-width="2"/>' if done else ""))
            prog = f"{fmt_compact(value)}/{fmt_compact(target)}"
            out.append(mark
                       + f'<text x="{x0 + 22}" y="{ry}" class="s ink" font-size="12.5">{esc(_fit(label, x1 - x0 - 110, 12.5))}</text>'
                       f'<text x="{x1}" y="{ry}" text-anchor="end" class="s" font-size="12.5" font-weight="800" '
                       f'fill="{SYS_LT if done else DIM}">[{esc(prog)}]</text>')
        status = tx["done"] if done_all else tx["ongoing"]
        sw = _text_px(status, 11) * (1 if lang in NO_SPACING else 1.15) + 26
        sy = y + h - 30
        out.append(f'<text x="{x0}" y="{sy + 4}" class="s dim" font-size="11">{esc(_fit(tx["reward"], w - sw - 60, 11))}</text>'
                   f'<rect x="{x1 - sw:.1f}" y="{sy - 12}" width="{sw:.1f}" height="22" rx="2" fill="{SYS if done_all else "none"}" '
                   f'fill-opacity=".2" stroke="{SYS}" filter="url(#nglow)"/>'
                   f'<text x="{x1 - sw / 2:.1f}" y="{sy + 3.5}" text-anchor="middle" class="s ink" font-size="11" font-weight="800"'
                   f'{_ls(lang, 1.2)}>{esc(status)}</text>')
        return "".join(out)

    def _gates(self, stats: UserStats, opts: RenderOptions, tx: dict, x: float, y: float, w: float, h: float) -> str:
        lang = opts.lang
        repos = stats.top_repos[:10] if opts.show("top_repos") else []
        out = [_window(x, y, w, h, tx["gates"].format(n=len(repos) or 10), lang)]
        if not repos:
            msg = tx["hidden"] if not opts.show("top_repos") else tx["no_gates"]
            out.append(f'<text x="{x + w / 2}" y="{y + h / 2 + 10}" text-anchor="middle" class="s dim" font-size="13" '
                       f'font-style="italic">{esc(msg)}</text>')
            return "".join(out)
        gap = 18
        cw = (w - 40 - gap) / 2
        for i, repo in enumerate(repos):
            col, row = i // 5, i % 5
            gx, gy = x + 20 + col * (cw + gap), y + 40 + row * 30
            letter = _gate_rank(repo.stars)
            light, glow = RANK_COLORS[letter]
            out.append(
                f'<g class="pop" style="animation-delay:{0.2 + 0.04 * i:.2f}s">'
                f'<rect x="{gx:.1f}" y="{gy}" width="{cw:.1f}" height="25" rx="2" fill="{SYS}" fill-opacity=".05" '
                f'stroke="{SYS}" stroke-opacity=".3"/>'
                f'<ellipse cx="{gx + 16:.1f}" cy="{gy + 12.5}" rx="9" ry="11" fill="none" stroke="{glow}" stroke-width="2" filter="url(#nglow)"/>'
                f'<text x="{gx + 16:.1f}" y="{gy + 17}" text-anchor="middle" class="s" font-size="12" font-weight="900" fill="{light}">{letter}</text>'
                f'<text x="{gx + 34:.1f}" y="{gy + 17}" class="s ink" font-size="12.5" font-weight="700">{esc(_fit(repo.name, cw - 170, 12.5))}</text>'
                f'<text x="{gx + cw - 64:.1f}" y="{gy + 17}" text-anchor="end" class="s dim" font-size="10.5">'
                f'{esc(_fit(repo.primary_language or tx["unknown"], 80, 10.5))}</text>'
                f'<text x="{gx + cw - 8:.1f}" y="{gy + 17}" text-anchor="end" class="s" font-size="12" font-weight="800" '
                f'fill="#FDE68A">★ {esc(fmt_compact(repo.stars))}</text></g>'
            )
        return "".join(out)

    # ------------------------------------------------------------------ layouts

    def _doc(self, stats: UserStats, tx: dict, w: int, h: int, body: str) -> str:
        rank = hunter_rank(stats)
        return svg_document(w, h, body, style=STYLE, title=tx["title"].format(user=stats.username),
                            desc=tx["desc"].format(rank=rank, level=level_info(stats)[0], commits=stats.total_commits,
                                                   stars=stats.total_stars, followers=stats.followers))

    def _render_compact(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        w, h = self.width, self.height
        body = (_defs() + _backdrop(w, h) + self._player(stats, opts, tx, 24, 24, 236, h - 48)
                + self._status(stats, opts, tx, 276, 24, w - 300, h - 48, skills_line=True))
        return self._doc(stats, tx, w, h, body)

    def _render_full(self, stats: UserStats, opts: RenderOptions, tx: dict) -> str:
        w, h = self.width, self.full_height
        body = (_defs() + _backdrop(w, h) + self._player(stats, opts, tx, 24, 24, 236, 352)
                + self._status(stats, opts, tx, 276, 24, w - 300, 352, skills_line=False)
                + self._skills(stats, opts, tx, 24, 392, 368, 206)
                + self._quest(stats, opts, tx, 408, 392, w - 432, 206)
                + self._gates(stats, opts, tx, 24, 614, w - 48, 192))
        return self._doc(stats, tx, w, h, body)

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        if opts.layout == "full":
            return self._render_full(stats, opts, tx)
        return self._render_compact(stats, opts, tx)

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        w, h = self.width, 200
        body = (_defs() + _backdrop(w, h) + _window(60, 40, w - 120, 120, "SYSTEM", opts.lang, notice=True)
                + f'<text x="{w / 2}" y="104" text-anchor="middle" class="s ink" font-size="22" font-weight="800">'
                f'{esc(fit_units(title, 40))}</text>'
                + f'<text x="{w / 2}" y="132" text-anchor="middle" class="s" font-size="13" fill="{SYS_LT}">{esc(_fit(detail, w - 160, 13))}</text>')
        return svg_document(w, h, body, style=STYLE, title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        w, h = 540, 64
        text = tx["visitor"].format(label=fit_units(label, 30))
        body = (_defs()
                + f'<rect x="3" y="3" width="{w - 6}" height="{h - 6}" rx="3" fill="{WIN}" stroke="{SYS}" stroke-width="1.5" '
                'filter="url(#nglow)"/>'
                + f'<text x="{w / 2}" y="38" text-anchor="middle" class="s ink" font-size="15" font-weight="700">{esc(_fit(text, w - 40, 15))}</text>')
        return svg_document(w, h, body, style=STYLE, title=text)
