"""Contribution mini-games: one per theme, all drawn over the contribution calendar.

Every game is pure SVG + CSS keyframes (safe inside a README image) and loops forever:

- matrix_8bit / arcade -> Snake (see snake.py)
- neon_sunset          -> Night Drive: a neon car cruises lane by lane, picking up every day
- rpg                  -> Treasure Hunt: a hero walks the dungeon collecting gold and gems
- scifi_hud            -> Defuse Protocol: a plastic-explosive charge; a scanner sweeps the columns, defusing
                           every armed day while the detonator's clock counts down
- tcg_card             -> Memory Duel: face-down cards flip in a wave, revealing the year
- football_manager     -> Dribble Challenge: a ball runs across a chalk pitch through every active day, then GOAL!
- fluent               -> Minesweeper: a click reveals the board in a flood
- material             -> Breakout: paddle and ball clear the board column by column
- minimal              -> Timeline: the calendar is revealed column by column behind a progress line
- kawaii_pink          -> Bow Hunt: a magic wand unwraps the board, revealing bows, hearts and stars

With prefers-reduced-motion every game rests on a readable, fully revealed board.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from ..i18n import fit, pick, text_units, weekday_name
from ..models import UserStats
from .base import fit_name, name_of, name_width  # never cut the owner's name or login
from .base import MONO, RenderOptions, esc, fmt_int, svg_document
from .snake import SnakePalette, _grid, hud, legend, palette_for, plan_path, render_snake

W = 800
MARGIN = 34
MAX_STEP = 26
FADE = ".fx{transform-box:fill-box;transform-origin:center}"

# Per game: name (header + studio label), right (header counter, None = HUD "contributions"),
# first (first item of the footer) and empty (message when there is nothing to play).
# Shared HUD strings (streak, Less/More...) live in snake.TEXT.
TEXT: dict[str, dict[str, object]] = {
    "en": {
        "neon_sunset": {"name": "Night Drive", "right": None, "first": "{n} pickups",
                        "empty": "Empty streets tonight. Push some commits!"},
        "rpg": {"name": "Treasure Hunt", "right": "{n} gold · {w} weeks", "first": "{n} chests",
                "empty": "The dungeon is empty. Go on a quest (push commits)!"},
        "scifi_hud": {"name": "Defuse Protocol", "right": "{n} charges · {w} weeks", "first": "{n} active days defused",
                      "empty": "Site secure. Nothing to defuse."},
        "tcg_card": {"name": "Memory Duel", "right": None, "first": "{n} cards revealed",
                     "empty": "No cards in the deck yet."},
        "anime": {"name": "Gate Raid", "right": None, "first": "{n} gates cleared", "empty": "No gates opened yet."},
        "football_manager": {"name": "Dribble Challenge", "right": "{n} touches · {w} weeks", "first": "{n} active days",
                             "empty": "Kick-off pending. Push some commits!"},
        "fluent": {"name": "Minesweeper", "right": None, "first": "{n} active days", "empty": "Nothing to sweep yet."},
        "material": {"name": "Breakout", "right": None, "first": "{n} bricks", "empty": "No bricks to break yet."},
        "minimal": {"name": "Timeline", "right": None, "first": "{n} active days", "empty": "No contributions yet."},
        "kawaii_pink": {"name": "Bow Hunt", "right": None, "first": "{n} stickers found",
                        "empty": "No stickers yet. Push some commits!"},
        "goal": "GOAL!",
        "svg_title": "{game} over @{user}'s contributions",
        "desc": "{game}: {n} contributions, {a} active days",
    },
    "pt": {
        "neon_sunset": {"name": "Corrida Noturna", "right": None, "first": "{n} coletados",
                        "empty": "Ruas vazias esta noite. Manda uns commits!"},
        "rpg": {"name": "Caça ao Tesouro", "right": "{n} moedas de ouro · {w} semanas", "first": "{n} baús",
                "empty": "A masmorra está vazia. Parta em missão (faça commits)!"},
        "scifi_hud": {"name": "Protocolo de Desarme", "right": "{n} cargas · {w} semanas", "first": "{n} dias ativos desarmados",
                      "empty": "Área segura. Nada para desarmar."},
        "tcg_card": {"name": "Duelo da Memória", "right": None, "first": "{n} cartas reveladas",
                     "empty": "Ainda não há cartas no baralho."},
        "anime": {"name": "Invasão de Portal", "right": None, "first": "{n} portais limpos", "empty": "Nenhum portal aberto ainda."},
        "football_manager": {"name": "Desafio de Drible", "right": "{n} toques · {w} semanas", "first": "{n} dias ativos",
                             "empty": "Aguardando o pontapé inicial. Manda uns commits!"},
        "fluent": {"name": "Campo Minado", "right": None, "first": "{n} dias ativos",
                   "empty": "Nenhuma casa para abrir ainda."},
        "material": {"name": "Quebra-Blocos", "right": None, "first": "{n} blocos",
                     "empty": "Nenhum bloco para quebrar ainda."},
        "minimal": {"name": "Linha do Tempo", "right": None, "first": "{n} dias ativos", "empty": "Nenhuma contribuição ainda."},
        "kawaii_pink": {"name": "Caça aos Laços", "right": None, "first": "{n} adesivos encontrados",
                        "empty": "Nenhum adesivo ainda. Manda uns commits!"},
        "goal": "GOL!",
        "svg_title": "{game} nas contribuições de @{user}",
        "desc": "{game}: {n} contribuições, {a} dias ativos",
    },
    "de": {
        "neon_sunset": {"name": "Nachtfahrt", "right": None, "first": "{n} eingesammelt",
                        "empty": "Leere Straßen heute Nacht. Pushe ein paar Commits!"},
        "rpg": {"name": "Schatzsuche", "right": "{n} Gold · {w} Wochen", "first": "{n} Truhen",
                "empty": "Der Dungeon ist leer. Auf zur Quest (pushe Commits)!"},
        "scifi_hud": {"name": "Entschärfungsprotokoll", "right": "{n} Ladungen · {w} Wochen", "first": "{n} aktive Tage entschärft",
                      "empty": "Gebiet sicher. Nichts zu entschärfen."},
        "tcg_card": {"name": "Memory-Duell", "right": None, "first": "{n} Karten aufgedeckt",
                     "empty": "Noch keine Karten im Deck."},
        "anime": {"name": "Torangriff", "right": None, "first": "{n} Tore geräumt", "empty": "Noch keine Tore geöffnet."},
        "football_manager": {"name": "Dribbel-Challenge", "right": "{n} Ballkontakte · {w} Wochen", "first": "{n} aktive Tage",
                             "empty": "Anstoß steht noch aus. Pushe ein paar Commits!"},
        "fluent": {"name": "Minesweeper", "right": None, "first": "{n} aktive Tage", "empty": "Noch nichts zu räumen."},
        "material": {"name": "Breakout", "right": None, "first": "{n} Steine",
                     "empty": "Noch keine Steine zum Zerschlagen."},
        "minimal": {"name": "Zeitleiste", "right": None, "first": "{n} aktive Tage", "empty": "Noch keine Beiträge."},
        "kawaii_pink": {"name": "Schleifenjagd", "right": None, "first": "{n} Sticker gefunden",
                        "empty": "Noch keine Sticker. Pushe ein paar Commits!"},
        "goal": "TOR!",
        "svg_title": "{game} mit den Beiträgen von @{user}",
        "desc": "{game}: {n} Beiträge, {a} aktive Tage",
    },
    "hi": {
        "neon_sunset": {"name": "नाइट ड्राइव", "right": None, "first": "{n} पिकअप",
                        "empty": "आज रात सड़कें सूनी हैं। कुछ कमिट पुश करें!"},
        "rpg": {"name": "ख़ज़ाने की खोज", "right": "{n} सोने के सिक्के · {w} सप्ताह", "first": "{n} संदूक",
                "empty": "तहख़ाना ख़ाली है। क्वेस्ट पर निकलें (कमिट पुश करें)!"},
        "scifi_hud": {"name": "निष्क्रियकरण प्रोटोकॉल", "right": "{n} चार्ज · {w} सप्ताह", "first": "{n} सक्रिय दिन निष्क्रिय",
                      "empty": "क्षेत्र सुरक्षित है। निष्क्रिय करने को कुछ नहीं।"},
        "tcg_card": {"name": "मेमोरी डुएल", "right": None, "first": "{n} कार्ड खुले",
                     "empty": "डेक में अभी कोई कार्ड नहीं।"},
        "anime": {"name": "द्वार हमला", "right": None, "first": "{n} द्वार साफ़", "empty": "अभी कोई द्वार नहीं खुला।"},
        "football_manager": {"name": "ड्रिबल चुनौती", "right": "{n} टच · {w} सप्ताह", "first": "{n} सक्रिय दिन",
                             "empty": "किक-ऑफ़ बाकी है। कुछ कमिट पुश करें!"},
        "fluent": {"name": "माइनस्वीपर", "right": None, "first": "{n} सक्रिय दिन",
                   "empty": "अभी साफ़ करने को कुछ नहीं।"},
        "material": {"name": "ब्रेकआउट", "right": None, "first": "{n} ईंटें",
                     "empty": "अभी तोड़ने को कोई ईंट नहीं।"},
        "minimal": {"name": "टाइमलाइन", "right": None, "first": "{n} सक्रिय दिन", "empty": "अभी कोई योगदान नहीं।"},
        "kawaii_pink": {"name": "रिबन की खोज", "right": None, "first": "{n} स्टिकर मिले",
                        "empty": "अभी कोई स्टिकर नहीं। कुछ कमिट पुश करें!"},
        "goal": "गोल!",
        "svg_title": "@{user} के योगदान पर {game}",
        "desc": "{game}: {n} योगदान, {a} सक्रिय दिन",
    },
    "zh": {
        "neon_sunset": {"name": "午夜飞驰", "right": None, "first": "拾取 {n} 个",
                        "empty": "今夜街道空无一人，快去推送提交吧！"},
        "rpg": {"name": "寻宝之旅", "right": "{n} 金币 · {w} 周", "first": "{n} 个宝箱",
                "empty": "地牢空空如也，出发做任务（推送提交）吧！"},
        "scifi_hud": {"name": "拆除协议", "right": "{n} 个装置 · {w} 周", "first": "已拆除 {n} 个活跃日",
                      "empty": "区域安全，无需拆除。"},
        "tcg_card": {"name": "记忆对决", "right": None, "first": "翻开 {n} 张牌", "empty": "牌组里还没有卡牌。"},
        "anime": {"name": "传送门突袭", "right": None, "first": "清理 {n} 个传送门", "empty": "还没有开启传送门。"},
        "football_manager": {"name": "盘带挑战", "right": "{n} 次触球 · {w} 周", "first": "{n} 个活跃日",
                             "empty": "等待开球，快去推送提交吧！"},
        "fluent": {"name": "扫雷", "right": None, "first": "{n} 个活跃日", "empty": "还没有可扫的格子。"},
        "material": {"name": "打砖块", "right": None, "first": "{n} 块砖", "empty": "还没有可打的砖块。"},
        "minimal": {"name": "时间线", "right": None, "first": "{n} 个活跃日", "empty": "还没有贡献。"},
        "kawaii_pink": {"name": "寻找蝴蝶结", "right": None, "first": "找到 {n} 张贴纸",
                        "empty": "还没有贴纸，快去推送提交吧！"},
        "goal": "进球！",
        "svg_title": "@{user} 的贡献 · {game}",
        "desc": "{game}：{n} 次贡献，{a} 个活跃日",
    },
    "ja": {
        "neon_sunset": {"name": "ナイトドライブ", "right": None, "first": "{n} 個ゲット",
                        "empty": "今夜の街は空っぽ。コミットをプッシュしよう！"},
        "rpg": {"name": "トレジャーハント", "right": "{n} ゴールド · {w} 週", "first": "宝箱 {n} 個",
                "empty": "ダンジョンは空っぽ。クエストに出よう（コミットをプッシュ）！"},
        "scifi_hud": {"name": "解除プロトコル", "right": "装置 {n} · {w} 週", "first": "活動日 {n} を解除",
                      "empty": "エリア安全。解除対象なし。"},
        "tcg_card": {"name": "神経衰弱デュエル", "right": None, "first": "{n} 枚オープン",
                     "empty": "デッキにまだカードがない。"},
        "anime": {"name": "ゲート攻略", "right": None, "first": "{n} ゲート攻略", "empty": "まだゲートは開いていない。"},
        "football_manager": {"name": "ドリブルチャレンジ", "right": "{n} タッチ · {w} 週", "first": "活動日 {n} 日",
                             "empty": "キックオフ待ち。コミットをプッシュしよう！"},
        "fluent": {"name": "マインスイーパ", "right": None, "first": "活動日 {n} 日", "empty": "まだ開けるマスがない。"},
        "material": {"name": "ブロック崩し", "right": None, "first": "ブロック {n} 個", "empty": "まだ崩すブロックがない。"},
        "minimal": {"name": "タイムライン", "right": None, "first": "活動日 {n} 日", "empty": "まだコントリビューションがありません。"},
        "kawaii_pink": {"name": "リボンさがし", "right": None, "first": "シール {n} 枚ゲット",
                        "empty": "まだシールがないよ。コミットをプッシュしよう！"},
        "goal": "ゴール！",
        "svg_title": "@{user} のコントリビューションで{game}",
        "desc": "{game}：{n} 件の貢献、活動日 {a} 日",
    },
}


@dataclass
class Copy:
    """Every string one game draws, already in the request language."""
    name: str
    title: str
    right: str
    footer: str
    empty: str
    svg_title: str
    desc: str
    goal: str
    lang: str


def _copy(stats: UserStats, theme_id: str, opts: RenderOptions, first_n: int, right_n: int, active_n: int) -> Copy:
    tx = pick(TEXT, opts.lang)
    hx = hud(opts.lang)
    game = tx[theme_id]
    weeks = len(stats.calendar) // 7
    right = (game["right"] or hx["contributions"]).format(n=fmt_int(right_n), w=weeks)
    streak = hx["streak"].format(best=stats.longest_streak_days, cur=stats.streak_days)
    return Copy(
        name=game["name"],
        title=opts.custom_title or game["name"],
        right=right,
        footer=f'{game["first"].format(n=first_n)} · {streak}',
        empty=game["empty"],
        svg_title=tx["svg_title"].format(game=game["name"], user=stats.username),
        desc=tx["desc"].format(game=game["name"], n=fmt_int(right_n), a=active_n),
        goal=tx["goal"],
        lang=opts.lang,
    )


@dataclass
class Board:
    stats: UserStats
    pal: SnakePalette
    cells: list[tuple[int, int, int]]
    columns: int
    step: float
    gap: float
    cell: float
    x0: float
    y0: float
    grid_h: float
    level_of: dict[tuple[int, int], int]
    total: int

    def x(self, col: float) -> float:
        return round(self.x0 + col * self.step, 2)

    def y(self, row: float) -> float:
        return round(self.y0 + row * self.step, 2)

    @property
    def active(self) -> list[tuple[int, int]]:
        return list(self.level_of)

    def color(self, key: tuple[int, int]) -> str:
        level = self.level_of.get(key)
        return self.pal.empty if level is None else self.pal.levels[level]


def _board(stats: UserStats, theme_id: str, opts: RenderOptions, lead_cells: float = 2) -> Board:
    pal = palette_for(theme_id, opts.mode)
    cells, columns = _grid(stats)
    step = round(min(MAX_STEP, (W - 2 * MARGIN) / (max(1, columns) + lead_cells)), 2)
    gap = max(2, round(step * 0.2))
    cell = round(step - gap, 2)
    grid_w = max(1, columns) * step - gap
    x0 = (W - grid_w + lead_cells * step) / 2
    active = [c for c in cells if c[2] > 0]
    peak = max((c[2] for c in active), default=1)
    level_of = {(c, r): min(3, int(4 * n / (peak + 1))) for c, r, n in active}
    return Board(stats, pal, cells, columns, step, gap, cell, x0, 66, 7 * step - gap, level_of,
                 sum(n for _, _, n in cells))


def _frame(b: Board, h: float, cp: Copy, lang: str, legend_on: bool = True, extra_bg: str = "") -> list[str]:
    pal = b.pal
    title = fit(cp.title.upper(), 22)
    right = fit(cp.right, 40)
    # the username gets what is left between the title (15px bold) and the counter (12px)
    user = b.stats.username
    head = fit_name(f"{title} // @{user}", W - 2 * MARGIN - text_units(right) * 6.8 - 24, 15, bold=True)
    out = [
        f'<rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="14" fill="{pal.bg}" stroke="{pal.border}" stroke-width="2"/>',
        extra_bg,
        f'<g font-family="{esc(pal.font)}">',
        f'<text x="{MARGIN}" y="34"{head} font-weight="700" fill="{pal.text}">{esc(title)} '
        f'<tspan fill="{pal.sub}" font-weight="400">// @{esc(user)}</tspan></text>'
        f'<text x="{W - MARGIN}" y="34" text-anchor="end" font-size="12" fill="{pal.sub}">{esc(right)}</text>',
    ]
    fy = h - 20
    out.append(f'<text x="{MARGIN}" y="{fy}" font-size="11" fill="{pal.sub}">{esc(fit(cp.footer, 92 if legend_on else 110))}</text>')
    if legend_on:
        out.append(legend(W - MARGIN - 5 * 15 - 30, fy, pal, hud(lang)))
    out.append("</g>")
    return out


def _empty(b: Board, h: float, parts: list[str], cp: Copy) -> str:
    message = cp.empty
    unit = 8.6 if b.pal.font == MONO else 7.6  # 14px glyph advance per text unit
    tw = text_units(message) * unit * (1.12 if cp.lang == "hi" else 1) + 32  # Devanagari runs a bit wider
    parts.append(f'<rect x="{W / 2 - tw / 2:g}" y="{b.y0 + b.grid_h / 2 - 20:g}" width="{tw:g}" height="30" rx="8" '
                 f'fill="{b.pal.bg}" fill-opacity=".92" stroke="{b.pal.border}" stroke-opacity=".6"/>')
    parts.append(f'<text x="{W / 2}" y="{b.y0 + b.grid_h / 2}" text-anchor="middle" font-family="{esc(b.pal.font)}" '
                 f'font-size="14" fill="{b.pal.sub}">{esc(message)}</text>')
    return svg_document(W, round(h), "".join(parts), style="", title=cp.svg_title, desc=cp.desc)


def _vanish(times: dict[tuple[int, int], float], prefix: str, duration: float) -> tuple[dict[tuple[int, int], str], str]:
    """Group cells by the % of the loop at which they disappear; one keyframe per group."""
    groups: dict[float, str] = {}
    cls_of = {}
    for key, pct in times.items():
        p = round(min(99.0, pct), 1)
        cls_of[key] = groups.setdefault(p, f"{prefix}{len(groups)}")
    css = "".join(
        f".{cls}{{animation:{cls} {duration:.2f}s linear infinite}}"
        f"@keyframes {cls}{{0%,{p}%{{opacity:1}}{p + 0.4:.1f}%,99.6%{{opacity:0}}100%{{opacity:1}}}}"
        for p, cls in groups.items()
    )
    return cls_of, css


def _appear(times: dict[tuple[int, int], float], prefix: str, duration: float) -> tuple[dict[tuple[int, int], str], str]:
    """Inverse of _vanish for covers that start hidden (opacity 0 attribute) and show until `pct`."""
    groups: dict[float, str] = {}
    cls_of = {}
    for key, pct in times.items():
        p = round(min(99.0, pct), 1)
        cls_of[key] = groups.setdefault(p, f"{prefix}{len(groups)}")
    css = "".join(
        f".{cls}{{animation:{cls} {duration:.2f}s linear infinite both}}"
        f"@keyframes {cls}{{0%,{p}%{{opacity:1}}{p + 0.6:.1f}%,99.6%{{opacity:0}}100%{{opacity:1}}}}"
        for p, cls in groups.items()
    )
    return cls_of, css


def _cells(b: Board, cls_of: dict[tuple[int, int], str] | None = None, shape: str = "rect") -> str:
    out = []
    for c, r, _ in b.cells:
        key = (c, r)
        cls = f' class="{cls_of[key]}"' if cls_of and key in cls_of else ""
        if shape == "coin" and key in b.level_of:
            continue
        out.append(f'<rect{cls} x="{b.x(c)}" y="{b.y(r)}" width="{b.cell}" height="{b.cell}" rx="2" fill="{b.color(key)}"/>')
    return "".join(out)


def _sprite_frames(b: Board, points: list[tuple[int, float, float]], steps: int, name: str, dx: float = 0, dy: float = 0,
                   extra: dict[int, str] | None = None) -> str:
    frames = []
    for t, c, r in points:
        tr = f"translate({b.x(c) + dx:g}px,{b.y(r) + dy:g}px)"
        if extra and t in extra:
            tr += " " + extra[t]
        frames.append(f"{t / steps * 100:.2f}%{{transform:{tr}}}")
    _, c, r = points[-1]
    last = f"translate({b.x(c) + dx:g}px,{b.y(r) + dy:g}px)"
    if extra and points[-1][0] in extra:
        last += " " + extra[points[-1][0]]
    frames.append(f"100%{{transform:{last}}}")
    return f"@keyframes {name}{{{''.join(frames)}}}"


# --------------------------------------------------------------------------- Night Drive (neon_sunset)


def _night_drive(stats: UserStats, opts: RenderOptions) -> str:
    b = _board(stats, "neon_sunset", opts)
    h = b.y0 + b.grid_h + 54
    pal = b.pal
    horizon = (
        '<defs><linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF8C42"/>'
        '<stop offset="1" stop-color="#FF2A85"/></linearGradient></defs>'
        f'<circle cx="{W / 2}" cy="{h - 4}" r="64" fill="url(#sun)" opacity=".13"/>'
        + "".join(f'<line x1="16" y1="{h - 8 - i * 9}" x2="{W - 16}" y2="{h - 8 - i * 9}" stroke="#FF2A85" stroke-opacity=".08"/>'
                  for i in range(4))
    )
    cp = _copy(stats, "neon_sunset", opts, len(b.active), b.total, len(b.active))
    parts = _frame(b, h, cp, opts.lang, extra_bg=horizon)
    if not b.active:
        return _empty(b, h, parts, cp)
    # Serpentine through the rows that have something to pick up.
    rows = sorted({r for _, r in b.active})
    points: list[tuple[int, float, float]] = [(0, -2, rows[0])]
    flips: dict[int, str] = {0: "scaleX(1)"}
    t, col, eaten = 0, -2, {}
    for i, row in enumerate(rows):
        target = b.columns if i % 2 == 0 else -1
        if points[-1][2] != row:
            t += abs(points[-1][2] - row)
            points.append((t, col, row))
            flips[t] = "scaleX(1)" if i % 2 == 0 else "scaleX(-1)"
        direction = 1 if target > col else -1
        for c in range(col + direction, target + direction, direction):
            t += 1
            if (c, row) in b.level_of:
                eaten[(c, row)] = t
        col = target
        points.append((t, col, row))
        flips[t] = "scaleX(1)" if i % 2 == 0 else "scaleX(-1)"
    steps = t + 6
    step_time = max(0.03, min(0.09, 60 / steps))
    duration = steps * step_time
    cls_of, css = _vanish({k: v / steps * 100 for k, v in eaten.items()}, "d", duration)
    parts.append(_cells(b, cls_of))
    half = b.cell / 2
    car = (
        f'<g class="car" transform="translate({b.x(-2) + half:g},{b.y(rows[0]) + half:g})">'
        f'<rect x="{-b.cell * 0.9:.1f}" y="{-b.cell * 0.42:.1f}" width="{b.cell * 1.8:.1f}" height="{b.cell * 0.84:.1f}" rx="{b.cell * 0.3:.1f}" fill="{pal.head}"/>'
        f'<rect x="{-b.cell * 0.15:.1f}" y="{-b.cell * 0.3:.1f}" width="{b.cell * 0.5:.1f}" height="{b.cell * 0.6:.1f}" rx="2" fill="#1A0B2E" opacity=".75"/>'
        f'<rect x="{b.cell * 0.7:.1f}" y="{-b.cell * 0.36:.1f}" width="{b.cell * 0.2:.1f}" height="{b.cell * 0.22:.1f}" fill="#FFF7AE"/>'
        f'<rect x="{b.cell * 0.7:.1f}" y="{b.cell * 0.14:.1f}" width="{b.cell * 0.2:.1f}" height="{b.cell * 0.22:.1f}" fill="#FFF7AE"/>'
        f'<rect x="{-b.cell * 3.2:.1f}" y="{-b.cell * 0.12:.1f}" width="{b.cell * 2.3:.1f}" height="{b.cell * 0.24:.1f}" fill="#FF2A85" opacity=".55"/></g>'
    )
    parts.append(car)
    css += _sprite_frames(b, points, steps, "drive", half, half, flips)
    css += f".car{{animation:drive {duration:.2f}s linear infinite both}}"
    return svg_document(W, round(h), "".join(parts), style=css, title=cp.svg_title, desc=cp.desc)


# --------------------------------------------------------------------------- Treasure Hunt (rpg)


def _rpg_frame(b: Board, h: float, cp: Copy) -> list[str]:
    """Treasure Hunt only: the rpg menu window (blue gradient, silver border, gold corners) with its texts."""
    from .rpg import CREAM, DEFS as RPG_DEFS, _shadow_text, _window

    title = fit(cp.title.upper(), 22)
    right = fit(cp.right, 40)
    user = b.stats.username
    head = fit_name(f"{title} // @{user}", W - 2 * MARGIN - 20 - text_units(right) * 7 - 24, 17, bold=True)
    font = esc(b.pal.font)
    return [
        RPG_DEFS, _window(W, h, scale=0.8),
        f'<g font-family="{font}">',
        f'<text x="{MARGIN + 11.5}" y="{37.5}"{head} font-weight="700" fill="#060A24" fill-opacity=".75">'
        f'{esc(title)} // @{esc(user)}</text>'
        f'<text x="{MARGIN + 10}" y="36"{head} font-weight="700" fill="#FFFFFF">{esc(title)} '
        f'<tspan fill="{CREAM}" font-weight="400">// @{esc(user)}</tspan></text>',
        _shadow_text(W - MARGIN - 10, 36, right, 'text-anchor="end" font-size="13"', CREAM),
        _shadow_text(MARGIN + 10, h - 22, fit(cp.footer, 100), 'font-size="12" font-style="italic"', CREAM),
        "</g>",
    ]


def _treasure_hunt(stats: UserStats, opts: RenderOptions) -> str:
    from dataclasses import replace

    from .rpg import SERIF as RPG_SERIF

    b = _board(stats, "rpg", opts)
    # menu-window palette: navy flagstones on the blue window, white/cream serif text
    b.pal = replace(b.pal, bg="#1B3283", border="#F4F7FF", text="#FFFFFF", sub="#F4ECD2", empty="#13235E",
                    font=RPG_SERIF)
    h = b.y0 + b.grid_h + 58
    gold_total = sum(n for _, _, n in b.cells)
    cp = _copy(stats, "rpg", opts, len(b.active), gold_total, len(b.active))
    parts = _rpg_frame(b, h, cp)
    # stone floor
    parts.append("".join(
        f'<rect x="{b.x(c)}" y="{b.y(r)}" width="{b.cell}" height="{b.cell}" rx="1.5" fill="{b.pal.empty}" '
        f'stroke="#6F80B8" stroke-opacity=".25"/>'
        for c, r, _ in b.cells
    ))
    if not b.active:
        message = cp.empty
        tw = text_units(message) * 7.1 * (1.12 if cp.lang == "hi" else 1) + 36
        cy = b.y0 + b.grid_h / 2
        parts.append(f'<rect x="{W / 2 - tw / 2:g}" y="{cy - 20:g}" width="{tw:g}" height="30" rx="4" fill="#0B1440" '
                     f'fill-opacity=".92" stroke="#C9D3EE" stroke-width="1.2"/>'
                     f'<text x="{W / 2}" y="{cy}" text-anchor="middle" font-family="{esc(b.pal.font)}" font-size="14" '
                     f'font-style="italic" fill="{b.pal.sub}">{esc(message)}</text>')
        return svg_document(W, round(h), "".join(parts), style="", title=cp.svg_title, desc=cp.desc)
    points, eaten = plan_path(set(b.level_of), (-2, 0))
    steps = points[-1][0] + 6
    step_time = max(0.04, min(0.11, 70 / steps))
    duration = steps * step_time
    cls_of, css = _vanish({k: v / steps * 100 for k, v in eaten.items()}, "g", duration)
    loot = ("#C98A4B", "#E3E8F4", "#F2CC55", "#E5484D")  # copper, silver, gold, ruby
    half = b.cell / 2
    items = []
    for (c, r), level in b.level_of.items():
        cx, cy = b.x(c) + half, b.y(r) + half
        if level == 3:  # gem
            s = b.cell * 0.45
            items.append(f'<polygon class="{cls_of[(c, r)]}" points="{cx:g},{cy - s:g} {cx + s:g},{cy:g} {cx:g},{cy + s:g} {cx - s:g},{cy:g}" '
                         f'fill="{loot[3]}" stroke="#FFD1D1" stroke-width="1"/>')
        else:
            items.append(f'<circle class="{cls_of[(c, r)]}" cx="{cx:g}" cy="{cy:g}" r="{b.cell * (0.28 + 0.06 * level):.1f}" '
                         f'fill="{loot[level]}" stroke="#060A24" stroke-opacity=".5"/>')
    parts.append("".join(items))
    s = b.cell
    hero = (
        f'<g class="hero" transform="translate({b.x(-2):g},{b.y(0):g})">'
        f'<rect x="{s * 0.2:.1f}" y="{s * 0.45:.1f}" width="{s * 0.6:.1f}" height="{s * 0.5:.1f}" rx="1" fill="#B23A48"/>'
        f'<circle cx="{s * 0.5:.1f}" cy="{s * 0.3:.1f}" r="{s * 0.24:.1f}" fill="#F1C9A0"/>'
        f'<rect x="{s * 0.24:.1f}" y="{s * 0.04:.1f}" width="{s * 0.52:.1f}" height="{s * 0.16:.1f}" fill="#2E8B74"/>'
        f'<rect x="{s * 0.86:.1f}" y="{s * 0.05:.1f}" width="{s * 0.1:.1f}" height="{s * 0.7:.1f}" fill="#F4F7FF"/>'
        f'<rect x="{s * 0.76:.1f}" y="{s * 0.6:.1f}" width="{s * 0.3:.1f}" height="{s * 0.08:.1f}" fill="#F2CC55"/></g>'
    )
    parts.append(hero)
    css += _sprite_frames(b, points, steps, "walk")
    css += f".hero{{animation:walk {duration:.2f}s linear infinite both}}"
    return svg_document(W, round(h), "".join(parts), style=css, title=cp.svg_title, desc=cp.desc)


# --------------------------------------------------------------------------- Defuse Protocol (scifi_hud)


def _defuse_protocol(stats: UserStats, opts: RenderOptions) -> str:
    """A plastic-explosive charge being defused. The contribution grid is the charge's screen, strapped into
    olive bricks with tape; under it, wired to the bricks, sits the detonator: a keypad punching in the code, a
    red countdown, a blinking LED and the defuse bar. A scanner sweeps the grid column by column, every armed
    day it passes goes dark, and when it reaches the end the clock stops at 00:00 in green and the LED turns
    green. Generic gear, no game's look. Reduced motion rests on the armed, readable board."""
    from .scifi_hud import AMBER, DEFS as TAC_DEFS, EDGE_HI, EDGE_LO, GREEN, _nixie, _screw

    b = _board(stats, "scifi_hud", opts, lead_cells=0.5)
    bottom = b.y0 + b.grid_h
    bx, by, bw, bh = MARGIN - 16, b.y0 - 16, W - 2 * MARGIN + 32, b.grid_h + 32  # the explosive block
    hy = by + bh + 18  # the detonator housing, under the wires
    hh = 66
    h = hy + hh + 36
    tapes = "".join(
        f'<rect x="{x:.1f}" y="{y:g}" width="26" height="11" fill="#22231F" stroke="#0E0F0C" stroke-width=".8"/>'
        f'<path d="M{x + 3:.1f},{y + 3:g} H{x + 23:.1f} M{x + 3:.1f},{y + 7:g} H{x + 23:.1f}" stroke="#3A3B35" stroke-width=".8"/>'
        for x in (bx + bw * .16, bx + bw * .5 - 13, bx + bw * .84 - 26) for y in (by - 3, by + bh - 8))
    seams = "".join(f'<path d="M{bx + bw * k:.1f},{by + 1:g} V{by + 8:g} M{bx + bw * k:.1f},{by + bh - 8:g} V{by + bh - 1:g}" '
                    'stroke="#2C2B18" stroke-width="1.5"/>' for k in (.25, .5, .75))
    wires = "".join(
        f'<path d="M{x0:.1f},{by + bh:g} C{x0:.1f},{by + bh + 12:g} {x1:.1f},{hy - 10:g} {x1:.1f},{hy + 2:g}" fill="none" '
        f'stroke="#0B0B0A" stroke-width="4.6"/>'
        f'<path d="M{x0:.1f},{by + bh:g} C{x0:.1f},{by + bh + 12:g} {x1:.1f},{hy - 10:g} {x1:.1f},{hy + 2:g}" fill="none" '
        f'stroke="{c}" stroke-width="2.8"/>'
        for x0, x1, c in ((bx + 40, MARGIN + 12, "#D93B30"), (bx + 62, MARGIN + 30, "#E8C33A"), (bx + 84, MARGIN + 48, "#2F6FD6"),
                          (bx + bw - 60, W - MARGIN - 30, "#D93B30"), (bx + bw - 38, W - MARGIN - 12, "#2F6FD6")))
    screen = (
        TAC_DEFS
        + f'<rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="14" fill="url(#tmetal)" stroke="{EDGE_LO}" stroke-width="2"/>'
        + f'<rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="14" fill="url(#tbrush)"/>'
        + '<defs><linearGradient id="c4" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6B6A40"/>'
        '<stop offset="1" stop-color="#45442A"/></linearGradient>'
        '<linearGradient id="c4box" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#34383A"/>'
        '<stop offset="1" stop-color="#1D2022"/></linearGradient></defs>'
        + f'<rect x="{bx}" y="{by:g}" width="{bw}" height="{bh:g}" rx="5" fill="url(#c4)" stroke="#1F1E10" stroke-width="2"/>'
        + seams
        + f'<rect x="{bx + 8}" y="{by + 9:g}" width="{bw - 16}" height="{bh - 18:g}" rx="3" fill="#141210" stroke="#1F1E10" stroke-width="1.5"/>'
        + tapes + wires
        + f'<rect x="{bx}" y="{hy:g}" width="{bw}" height="{hh}" rx="7" fill="url(#c4box)" stroke="{EDGE_LO}" stroke-width="2"/>'
        + f'<path d="M{bx + 6},{hy + 2:g} H{bx + bw - 6}" stroke="{EDGE_HI}" stroke-opacity=".8"/>'
        + "".join(_screw(x, y, 2.6) for x, y in ((bx + 7, hy + 7), (bx + bw - 7, hy + 7), (bx + 7, hy + hh - 7), (bx + bw - 7, hy + hh - 7)))
        + "".join(_screw(x, y, 3.2) for x, y in ((14, 14), (W - 14, 14), (14, h - 14), (W - 14, h - 14)))
    )
    cp = _copy(stats, "scifi_hud", opts, len(b.active), b.total, len(b.active))
    parts = _frame(b, h, cp, opts.lang, extra_bg=screen)
    if not b.active:
        parts.append(_cells(b))
        return _empty(b, h, parts, cp)
    cols = sorted({c for c, _ in b.active})
    per_col = 2
    steps = len(cols) * per_col + 8
    duration = max(8.0, min(22.0, steps * 0.14))
    defuse, frames = {}, []
    for i, c in enumerate(cols):
        t = i * per_col + 2
        for key in b.active:
            if key[0] == c:
                defuse[key] = t / steps * 100
        frames.append(f"{t / steps * 100:.2f}%{{transform:translateX({b.x(c) + b.cell / 2:g}px)}}")
    first_x, last_x = b.x(cols[0]) + b.cell / 2, b.x(cols[-1]) + b.cell / 2
    end_pct = (len(cols) * per_col + 2) / steps * 100
    cls_of, css = _vanish(defuse, "d", duration)
    # defused layer under the armed one: active days stay visible as dark embers
    parts.append("".join(f'<rect x="{b.x(c)}" y="{b.y(r)}" width="{b.cell}" height="{b.cell}" rx="1.5" fill="#3B2615"/>'
                         for c, r in b.active))
    parts.append(_cells(b, cls_of))
    css += (f"@keyframes scan{{0%{{transform:translateX({first_x - 30:g}px)}}{''.join(frames)}"
            f"100%{{transform:translateX({last_x:g}px)}}}}"
            f".scan{{animation:scan {duration:.2f}s linear infinite both}}"
            f"@keyframes fill{{0%{{transform:scaleX(0)}}{end_pct:.1f}%,100%{{transform:scaleX(1)}}}}"
            f".fill{{transform-box:fill-box;transform-origin:left;animation:fill {duration:.2f}s linear infinite both}}"
            ".nx{animation:nx 4s steps(1) infinite}@keyframes nx{0%,92%,96%,100%{opacity:1}94%{opacity:.55}}")
    s = b.step
    parts.append(
        f'<g class="scan" transform="translate({last_x:g},0)">'
        f'<rect x="-1" y="{b.y0 - 6:g}" width="2" height="{b.grid_h + 12:g}" fill="{AMBER}" opacity=".85" filter="url(#glow)"/>'
        f'<polygon points="0,{bottom + 4:g} {s * .45:.1f},{bottom + 4 + s * .7:.1f} {-s * .45:.1f},{bottom + 4 + s * .7:.1f}" '
        f'fill="{AMBER}"/></g>'
    )

    # the detonator: keypad, countdown, LEDs, defuse bar and the count of armed days
    kx, ky, kw, kh, kg = bx + 16, hy + 8, 17, 10.5, 2.6
    keys = []
    for i, label in enumerate("123456789*0#"):
        x, y = kx + (i % 3) * (kw + kg), ky + (i // 3) * (kh + kg)
        keys.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{kw}" height="{kh}" rx="2" fill="#2A2E30" stroke="#0B0C0D" stroke-width=".8"/>'
                    f'<rect class="kp" style="animation-delay:{(i * 7 % 12) * .27:.2f}s" x="{x:.1f}" y="{y:.1f}" width="{kw}" '
                    f'height="{kh}" rx="2" fill="{AMBER}" opacity="0"/>'
                    f'<text x="{x + kw / 2:.1f}" y="{y + kh - 2.4:.1f}" text-anchor="middle" font-family="{esc(MONO)}" '
                    f'font-size="8.5" font-weight="700" fill="#D8D0BE">{label}</text>')
    lx, ly, lw, lh = kx + 3 * (kw + kg) + 14, hy + 9, 128, 48
    end_t = duration * end_pct / 100
    n = max(1, round(end_t))
    clock = []
    for i in range(n):  # one reading per second down to 1, then 00:00 in green once defused
        a, z = i * end_pct / n, (i + 1) * end_pct / n
        css += (f".cd{i}{{animation:cd{i} {duration:.2f}s steps(1) infinite}}"
                f"@keyframes cd{i}{{0%{{opacity:{1 if i == 0 else 0}}}{a:.2f}%{{opacity:1}}{z:.2f}%,100%{{opacity:0}}}}")
        clock.append(f'<text class="cd{i}" opacity="{1 if i == 0 else 0}" x="{lx + lw / 2:g}" y="{ly + 34:g}" text-anchor="middle" '
                     f'font-family="{esc(MONO)}" font-size="30" font-weight="800" fill="#FF3B30" filter="url(#glow)">'
                     f"00:{n - i:02d}</text>")
    css += (f".ok{{animation:ok {duration:.2f}s steps(1) infinite}}@keyframes ok{{0%{{opacity:0}}{end_pct:.2f}%,100%{{opacity:1}}}}"
            f".armed{{animation:armed {duration:.2f}s steps(1) infinite}}@keyframes armed{{0%{{opacity:1}}{end_pct:.2f}%,100%{{opacity:0}}}}"
            ".blink{animation:blink .9s steps(1) infinite}@keyframes blink{50%{opacity:.15}}"
            ".kp{animation:kp 3.24s linear infinite}@keyframes kp{0%,100%{opacity:0}2%{opacity:.85}7%{opacity:0}}")
    clock.append(f'<text class="ok" opacity="0" x="{lx + lw / 2:g}" y="{ly + 34:g}" text-anchor="middle" font-family="{esc(MONO)}" '
                 f'font-size="30" font-weight="800" fill="{GREEN}" filter="url(#glow)">00:00</text>')
    led_x = lx + lw + 16
    bar_x = led_x + 16
    nixie_x = W - MARGIN - 4 * 14.4 + 4
    bar_w = nixie_x - bar_x - 18
    parts.append(
        "".join(keys)
        + f'<rect x="{lx}" y="{ly:g}" width="{lw}" height="{lh}" rx="4" fill="#160505" stroke="#000" stroke-width="2"/>'
        + f'<text x="{lx + lw / 2:g}" y="{ly + 34:g}" text-anchor="middle" font-family="{esc(MONO)}" font-size="30" '
        f'font-weight="800" fill="#FF3B30" opacity=".08">88:88</text>'
        + "".join(clock)
        + f'<circle cx="{led_x}" cy="{hy + 22:g}" r="5" fill="#3A0B0B" stroke="#000"/>'
        + f'<g class="armed"><circle class="blink" cx="{led_x}" cy="{hy + 22:g}" r="4" fill="#FF3B30" filter="url(#glow)"/></g>'
        + f'<circle cx="{led_x}" cy="{hy + 44:g}" r="5" fill="#0B2A16" stroke="#000"/>'
        + f'<circle class="ok" opacity="0" cx="{led_x}" cy="{hy + 44:g}" r="4" fill="{GREEN}" filter="url(#glow)"/>'
        + f'<rect x="{bar_x:g}" y="{hy + 28:g}" width="{bar_w:g}" height="10" fill="#0E0C0A" stroke="{AMBER}" stroke-opacity=".8"/>'
        + f'<rect class="fill" x="{bar_x + 2:g}" y="{hy + 30:g}" width="{bar_w - 4:g}" height="6" fill="{AMBER}"/>'
    )
    digits = f"{min(len(b.active), 9999):04d}"
    parts.append(_nixie(nixie_x, hy + 18, digits, 16))
    return svg_document(W, round(h), "".join(parts), style=css, title=cp.svg_title, desc=cp.desc)


# --------------------------------------------------------------------------- Memory Duel (tcg_card)


def _memory_duel(stats: UserStats, opts: RenderOptions, theme_id: str = "tcg_card", back: tuple[str, str] = ("#4C1D95", "#F59E0B"),
                 frame=None) -> str:
    b = _board(stats, theme_id, opts, lead_cells=0)
    h = b.y0 + b.grid_h + 54
    cp = _copy(stats, theme_id, opts, len(b.active), b.total, len(b.active))
    parts = _frame(b, h, cp, opts.lang, extra_bg=frame(h)) if frame else _frame(b, h, cp, opts.lang)
    if not b.cells:
        return _empty(b, h, parts, cp)
    waves = b.columns + 7
    duration = max(8.0, min(16.0, waves * 0.18))
    css = [FADE]
    for wave in range(waves):
        p = 4 + wave / waves * 56  # flip between 4% and 60%, hold, flip back at the end
        css.append(
            f".b{wave}{{animation:b{wave} {duration:.2f}s ease-in-out infinite both}}"
            f"@keyframes b{wave}{{0%,{p:.1f}%{{opacity:1;transform:scaleX(1)}}{p + 1.5:.1f}%,96%{{opacity:1;transform:scaleX(0)}}"
            f"96.1%,97%{{opacity:0}}100%{{opacity:1;transform:scaleX(1)}}}}"
            f".f{wave}{{animation:f{wave} {duration:.2f}s ease-in-out infinite both}}"
            f"@keyframes f{wave}{{0%,{p + 1.5:.1f}%{{transform:scaleX(0)}}{p + 3:.1f}%,94%{{transform:scaleX(1)}}96%,100%{{transform:scaleX(0)}}}}"
        )
    faces, backs = [], []
    for c, r, _ in b.cells:
        wave = c + r
        x, y = b.x(c), b.y(r)
        faces.append(f'<rect class="fx f{wave}" x="{x}" y="{y}" width="{b.cell}" height="{b.cell}" rx="2" fill="{b.color((c, r))}"/>')
        backs.append(f'<rect class="fx b{wave}" opacity="0" x="{x}" y="{y}" width="{b.cell}" height="{b.cell}" rx="2" '
                     f'fill="{back[0]}" stroke="{back[1]}" stroke-width="1"/>')
    parts.append("".join(faces) + "".join(backs))
    return svg_document(W, round(h), "".join(parts), style="".join(css), title=cp.svg_title, desc=cp.desc)


# --------------------------------------------------------------------------- Aura Burst (anime)


def _gate_raid(stats: UserStats, opts: RenderOptions) -> str:
    """Gates (dark blue tiles) dissolve into black and violet smoke, column by column, inside a hunter
    "System" window."""
    def frame(h: float) -> str:
        b, t = h - 12, 12
        ticks = "".join(
            f'<path d="M{x},{y + dy * t} V{y} H{x + dx * t}" fill="none" stroke="#BAE6FD" stroke-width="2.5"/>'
            for x, y, dx, dy in ((12, 46, 1, 1), (W - 12, 46, -1, 1), (12, b, 1, -1), (W - 12, b, -1, -1))
        )
        return (f'<rect x="12" y="46" width="{W - 24}" height="{b - 46}" rx="3" fill="#071A33" fill-opacity=".85" '
                'stroke="#38BDF8" stroke-width="1.5" stroke-opacity=".85"/>'
                f'<rect x="17" y="51" width="{W - 34}" height="{b - 56}" rx="2" fill="none" stroke="#38BDF8" stroke-opacity=".2"/>'
                + ticks)
    b = _board(stats, "anime", opts, lead_cells=0)
    h = b.y0 + b.grid_h + 54
    cp = _copy(stats, "anime", opts, len(b.active), b.total, len(b.active))
    parts = _frame(b, h, cp, opts.lang, extra_bg=frame(h))
    if not b.cells:
        return _empty(b, h, parts, cp)
    # column by column the gates dissolve into smoke: each tile swells and fades while black and violet puffs
    # boil up from it and thin away, uncovering the day underneath; near the end of the loop the gates close
    # again. With motion off the gates stay open and the calendar reads as is.
    cols = b.columns
    duration = max(8.0, min(16.0, (cols + 7) * 0.2))
    css = [FADE, ".gp{transform-box:fill-box;transform-origin:center}"]
    covers, puffs = [], []
    for c in range(cols):
        p = 4 + c / max(1, cols) * 60
        css.append(
            f".g{c}{{animation:g{c} {duration:.2f}s ease-out infinite both}}"
            f"@keyframes g{c}{{0%,{p:.1f}%{{opacity:1;transform:scale(1)}}{p + 3:.1f}%,94%{{opacity:0;transform:scale(1.35)}}"
            f"98%,100%{{opacity:1;transform:scale(1)}}}}"
            f".s{c}{{animation:s{c} {duration:.2f}s ease-out infinite both}}"
            f"@keyframes s{c}{{0%,{max(0, p - .5):.1f}%{{opacity:0;transform:translate(0,0) scale(.4)}}"
            f"{p + 1.2:.1f}%{{opacity:.9}}{min(99.0, p + 9):.1f}%,100%{{opacity:0;transform:translate(var(--dx),-38px) scale(1.9)}}}}"
        )
        cx = b.x(c) + b.cell / 2
        for k, (fy, color) in enumerate(((.25, "#05020C"), (.55, "#A855F7"), (.85, "#05020C"))):
            dx = (-1) ** (c + k) * (5 + (c * 7 + k * 3) % 9)
            puffs.append(f'<circle class="gp s{c}" opacity="0" style="--dx:{dx}px" cx="{cx:g}" cy="{b.y0 + b.grid_h * fy:.1f}" '
                         f'r="{b.step * (1.1 if k != 1 else .9):.1f}" fill="{color}" fill-opacity="{.85 if k != 1 else .7}"/>')
    for col, r, _ in b.cells:
        covers.append(f'<rect class="fx g{col}" opacity="0" x="{b.x(col)}" y="{b.y(r)}" width="{b.cell}" height="{b.cell}" rx="2" '
                      'fill="#0B2A4A" stroke="#38BDF8" stroke-width="1"/>')
    parts.append(_cells(b) + "".join(covers)
                 + '<defs><filter id="gsmoke" x="-30%" y="-60%" width="160%" height="220%">'
                 '<feTurbulence type="fractalNoise" baseFrequency="0.03 0.05" numOctaves="2" seed="5" result="n"/>'
                 '<feDisplacementMap in="SourceGraphic" in2="n" scale="16" xChannelSelector="R" yChannelSelector="G" result="d"/>'
                 '<feGaussianBlur in="d" stdDeviation="2.2"/></filter></defs>'
                 f'<g filter="url(#gsmoke)">{"".join(puffs)}</g>')
    return svg_document(W, round(h), "".join(parts), style="".join(css), title=cp.svg_title, desc=cp.desc)


# --------------------------------------------------------------------------- Dribble (football_manager)


def _dribble(stats: UserStats, opts: RenderOptions) -> str:
    b = _board(stats, "football_manager", opts)
    h = b.y0 + b.grid_h + 64
    # chalk pitch around the calendar: touchlines, halfway line, centre circle, boxes, spots and goals
    top, bottom = b.y0 - 10, b.y0 + b.grid_h + 10
    left, right = MARGIN - 8, W - MARGIN + 8
    mid_y, ph = (top + bottom) / 2, bottom - top
    box_w, box_h, six_w, six_h = 74, ph * 0.62, 28, ph * 0.3
    stripes = "".join(f'<rect x="{left + i * 46:g}" y="{top:g}" width="23" height="{ph:g}" fill="#fff" fill-opacity=".025"/>'
                      for i in range(int((right - left) / 46) + 1))
    chalk = 'fill="none" stroke="#E8F5EC" stroke-opacity=".32" stroke-width="1.6"'
    lines = (
        f'<rect x="12" y="46" width="{W - 24}" height="{h - 58}" rx="10" fill="#0D2417" stroke="#22C55E" stroke-opacity=".7" stroke-width="2"/>'
        f'<clipPath id="pc"><rect x="{left:g}" y="{top:g}" width="{right - left:g}" height="{ph:g}"/></clipPath>'
        f'<g clip-path="url(#pc)">{stripes}</g>'
        f'<g {chalk}><rect x="{left:g}" y="{top:g}" width="{right - left:g}" height="{ph:g}"/>'
        f'<line x1="{W / 2}" y1="{top:g}" x2="{W / 2}" y2="{bottom:g}"/>'
        f'<circle cx="{W / 2}" cy="{mid_y:g}" r="{ph * 0.22:.1f}"/>'
        f'<rect x="{left:g}" y="{mid_y - box_h / 2:.1f}" width="{box_w}" height="{box_h:.1f}"/>'
        f'<rect x="{right - box_w:g}" y="{mid_y - box_h / 2:.1f}" width="{box_w}" height="{box_h:.1f}"/>'
        f'<rect x="{left:g}" y="{mid_y - six_h / 2:.1f}" width="{six_w}" height="{six_h:.1f}"/>'
        f'<rect x="{right - six_w:g}" y="{mid_y - six_h / 2:.1f}" width="{six_w}" height="{six_h:.1f}"/>'
        f'<path d="M{left + box_w:g},{mid_y - ph * 0.14:.1f} A{ph * 0.16:.1f},{ph * 0.16:.1f} 0 0 1 {left + box_w:g},{mid_y + ph * 0.14:.1f}"/>'
        f'<path d="M{right - box_w:g},{mid_y - ph * 0.14:.1f} A{ph * 0.16:.1f},{ph * 0.16:.1f} 0 0 0 {right - box_w:g},{mid_y + ph * 0.14:.1f}"/>'
        f'<rect x="{left - 7:g}" y="{mid_y - 11:.1f}" width="7" height="22"/><rect x="{right:g}" y="{mid_y - 11:.1f}" width="7" height="22"/></g>'
        f'<g fill="#E8F5EC" fill-opacity=".45"><circle cx="{W / 2}" cy="{mid_y:g}" r="2.2"/>'
        f'<circle cx="{left + box_w * 0.68:.1f}" cy="{mid_y:g}" r="1.8"/><circle cx="{right - box_w * 0.68:.1f}" cy="{mid_y:g}" r="1.8"/></g>'
    )
    cp = _copy(stats, "football_manager", opts, len(b.active), b.total, len(b.active))
    parts = _frame(b, h, cp, opts.lang, extra_bg=lines)
    if not b.active:
        parts.append(_cells(b))
        return _empty(b, h, parts, cp)
    points, eaten = plan_path(set(b.level_of), (-2, 3))
    steps = points[-1][0] + 14
    step_time = max(0.04, min(0.1, 70 / steps))
    duration = steps * step_time
    cls_of, css = _vanish({k: v / steps * 100 for k, v in eaten.items()}, "t", duration)
    parts.append(_cells(b, cls_of))
    half = b.cell / 2
    r = b.cell * 0.55
    parts.append(
        f'<g class="ball" transform="translate({b.x(-2) + half:g},{b.y(3) + half:g})"><g class="spin">'
        f'<circle r="{r:.1f}" fill="#F8FAFC" stroke="#0B1F14" stroke-width="1"/>'
        f'<polygon points="0,{-r * 0.45:.1f} {r * 0.43:.1f},{-r * 0.14:.1f} {r * 0.27:.1f},{r * 0.36:.1f} {-r * 0.27:.1f},{r * 0.36:.1f} {-r * 0.43:.1f},{-r * 0.14:.1f}" fill="#0B1F14"/>'
        "</g></g>"
    )
    goal_at = points[-1][0] / steps * 100
    parts.append(
        f'<text class="goal" opacity="0" x="{W / 2}" y="{b.y0 + b.grid_h / 2 + 12:g}" text-anchor="middle" font-family="{esc(b.pal.font)}" '
        f'font-size="40" font-weight="900" fill="#EAB308" stroke="#0B1F14" stroke-width="2">{esc(cp.goal)}</text>'
    )
    css += _sprite_frames(b, points, steps, "roll", half, half)
    css += (f".ball{{animation:roll {duration:.2f}s linear infinite both}}"
            ".spin{animation:spin .6s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}"
            f".goal{{animation:goal {duration:.2f}s linear infinite both}}"
            f"@keyframes goal{{0%,{goal_at:.1f}%{{opacity:0}}{min(99, goal_at + 1):.1f}%,99%{{opacity:1}}100%{{opacity:0}}}}")
    return svg_document(W, round(h), "".join(parts), style=css, title=cp.svg_title, desc=cp.desc)


# --------------------------------------------------------------------------- Minesweeper (fluent)


NUM_COLORS = ("#0078D4", "#107C10", "#D13438", "#5C2E91", "#8E562E", "#038387", "#323130", "#605E5C")


def _minesweeper(stats: UserStats, opts: RenderOptions) -> str:
    b = _board(stats, "fluent", opts, lead_cells=0)
    h = b.y0 + b.grid_h + 54
    light = opts.mode == "light"
    cp = _copy(stats, "fluent", opts, len(b.active), b.total, len(b.active))
    parts = _frame(b, h, cp, opts.lang)
    if not b.cells:
        return _empty(b, h, parts, cp)
    click = max(b.level_of, key=lambda k: (b.level_of[k], -k[0])) if b.level_of else (b.columns // 2, 3)
    dist = {(c, r): max(abs(c - click[0]), abs(r - click[1])) for c, r, _ in b.cells}
    far = max(dist.values()) or 1
    duration = max(7.0, min(14.0, far * 0.2 + 4))
    times = {k: 8 + d / far * 55 for k, d in dist.items()}
    cls_of, css = _appear(times, "m", duration)
    parts.append(_cells(b))
    # neighbour counts on empty cells, like the classic game
    nums = []
    font = max(7, round(b.cell * 0.75))
    for c, r, _ in b.cells:
        if (c, r) in b.level_of:
            continue
        n = sum((c + dc, r + dr) in b.level_of for dc in (-1, 0, 1) for dr in (-1, 0, 1) if dc or dr)
        if n and b.cell >= 14:
            nums.append(f'<text x="{b.x(c) + b.cell / 2:g}" y="{b.y(r) + b.cell * 0.8:g}" text-anchor="middle" '
                        f'font-size="{font}" font-weight="700" fill="{NUM_COLORS[n - 1]}">{n}</text>')
    parts.append(f'<g font-family="{esc(b.pal.font)}">{"".join(nums)}</g>')
    cover, hi, lo = ("#E1DFDD", "#FFFFFF", "#A19F9D") if light else ("#3B3A39", "#605E5C", "#201F1E")
    covers = []
    for c, r, _ in b.cells:
        x, y = b.x(c), b.y(r)
        covers.append(
            f'<g class="{cls_of[(c, r)]}" opacity="0"><rect x="{x}" y="{y}" width="{b.cell}" height="{b.cell}" fill="{cover}"/>'
            f'<path d="M{x},{y + b.cell}V{y}H{x + b.cell}" fill="none" stroke="{hi}"/>'
            f'<path d="M{x + b.cell},{y}V{y + b.cell}H{x}" fill="none" stroke="{lo}"/></g>'
        )
    parts.append("".join(covers))
    cx, cy = b.x(click[0]) + b.cell / 2, b.y(click[1]) + b.cell / 2
    s = max(10, b.cell)
    parts.append(
        f'<circle class="ping" cx="{cx:g}" cy="{cy:g}" r="{s * 0.6:.1f}" fill="none" stroke="#0078D4" stroke-width="2" opacity="0"/>'
        f'<path d="M{cx:g},{cy:g}l0,{s * 1.2:.1f}l{s * 0.32:.1f},-{s * 0.3:.1f}l{s * 0.24:.1f},{s * 0.5:.1f}l{s * 0.18:.1f},-{s * 0.08:.1f}'
        f'l-{s * 0.24:.1f},-{s * 0.5:.1f}l{s * 0.42:.1f},0z" fill="#FFFFFF" stroke="#000" stroke-width="1"/>'
    )
    css += (FADE + f".ping{{transform-box:fill-box;transform-origin:center;animation:ping {duration:.2f}s ease-out infinite both}}"
            "@keyframes ping{0%,6%{opacity:0;transform:scale(.4)}7%{opacity:1;transform:scale(.4)}14%,100%{opacity:0;transform:scale(2.4)}}")
    return svg_document(W, round(h), "".join(parts), style=css, title=cp.svg_title, desc=cp.desc)


# --------------------------------------------------------------------------- Breakout (material)


def _breakout(stats: UserStats, opts: RenderOptions) -> str:
    b = _board(stats, "material", opts, lead_cells=0)
    paddle_y = b.y0 + b.grid_h + 30
    h = paddle_y + 56
    cp = _copy(stats, "material", opts, len(b.active), b.total, len(b.active))
    parts = _frame(b, h, cp, opts.lang)
    if not b.active:
        parts.append(_cells(b))
        return _empty(b, h, parts, cp)
    cols = sorted({c for c, _ in b.active})
    # Alternate direction so the ball zig-zags across the board instead of only going right.
    order = cols[::2] + cols[1::2][::-1]
    legs = len(order) * 2
    steps = legs + 4
    duration = max(8.0, min(26.0, legs * 0.2))
    ball_frames, paddle_frames, hits = [], [], {}
    half = b.cell / 2
    radius = max(3.0, b.cell * 0.38)
    for i, c in enumerate(order):
        t_paddle, t_hit = 2 * i, 2 * i + 1
        x = b.x(c) + half
        low = max(r for cc, r in b.active if cc == c)
        ball_frames.append(f"{t_paddle / steps * 100:.2f}%{{transform:translate({x:g}px,{paddle_y - radius:g}px)}}")
        ball_frames.append(f"{t_hit / steps * 100:.2f}%{{transform:translate({x:g}px,{b.y(low) + b.cell + radius:g}px)}}")
        paddle_frames.append(f"{t_paddle / steps * 100:.2f}%{{transform:translateX({x:g}px)}}")
        for key in b.active:
            if key[0] == c:
                hits[key] = t_hit / steps * 100
    end_x = b.x(order[-1]) + half
    ball_frames.append(f"100%{{transform:translate({end_x:g}px,{paddle_y - radius:g}px)}}")
    paddle_frames.append(f"100%{{transform:translateX({end_x:g}px)}}")
    cls_of, css = _vanish(hits, "x", duration)
    parts.append(_cells(b, cls_of))
    pal = b.pal
    parts.append(
        f'<g class="pad" transform="translate({end_x:g},0)"><rect x="-26" y="{paddle_y:g}" width="52" height="8" rx="4" fill="{pal.body}"/></g>'
        f'<g class="ball" transform="translate({end_x:g},{paddle_y - radius:g})"><circle r="{radius:.1f}" fill="{pal.head}"/></g>'
    )
    css += (f"@keyframes ball{{{''.join(ball_frames)}}}@keyframes pad{{{''.join(paddle_frames)}}}"
            f".ball{{animation:ball {duration:.2f}s linear infinite both}}.pad{{animation:pad {duration:.2f}s linear infinite both}}")
    return svg_document(W, round(h), "".join(parts), style=css, title=cp.svg_title, desc=cp.desc)


# --------------------------------------------------------------------------- Bow Hunt (kawaii_pink)

# sticker colors (pastel candy shop); the sticker kind comes from the day's level
STICKERS = ("#FF8FC2", "#B89CFF", "#7FD8C0", "#8EC5FF", "#FFD36E", "#FF6FA8")


def _bow_hunt(stats: UserStats, opts: RenderOptions) -> str:
    from .kawaii_pink import DARK, LIGHT, pearl_frame, symbols

    b = _board(stats, "kawaii_pink", opts, lead_cells=0)
    light = opts.mode == "light"
    kp = LIGHT if light else DARK
    band_y = b.y0 + b.grid_h + 16
    band_h = 86 if b.active else 0
    h = band_y + band_h + (44 if b.active else 38)
    cp = _copy(stats, "kawaii_pink", opts, len(b.active), b.total, len(b.active))
    deco = (f"<defs>{symbols(kp)}"
            f'<linearGradient id="kpGame" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{kp.card_top}"/>'
            f'<stop offset="1" stop-color="{kp.card_bot}"/></linearGradient></defs>'
            # a card like the main card's windows, so the game matches them
            + f'<rect x="9" y="9" width="{W - 18}" height="{h - 18:g}" rx="14" fill="url(#kpGame)" stroke="{kp.stroke}" stroke-width="1.4"/>'
            + pearl_frame(14, 14, W - 28, h - 28, 10, 3.2, 1.4))
    parts = _frame(b, h, cp, opts.lang, legend_on=False, extra_bg=deco)
    tiles = ("#FFF4F8", "#FFE4EF") if light else ("#3A1534", "#4A1B42")
    parts.append("".join(
        f'<rect x="{b.x(c)}" y="{b.y(r)}" width="{b.cell}" height="{b.cell}" rx="2" fill="{tiles[(c + r) % 2]}"/>'
        for c, r, _ in b.cells
    ))
    if not b.cells or not b.active:
        return _empty(b, h, parts, cp)
    # stickers: star (level 0), heart (1), big heart (2), bow (3)
    half = b.cell / 2
    stickers = []
    counts = {"ks": 0, "kh": 0, "kb": 0}
    for (c, r), level in b.level_of.items():
        sym, scale = (("ks", 0.9), ("kh", 0.85), ("kh", 1.05), ("kb", 1.15))[level]
        counts[sym] += 1
        size = b.cell * scale
        color = STICKERS[(c * 7 + r * 3) % len(STICKERS)]
        stickers.append(f'<use href="#{sym}" x="{b.x(c) + half - size / 2:.1f}" y="{b.y(r) + half - size / 2:.1f}" '
                        f'width="{size:.1f}" height="{size:.1f}" color="{color}"/>')
    parts.append("".join(stickers))
    # wrapping-paper covers unwrap in a wave from the wand's first tap
    tap = max(b.level_of, key=lambda k: (b.level_of[k], -k[0]))
    dist = {(c, r): math.hypot(c - tap[0], (r - tap[1]) * 1.4) for c, r, _ in b.cells}
    far = max(dist.values()) or 1
    duration = max(8.0, min(15.0, far * 0.2 + 5))
    cls_of, css = _appear({k: 8 + d / far * 58 for k, d in dist.items()}, "w", duration)
    cover = ("#FFB3D1", "#FF9CC6") if light else ("#8A3A76", "#7A3168")
    parts.append("".join(
        f'<g class="{cls_of[(c, r)]}" opacity="0"><rect x="{b.x(c)}" y="{b.y(r)}" width="{b.cell}" height="{b.cell}" rx="2" '
        f'fill="{cover[(c + r) % 2]}"/><circle cx="{b.x(c) + b.cell * 0.3:.1f}" cy="{b.y(r) + b.cell * 0.3:.1f}" '
        f'r="{max(0.8, b.cell * 0.09):.1f}" fill="#FFFFFF" fill-opacity=".8"/></g>'
        for c, r, _ in b.cells
    ))
    # magic wand (star tip) resting next to the first tap, with a sparkle ping
    tx_, ty_ = b.x(tap[0]) + half, b.y(tap[1]) + half
    s = min(22.0, max(14.0, b.cell * 1.3))
    dy = -1 if tap[1] >= 3 else 1  # handle points away from the nearest edge (header or sticker tally)
    parts.append(
        f'<circle class="ping" cx="{tx_:g}" cy="{ty_:g}" r="{s * 0.5:.1f}" fill="none" stroke="{kp.accent}" stroke-width="2" opacity="0"/>'
        f'<g class="wand"><line x1="{tx_ + s * 0.35:.1f}" y1="{ty_ + dy * s * 0.35:.1f}" x2="{tx_ + s * 1.5:.1f}" y2="{ty_ + dy * s * 1.5:.1f}" '
        f'stroke="{kp.lilac}" stroke-width="{max(2.0, s * 0.14):.1f}" stroke-linecap="round"/>'
        f'<use href="#ks" x="{tx_ - s * 0.55:.1f}" y="{ty_ - s * 0.55:.1f}" width="{s * 1.1:.1f}" height="{s * 1.1:.1f}" color="{kp.gold}"/>'
        f'<use href="#kh" x="{tx_ + s * 1.25:.1f}" y="{ty_ + dy * s * 1.5 - s * 0.25:.1f}" width="{s * 0.5:.1f}" height="{s * 0.5:.1f}" '
        f'color="{kp.accent}"/></g>'
    )
    css += (FADE + f".ping{{transform-box:fill-box;transform-origin:center;animation:ping {duration:.2f}s ease-out infinite both}}"
            "@keyframes ping{0%,6%{opacity:0;transform:scale(.4)}7%{opacity:1;transform:scale(.4)}16%,100%{opacity:0;transform:scale(2.6)}}"
            ".wand{transform-box:fill-box;transform-origin:20% 20%;animation:wand 2.4s ease-in-out infinite}"
            "@keyframes wand{0%,100%{transform:rotate(0)}50%{transform:rotate(-12deg)}}"
            ".tw{transform-box:fill-box;transform-origin:center;animation:tw 2.4s ease-in-out infinite}"
            "@keyframes tw{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.35;transform:scale(.6)}}"
            ".up{transform-box:fill-box;transform-origin:bottom;animation:up .9s ease-out both}"
            "@keyframes up{from{transform:scaleY(0)}to{transform:scaleY(1)}}")
    font = esc(b.pal.font)
    # sticker tally (left) ------------------------------------------------------
    band = [f'<rect x="{MARGIN}" y="{band_y:g}" width="{W - 2 * MARGIN}" height="{band_h}" rx="14" '
            f'fill="{kp.card_top if light else kp.band}" stroke="{kp.stroke}" stroke-dasharray="1.2 3.2" stroke-linecap="round"/>']
    tally = [("kb", counts["kb"], kp.accent), ("kh", counts["kh"], STICKERS[1]), ("ks", counts["ks"], kp.gold)]
    for i, (sym, n, color) in enumerate(tally):
        cx = MARGIN + 46 + i * 92
        cy = band_y + band_h / 2 - 6
        band.append(f'<use class="tw" style="animation-delay:{i * .6:.1f}s" href="#{sym}" x="{cx - 17}" y="{cy - 17:g}" '
                    f'width="34" height="34" color="{color}"/>'
                    f'<text x="{cx + 22}" y="{cy + 6:g}" font-family="{font}" font-size="16" font-weight="800" '
                    f'fill="{b.pal.text}">×{esc(fmt_int(n))}</text>')
    # ice-cream weekday cones (right): totals from the calendar, Monday first ---------
    totals = (list(stats.weekday_totals) + [0] * 7)[:7]
    if not any(totals):  # older payloads: rebuild from the calendar (rows are Sunday..Saturday)
        totals = [0] * 7
        for _, r, n in b.cells:
            totals[(r + 6) % 7] += n
    peak_i = max(range(7), key=lambda d: totals[d])
    peak = totals[peak_i] or 1
    left = W / 2 + 20
    slot = (W - MARGIN - 14 - left) / 7
    base = band_y + band_h - 22
    for d, value in enumerate(totals):
        cx = left + slot * (d + 0.5)
        bh = max(4.0, 38 * value / peak) if value else 0
        is_peak = d == peak_i and value > 0
        if bh:
            band.append(
                f'<rect class="up" style="animation-delay:{d * .08:.2f}s" x="{cx - 6:.1f}" y="{base - bh:.1f}" width="12" '
                f'height="{bh:.1f}" rx="6" fill="url(#kgCandy)" stroke="{kp.accent if is_peak else kp.stroke}"/>'
                f'<use href="#kice" x="{cx - 10:.1f}" y="{base - bh - 18:.1f}" width="20" height="20" '
                f'color="{kp.accent if is_peak else kp.scoops[d % 4]}"/>'
            )
        band.append(f'<text x="{cx:.1f}" y="{base + 15:.1f}" text-anchor="middle" font-family="{font}" font-size="10.5" '
                    f'font-weight="{800 if is_peak else 600}" fill="{kp.accent if is_peak else b.pal.sub}">'
                    f'{esc(fit(weekday_name(d, opts.lang), 6))}</text>')
    a, c2 = kp.candy
    band.insert(0, f'<defs><pattern id="kgCandy" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                   f'<rect width="7" height="7" fill="{a}"/><rect width="3" height="7" fill="{c2}" fill-opacity=".85"/></pattern></defs>')
    parts.append("".join(band))
    return svg_document(W, round(h), "".join(parts), style=css, title=cp.svg_title, desc=cp.desc)


# --------------------------------------------------------------------------- Timeline (minimal)


def _timeline(stats: UserStats, opts: RenderOptions) -> str:
    """Quiet reveal: plain covers lift column by column while a thin progress line runs under the board."""
    b = _board(stats, "minimal", opts, lead_cells=0)
    h = b.y0 + b.grid_h + 60
    cp = _copy(stats, "minimal", opts, len(b.active), b.total, len(b.active))
    parts = _frame(b, h, cp, opts.lang)
    if not b.cells:
        return _empty(b, h, parts, cp)
    cols = max(1, b.columns)
    duration = max(6.0, min(12.0, cols * 0.15 + 3))
    times = {(c, r): 5 + c / cols * 70 for c, r, _ in b.cells}
    cls_of, css = _appear(times, "v", duration)
    parts.append(_cells(b))
    parts.append("".join(f'<rect class="{cls_of[(c, r)]}" opacity="0" x="{b.x(c)}" y="{b.y(r)}" width="{b.cell}" '
                         f'height="{b.cell}" rx="2" fill="{b.pal.bg}"/>' for c, r, _ in b.cells))
    line_y = b.y0 + b.grid_h + 10
    grid_w = cols * b.step - b.gap
    css += (f"@keyframes prog{{0%,5%{{transform:scaleX(0)}}75%,100%{{transform:scaleX(1)}}}}"
            f".prog{{transform-box:fill-box;transform-origin:left;animation:prog {duration:.2f}s ease-in-out infinite both}}")
    parts.append(f'<rect x="{b.x0:g}" y="{line_y:g}" width="{grid_w:g}" height="2" rx="1" fill="{b.pal.empty}"/>'
                 f'<rect class="prog" x="{b.x0:g}" y="{line_y:g}" width="{grid_w:g}" height="2" rx="1" fill="{b.pal.head}"/>')
    return svg_document(W, round(h), "".join(parts), style=css, title=cp.svg_title, desc=cp.desc)


# --------------------------------------------------------------------------- dispatch

GAMES = {
    "neon_sunset": ("Night Drive", _night_drive),
    "rpg": ("Treasure Hunt", _treasure_hunt),
    "scifi_hud": ("Defuse Protocol", _defuse_protocol),
    "tcg_card": ("Memory Duel", _memory_duel),
    "anime": ("Gate Raid", _gate_raid),
    "football_manager": ("Dribble Challenge", _dribble),
    "fluent": ("Minesweeper", _minesweeper),
    "material": ("Breakout", _breakout),
    "kawaii_pink": ("Bow Hunt", _bow_hunt),
    "minimal": ("Timeline", _timeline),
}


def game_name(theme_id: str, lang: str = "en") -> str:
    """Name of the theme's game; English unless a language is given (the studio label uses English)."""
    if theme_id in GAMES:
        return pick(TEXT, lang)[theme_id]["name"] if lang != "en" else GAMES[theme_id][0]
    return hud(lang)["title"].title() if lang != "en" else "Snake"


def render_game(stats: UserStats, theme_id: str, opts: RenderOptions) -> str:
    entry = GAMES.get(theme_id)
    if entry is None:
        return render_snake(stats, theme_id, opts)
    return entry[1](stats, opts)
