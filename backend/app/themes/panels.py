"""Stack and achievements cards, drawn inside the same themed frame as the AI news card.

Stack: the technologies a person picks in the studio, as tiles with a two-letter monogram on the
technology's color (plain letters, never a logo). Achievements: eight medals worked out from the public
GitHub numbers, each with three tiers (bronze, silver, gold).
"""

from __future__ import annotations

from dataclasses import dataclass

from ..i18n import fit, pick
from ..models import UserStats
from .base import MONO, RenderOptions, esc, svg_document
from .contacts import SPACED_LANGS, BadgeStyle, style_for
from .news import (
    PAD,
    SKINS,
    W,
    Skin,
    _char_width,
    _frame,
    _gradient_bar,
    _lace,
    _matrix,
    _ornaments,
    _scanlines,
    _squad_panel,
    _system_window,
    _app_bar,
    _brackets,
)

HEAD = 70
FOOT = 22

# ---------------------------------------------------------------------------------------------- stack

CATEGORIES = ("lang", "front", "back", "data", "cloud", "ai", "tools")


@dataclass(frozen=True)
class Tech:
    name: str
    mono: str
    color: str
    category: str


TECHS: dict[str, Tech] = {
    # languages
    "python": Tech("Python", "Py", "#3776AB", "lang"),
    "javascript": Tech("JavaScript", "JS", "#F7DF1E", "lang"),
    "typescript": Tech("TypeScript", "TS", "#3178C6", "lang"),
    "java": Tech("Java", "Ja", "#E76F00", "lang"),
    "csharp": Tech("C#", "C#", "#68217A", "lang"),
    "cpp": Tech("C++", "C++", "#00599C", "lang"),
    "c": Tech("C", "C", "#5C6BC0", "lang"),
    "go": Tech("Go", "Go", "#00ADD8", "lang"),
    "rust": Tech("Rust", "Rs", "#CE422B", "lang"),
    "php": Tech("PHP", "Php", "#777BB4", "lang"),
    "ruby": Tech("Ruby", "Rb", "#CC342D", "lang"),
    "kotlin": Tech("Kotlin", "Kt", "#7F52FF", "lang"),
    "swift": Tech("Swift", "Sw", "#F05138", "lang"),
    "dart": Tech("Dart", "Dt", "#0175C2", "lang"),
    "sql": Tech("SQL", "SQL", "#E38C00", "lang"),
    "bash": Tech("Shell", "Sh", "#4EAA25", "lang"),
    "r": Tech("R", "R", "#276DC3", "lang"),
    "elixir": Tech("Elixir", "Ex", "#6E4A7E", "lang"),
    # frontend & mobile
    "react": Tech("React", "Re", "#61DAFB", "front"),
    "nextjs": Tech("Next.js", "Nx", "#2B2B2B", "front"),
    "vue": Tech("Vue", "Vu", "#42B883", "front"),
    "angular": Tech("Angular", "Ng", "#DD0031", "front"),
    "svelte": Tech("Svelte", "Sv", "#FF3E00", "front"),
    "html": Tech("HTML", "Ht", "#E34F26", "front"),
    "css": Tech("CSS", "Cs", "#1572B6", "front"),
    "tailwind": Tech("Tailwind CSS", "Tw", "#06B6D4", "front"),
    "sass": Tech("Sass", "Sa", "#CC6699", "front"),
    "reactnative": Tech("React Native", "RN", "#4FA8C7", "front"),
    "flutter": Tech("Flutter", "Fl", "#02569B", "front"),
    # backend
    "nodejs": Tech("Node.js", "No", "#339933", "back"),
    "nestjs": Tech("NestJS", "Ns", "#E0234E", "back"),
    "django": Tech("Django", "Dj", "#0C4B33", "back"),
    "fastapi": Tech("FastAPI", "Fa", "#009688", "back"),
    "flask": Tech("Flask", "Fk", "#3B3B3B", "back"),
    "spring": Tech("Spring", "Sp", "#6DB33F", "back"),
    "dotnet": Tech(".NET", ".N", "#512BD4", "back"),
    "laravel": Tech("Laravel", "La", "#FF2D20", "back"),
    "rails": Tech("Rails", "Ra", "#CC0000", "back"),
    "graphql": Tech("GraphQL", "GQ", "#E10098", "back"),
    # databases
    "postgresql": Tech("PostgreSQL", "Pg", "#4169E1", "data"),
    "mysql": Tech("MySQL", "My", "#4479A1", "data"),
    "mongodb": Tech("MongoDB", "Mo", "#47A248", "data"),
    "redis": Tech("Redis", "Rd", "#DC382D", "data"),
    "sqlite": Tech("SQLite", "Sl", "#0F80CC", "data"),
    "supabase": Tech("Supabase", "Sb", "#3ECF8E", "data"),
    "firebase": Tech("Firebase", "Fb", "#FFCA28", "data"),
    "elasticsearch": Tech("Elasticsearch", "Es", "#00BFB3", "data"),
    # cloud & devops
    "docker": Tech("Docker", "Dk", "#2496ED", "cloud"),
    "kubernetes": Tech("Kubernetes", "K8s", "#326CE5", "cloud"),
    "aws": Tech("AWS", "AWS", "#FF9900", "cloud"),
    "gcp": Tech("Google Cloud", "GC", "#4285F4", "cloud"),
    "azure": Tech("Azure", "Az", "#0078D4", "cloud"),
    "linux": Tech("Linux", "Lx", "#FCC624", "cloud"),
    "git": Tech("Git", "Git", "#F05032", "cloud"),
    "githubactions": Tech("GitHub Actions", "GA", "#2088FF", "cloud"),
    "terraform": Tech("Terraform", "Tf", "#7B42BC", "cloud"),
    "nginx": Tech("Nginx", "Nn", "#009639", "cloud"),
    "vercel": Tech("Vercel", "Vc", "#3A3A3A", "cloud"),
    # data & AI
    "pandas": Tech("pandas", "Pd", "#150458", "ai"),
    "numpy": Tech("NumPy", "Np", "#4DABCF", "ai"),
    "pytorch": Tech("PyTorch", "PT", "#EE4C2C", "ai"),
    "tensorflow": Tech("TensorFlow", "TF", "#FF6F00", "ai"),
    "jupyter": Tech("Jupyter", "Jp", "#F37626", "ai"),
    "llm": Tech("LLMs", "AI", "#8B5CF6", "ai"),
    "n8n": Tech("n8n", "n8n", "#EA4B71", "ai"),
    # tools
    "figma": Tech("Figma", "Fg", "#F24E1E", "tools"),
    "vscode": Tech("VS Code", "VS", "#007ACC", "tools"),
    "postman": Tech("Postman", "Pm", "#FF6C37", "tools"),
    "jira": Tech("Jira", "Ji", "#0052CC", "tools"),
    "notion": Tech("Notion", "Nt", "#4A4A4A", "tools"),
    "vim": Tech("Vim", "Vi", "#019733", "tools"),
}

MAX_STACK = 30

STACK_TEXT: dict[str, dict[str, object]] = {
    "pt": {
        "title": "Minha stack", "count": "{n} tecnologias", "empty": "Escolha as tecnologias no estúdio",
        "titles": {"rpg": "Inventário de Habilidades", "arcade": "SELECIONE SEU EQUIPAMENTO", "scifi_hud": "ARSENAL DA OPERAÇÃO",
                   "tcg_card": "Deck de Tecnologias", "football_manager": "ESCALAÇÃO TÉCNICA", "anime": "Habilidades do Caçador",
                   "kawaii_pink": "Minha caixinha de ferramentas", "neon_sunset": "ARSENAL // STACK"},
        "categories": {"lang": "Linguagens", "front": "Frontend e mobile", "back": "Backend", "data": "Bancos de dados",
                       "cloud": "Nuvem e DevOps", "ai": "Dados e IA", "tools": "Ferramentas"},
    },
    "en": {
        "title": "My stack", "count": "{n} technologies", "empty": "Pick your technologies in the studio",
        "titles": {"rpg": "Skill Inventory", "arcade": "SELECT YOUR GEAR", "scifi_hud": "OPERATION ARSENAL",
                   "tcg_card": "Tech Deck", "football_manager": "TECH LINE-UP", "anime": "Hunter Skills",
                   "kawaii_pink": "My little toolbox", "neon_sunset": "ARSENAL // STACK"},
        "categories": {"lang": "Languages", "front": "Frontend & mobile", "back": "Backend", "data": "Databases",
                       "cloud": "Cloud & DevOps", "ai": "Data & AI", "tools": "Tools"},
    },
    "de": {
        "title": "Mein Stack", "count": "{n} Technologien", "empty": "Wähle deine Technologien im Studio",
        "titles": {"rpg": "Fertigkeiten-Inventar", "arcade": "WÄHLE DEINE AUSRÜSTUNG", "scifi_hud": "EINSATZ-ARSENAL",
                   "tcg_card": "Tech-Deck", "football_manager": "TECHNISCHE AUFSTELLUNG", "anime": "Fähigkeiten des Jägers",
                   "kawaii_pink": "Mein kleiner Werkzeugkasten", "neon_sunset": "ARSENAL // STACK"},
        "categories": {"lang": "Sprachen", "front": "Frontend & Mobile", "back": "Backend", "data": "Datenbanken",
                       "cloud": "Cloud & DevOps", "ai": "Daten & KI", "tools": "Werkzeuge"},
    },
    "hi": {
        "title": "मेरा स्टैक", "count": "{n} तकनीकें", "empty": "स्टूडियो में अपनी तकनीकें चुनें",
        "titles": {"rpg": "कौशल भंडार", "arcade": "अपना साज़ो-सामान चुनें", "scifi_hud": "ऑपरेशन शस्त्रागार",
                   "tcg_card": "टेक डेक", "football_manager": "तकनीकी लाइन-अप", "anime": "शिकारी के कौशल",
                   "kawaii_pink": "मेरा छोटा टूलबॉक्स", "neon_sunset": "शस्त्रागार // स्टैक"},
        "categories": {"lang": "भाषाएँ", "front": "फ्रंटएंड और मोबाइल", "back": "बैकएंड", "data": "डेटाबेस",
                       "cloud": "क्लाउड और DevOps", "ai": "डेटा और AI", "tools": "टूल"},
    },
    "zh": {
        "title": "我的技术栈", "count": "{n} 项技术", "empty": "在工作室中选择你的技术",
        "titles": {"rpg": "技能背包", "arcade": "选择你的装备", "scifi_hud": "行动军械库",
                   "tcg_card": "技术卡组", "football_manager": "技术阵容", "anime": "猎人技能",
                   "kawaii_pink": "我的小工具箱", "neon_sunset": "军火库 // 技术栈"},
        "categories": {"lang": "编程语言", "front": "前端与移动端", "back": "后端", "data": "数据库",
                       "cloud": "云与 DevOps", "ai": "数据与 AI", "tools": "工具"},
    },
    "ja": {
        "title": "技術スタック", "count": "{n} 個の技術", "empty": "スタジオで技術を選んでください",
        "titles": {"rpg": "スキル所持品", "arcade": "装備をえらべ", "scifi_hud": "作戦アーセナル",
                   "tcg_card": "テックデッキ", "football_manager": "テクニカル布陣", "anime": "ハンターのスキル",
                   "kawaii_pink": "わたしの道具箱", "neon_sunset": "アーセナル // スタック"},
        "categories": {"lang": "言語", "front": "フロントエンド・モバイル", "back": "バックエンド", "data": "データベース",
                       "cloud": "クラウド・DevOps", "ai": "データ・AI", "tools": "ツール"},
    },
}

# Frame decorations without the news-only parts (football's red LIVE box).
DECOS = {
    "matrix_8bit": _matrix, "neon_sunset": _gradient_bar, "rpg": _ornaments, "scifi_hud": _brackets,
    "tcg_card": _ornaments, "football_manager": _squad_panel, "fluent": _app_bar, "kawaii_pink": _lace,
    "anime": _system_window,
}
COMMANDS = {"stack": "> cat stack.txt", "achievements": "> ./achievements --list"}


def parse_stack(items: str | None) -> list[str]:
    """Known technology ids from a comma-separated list, in the given order, without repeats."""
    seen: list[str] = []
    for part in (items or "").split(","):
        key = part.strip().lower()
        if key in TECHS and key not in seen:
            seen.append(key)
    return seen[:MAX_STACK]


def catalog() -> dict:
    return {"categories": list(CATEGORIES),
            "techs": [{"id": k, "name": t.name, "category": t.category} for k, t in TECHS.items()]}


def _ink(color: str) -> str:
    """White or near-black text, whichever reads better on the color."""
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return "#111111" if 0.299 * r + 0.587 * g + 0.114 * b > 160 else "#FFFFFF"


def _skin(theme_id: str, kind: str) -> Skin:
    return Skin(COMMANDS[kind] if theme_id == "matrix_8bit" else "", SKINS["arcade"].marker, DECOS.get(theme_id, lambda h, st: ""),
                cursor=theme_id == "matrix_8bit")


def _radius(st: BadgeStyle) -> float:
    return 0 if st.shape in ("square", "pixel", "chamfer") else 10 if st.shape == "pill" else 7


def _title_color(theme_id: str, st: BadgeStyle) -> str:
    if theme_id in ("fluent", "material", "rpg", "tcg_card", "minimal"):
        return st.text
    return "#FFFFFF" if theme_id == "neon_sunset" else st.sub if theme_id == "kawaii_pink" else st.accent


def _inner_pad(theme_id: str) -> int:
    return 40 if theme_id in ("football_manager", "kawaii_pink") else PAD


COLS = 4
TILE_H = 40
GAP = 10
CAT_H = 22


def render_stack(items: list[str], theme_id: str, opts: RenderOptions) -> str:
    st = style_for(theme_id, opts.mode)
    tx = pick(STACK_TEXT, opts.lang)
    lang = opts.lang
    font = esc(st.font)
    pad = _inner_pad(theme_id)
    groups = [(c, [k for k in items if TECHS[k].category == c]) for c in CATEGORIES]
    groups = [(c, ks) for c, ks in groups if ks]
    body_h = sum(CAT_H + ((len(ks) + COLS - 1) // COLS) * (TILE_H + GAP) for _, ks in groups) if groups else 60
    h = HEAD + 14 + body_h + FOOT + (10 if theme_id in ("football_manager", "kawaii_pink") else 0)
    title = opts.custom_title or tx["titles"].get(theme_id) or tx["title"]
    skin = _skin(theme_id, "stack")
    if skin.title:
        title = skin.title
    parts = _frame(theme_id, st, skin, h, title, tx["count"].format(n=len(items)), lang, live_badge=False)
    tile_w = (W - 2 * pad - (COLS - 1) * GAP) / COLS
    rx = _radius(st)
    spaced = st.upper and lang in SPACED_LANGS
    y = HEAD + 14
    if not groups:
        parts.append(f'<text x="{W / 2}" y="{y + 34}" text-anchor="middle" font-family="{font}" font-size="14" '
                     f'fill="{st.sub}">{esc(tx["empty"])}</text>')
    n = 0
    for cat, keys in groups:
        label = tx["categories"][cat]
        letter = ' letter-spacing="1.2"' if spaced else ""
        parts.append(f'<text x="{pad}" y="{y + 14}" font-family="{font}" font-size="11" font-weight="700" fill="{st.sub}"'
                     f'{letter}>{esc(label.upper() if st.upper else label)}</text>')
        y += CAT_H
        for i, key in enumerate(keys):
            tech = TECHS[key]
            col, row = i % COLS, i // COLS
            x = pad + col * (tile_w + GAP)
            ty = y + row * (TILE_H + GAP)
            color = st.accent if theme_id == "matrix_8bit" else tech.color
            ink = "#050505" if theme_id == "matrix_8bit" else _ink(color)
            mono_size = 12 if len(tech.mono) <= 2 else 10
            name_size = 13 if st.font != MONO else 12
            chars = (tile_w - 52) / _char_width(st, name_size)
            parts.append(
                f'<g class="tile" style="animation-delay:{n * 0.05:.2f}s">'
                f'<rect x="{x:.1f}" y="{ty}" width="{tile_w:.1f}" height="{TILE_H}" rx="{rx}" fill="{st.accent}" fill-opacity=".07" '
                f'stroke="{st.border}" stroke-opacity=".55"/>'
                f'<rect x="{x + 6:.1f}" y="{ty + 6}" width="28" height="28" rx="{min(rx, 6)}" fill="{color}"/>'
                f'<text x="{x + 20:.1f}" y="{ty + 24.5}" text-anchor="middle" font-family="Inter,\'Segoe UI\',Helvetica,Arial,sans-serif" '
                f'font-size="{mono_size}" font-weight="800" fill="{ink}">{esc(tech.mono)}</text>'
                f'<text x="{x + 43:.1f}" y="{ty + 25}" font-family="{font}" font-size="{name_size}" font-weight="600" '
                f'fill="{st.text}">{esc(fit(tech.name, chars))}</text></g>'
            )
            n += 1
        y += ((len(keys) + COLS - 1) // COLS) * (TILE_H + GAP)
    style = ("@keyframes in{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}"
             ".tile{animation:in .45s ease-out both}"
             "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}.blink{animation:blink 1s steps(1) infinite}"
             "@keyframes sweep{from{transform:translateY(0)}to{transform:translateY(" + f"{h - HEAD - 6}px" + ")}}"
             ".sweep{animation:sweep 4s linear infinite}")
    return svg_document(W, h, "".join(parts), style=style, title=title,
                        desc=", ".join(TECHS[k].name for k in items) or tx["empty"])


# ----------------------------------------------------------------------------------------- achievements

TIERS = ("bronze", "silver", "gold")
TIER_COLORS = {"bronze": ("#CD7F32", "#8A4F1C"), "silver": ("#D9DEE6", "#7B8794"), "gold": ("#FFD54A", "#B8860B")}


@dataclass(frozen=True)
class Achievement:
    key: str
    limits: tuple[int, int, int]
    glyph: str  # 16x16 path data, drawn in the medal


ACHIEVEMENTS: tuple[Achievement, ...] = (
    Achievement("streak", (7, 30, 100), "M8 1c1 3 4 4.4 4 8.2A4 4 0 0 1 8 13.4a4 4 0 0 1-4-4.2C4 7 5.3 5.8 6 4.6c.3 1.6 1 2.4 2 2.8C8.6 5.6 8.6 3.4 8 1z"),
    Achievement("stars", (10, 100, 1000), "M8 1.2l2 4.4 4.8.5-3.6 3.2 1 4.7L8 11.6 3.8 14l1-4.7L1.2 6.1 6 5.6z"),
    Achievement("commits", (100, 1000, 5000), "M8 5.2a2.8 2.8 0 1 1 0 5.6 2.8 2.8 0 0 1 0-5.6zM0.8 7.1h3.6v1.8H0.8zM11.6 7.1h3.6v1.8h-3.6z"),
    Achievement("prs", (10, 100, 500), "M4 2.2a1.8 1.8 0 1 1 0 3.6 1.8 1.8 0 0 1 0-3.6zM4 10.2a1.8 1.8 0 1 1 0 3.6 1.8 1.8 0 0 1 0-3.6zM12 10.2a1.8 1.8 0 1 1 0 3.6 1.8 1.8 0 0 1 0-3.6zM3.2 5.6h1.6v4.8H3.2zM11.2 6.2h1.6v4.2h-1.6zM8.6 3.2h2.6a1.6 1.6 0 0 1 1.6 1.6v1.6h-1.6V4.8H8.6V6.4L6.2 4l2.4-2.4z"),
    Achievement("languages", (2, 3, 5), "M5.4 3.4 6.6 4.6 3.2 8l3.4 3.4-1.2 1.2L.8 8zM10.6 3.4 9.4 4.6 12.8 8l-3.4 3.4 1.2 1.2L15.2 8z"),
    Achievement("veteran", (1, 5, 10), "M3.5 1h9v1.6h-1v1.6c0 1.6-1 2.8-2.4 3.8 1.4 1 2.4 2.2 2.4 3.8v1.6h1V15h-9v-1.6h1v-1.6c0-1.6 1-2.8 2.4-3.8C5.5 7 4.5 5.8 4.5 4.2V2.6h-1zM6.1 2.6v1.6c0 .9.7 1.8 1.9 2.7 1.2-.9 1.9-1.8 1.9-2.7V2.6z"),
    Achievement("followers", (10, 100, 1000), "M5.5 2a2.6 2.6 0 1 1 0 5.2 2.6 2.6 0 0 1 0-5.2zM11.3 3.2a2.1 2.1 0 1 1 0 4.2 2.1 2.1 0 0 1 0-4.2zM.6 13.6c0-2.9 2.2-5 4.9-5s4.9 2.1 4.9 5zM11.6 13.6c0-1.8-.6-3.3-1.6-4.3.5-.2 1-.3 1.4-.3 2.2 0 4 1.8 4 4.6z"),
    Achievement("active", (50, 150, 300), "M2 3h12v11H2zM3.6 6.2v6.2h8.8V6.2zM4.4 1h1.6v3.2H4.4zM10 1h1.6v3.2H10zM5 7.6h2v2H5zM9 9.6h2v2H9z"),
)

ACH_TEXT: dict[str, dict[str, object]] = {
    "pt": {
        "title": "Conquistas", "unlocked": "{n} de {total} desbloqueadas", "tiers": {"bronze": "Bronze", "silver": "Prata", "gold": "Ouro"},
        "locked": "Bloqueada", "next": "próx. {v}", "max": "nível máximo",
        "titles": {"rpg": "Salão dos Troféus", "arcade": "TROFÉUS", "scifi_hud": "CONDECORAÇÕES", "tcg_card": "Estojo de Insígnias",
                   "football_manager": "TÍTULOS E PRÊMIOS", "anime": "Títulos do Caçador", "kawaii_pink": "Meus adesivos de conquista",
                   "neon_sunset": "CONQUISTAS // CIDADE"},
        "names": {"streak": "Em chamas", "stars": "Estrelado", "commits": "Mão na massa", "prs": "Colaborador",
                  "languages": "Poliglota", "veteran": "Veterano", "followers": "Influente", "active": "Constante"},
        "units": {"streak": "dias seguidos", "stars": "estrelas", "commits": "commits", "prs": "pull requests",
                  "languages": "linguagens", "veteran": "anos no GitHub", "followers": "seguidores", "active": "dias ativos no ano"},
    },
    "en": {
        "title": "Achievements", "unlocked": "{n} of {total} unlocked", "tiers": {"bronze": "Bronze", "silver": "Silver", "gold": "Gold"},
        "locked": "Locked", "next": "next {v}", "max": "max level",
        "titles": {"rpg": "Hall of Trophies", "arcade": "TROPHIES", "scifi_hud": "DECORATIONS", "tcg_card": "Badge Case",
                   "football_manager": "TITLES & AWARDS", "anime": "Hunter Titles", "kawaii_pink": "My achievement stickers",
                   "neon_sunset": "ACHIEVEMENTS // CITY"},
        "names": {"streak": "On fire", "stars": "Starstruck", "commits": "Hands-on", "prs": "Collaborator",
                  "languages": "Polyglot", "veteran": "Veteran", "followers": "Influencer", "active": "Steady"},
        "units": {"streak": "days in a row", "stars": "stars", "commits": "commits", "prs": "pull requests",
                  "languages": "languages", "veteran": "years on GitHub", "followers": "followers", "active": "active days this year"},
    },
    "de": {
        "title": "Erfolge", "unlocked": "{n} von {total} freigeschaltet", "tiers": {"bronze": "Bronze", "silver": "Silber", "gold": "Gold"},
        "locked": "Gesperrt", "next": "nächste {v}", "max": "Höchststufe",
        "titles": {"rpg": "Trophäenhalle", "arcade": "TROPHÄEN", "scifi_hud": "AUSZEICHNUNGEN", "tcg_card": "Abzeichen-Etui",
                   "football_manager": "TITEL & PREISE", "anime": "Titel des Jägers", "kawaii_pink": "Meine Erfolgs-Sticker",
                   "neon_sunset": "ERFOLGE // STADT"},
        "names": {"streak": "In Flammen", "stars": "Sternenreich", "commits": "Anpacker", "prs": "Mitwirkender",
                  "languages": "Polyglott", "veteran": "Veteran", "followers": "Einflussreich", "active": "Beständig"},
        "units": {"streak": "Tage am Stück", "stars": "Sterne", "commits": "Commits", "prs": "Pull Requests",
                  "languages": "Sprachen", "veteran": "Jahre auf GitHub", "followers": "Follower", "active": "aktive Tage im Jahr"},
    },
    "hi": {
        "title": "उपलब्धियाँ", "unlocked": "{total} में से {n} अनलॉक", "tiers": {"bronze": "कांस्य", "silver": "रजत", "gold": "स्वर्ण"},
        "locked": "लॉक", "next": "अगला {v}", "max": "अधिकतम स्तर",
        "titles": {"rpg": "ट्रॉफ़ी कक्ष", "arcade": "ट्रॉफ़ियाँ", "scifi_hud": "सम्मान पदक", "tcg_card": "बैज केस",
                   "football_manager": "ख़िताब और पुरस्कार", "anime": "शिकारी के ख़िताब", "kawaii_pink": "मेरे उपलब्धि स्टिकर",
                   "neon_sunset": "उपलब्धियाँ // शहर"},
        "names": {"streak": "धधकता", "stars": "सितारा", "commits": "मेहनती", "prs": "सहयोगी",
                  "languages": "बहुभाषी", "veteran": "अनुभवी", "followers": "प्रभावशाली", "active": "नियमित"},
        "units": {"streak": "लगातार दिन", "stars": "स्टार", "commits": "कमिट", "prs": "पुल रिक्वेस्ट",
                  "languages": "भाषाएँ", "veteran": "साल GitHub पर", "followers": "फ़ॉलोअर", "active": "साल में सक्रिय दिन"},
    },
    "zh": {
        "title": "成就", "unlocked": "已解锁 {n}/{total}", "tiers": {"bronze": "铜", "silver": "银", "gold": "金"},
        "locked": "未解锁", "next": "下一级 {v}", "max": "最高等级",
        "titles": {"rpg": "奖杯大厅", "arcade": "奖杯", "scifi_hud": "勋章", "tcg_card": "徽章收纳盒",
                   "football_manager": "冠军与荣誉", "anime": "猎人称号", "kawaii_pink": "我的成就贴纸", "neon_sunset": "成就 // 城市"},
        "names": {"streak": "火力全开", "stars": "群星闪耀", "commits": "实干家", "prs": "协作者",
                  "languages": "多语言者", "veteran": "老将", "followers": "影响力", "active": "持之以恒"},
        "units": {"streak": "连续天数", "stars": "星标", "commits": "提交", "prs": "拉取请求",
                  "languages": "种语言", "veteran": "年 GitHub 资历", "followers": "关注者", "active": "年内活跃天数"},
    },
    "ja": {
        "title": "実績", "unlocked": "{total} 個中 {n} 個解除", "tiers": {"bronze": "ブロンズ", "silver": "シルバー", "gold": "ゴールド"},
        "locked": "未解除", "next": "次 {v}", "max": "最高レベル",
        "titles": {"rpg": "トロフィーの間", "arcade": "トロフィー", "scifi_hud": "勲章", "tcg_card": "バッジケース",
                   "football_manager": "タイトルと受賞", "anime": "ハンターの称号", "kawaii_pink": "実績ステッカー", "neon_sunset": "実績 // シティ"},
        "names": {"streak": "燃えている", "stars": "星を集めし者", "commits": "職人", "prs": "協力者",
                  "languages": "マルチリンガル", "veteran": "ベテラン", "followers": "人気者", "active": "継続は力"},
        "units": {"streak": "連続日数", "stars": "スター", "commits": "コミット", "prs": "プルリクエスト",
                  "languages": "言語", "veteran": "年の GitHub 歴", "followers": "フォロワー", "active": "年間アクティブ日数"},
    },
}


def achievement_values(stats: UserStats) -> dict[str, int]:
    return {
        "streak": max(stats.longest_streak_days, stats.streak_days),
        "stars": stats.total_stars,
        "commits": stats.total_commits,
        "prs": stats.total_prs,
        "languages": len(stats.languages),
        "veteran": stats.account_age_years,
        "followers": stats.followers,
        "active": sum(1 for c in stats.calendar[-365:] if c > 0),
    }


def tier_of(value: int, limits: tuple[int, int, int]) -> int:
    """0 = locked, 1 = bronze, 2 = silver, 3 = gold."""
    return sum(1 for limit in limits if value >= limit)


def _short(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}".rstrip("0").rstrip(".") + "M"
    if n >= 10_000:
        return f"{n / 1000:.0f}k"
    if n >= 1000:
        return f"{n / 1000:.1f}".rstrip("0").rstrip(".") + "k"
    return str(n)


def _medal(theme_id: str, cx: float, cy: float, r: float, fill: str, edge: str) -> str:
    """Medal outline in the theme's shape: shield (rpg), hexagon (sci-fi, anime), diamond (cards), square (retro),
    trophy (football)."""
    if theme_id == "football_manager":
        # cup with two handles, a stem and a base; the bowl holds the glyph 
        bowl = (f"M{cx - 16},{cy - 21} H{cx + 16} V{cy - 8} C{cx + 16},{cy + 3} {cx + 8},{cy + 7} {cx},{cy + 7} "
                f"C{cx - 8},{cy + 7} {cx - 16},{cy + 3} {cx - 16},{cy - 8}z")
        handles = (f"M{cx - 16},{cy - 17} C{cx - 26},{cy - 17} {cx - 26},{cy - 2} {cx - 11},{cy + 1} "
                   f"M{cx + 16},{cy - 17} C{cx + 26},{cy - 17} {cx + 26},{cy - 2} {cx + 11},{cy + 1}")
        return (f'<path d="{handles}" fill="none" stroke="{edge}" stroke-width="3.2" stroke-linecap="round"/>'
                f'<path d="{bowl}" fill="{fill}" stroke="{edge}" stroke-width="2"/>'
                f'<rect x="{cx - 3}" y="{cy + 7}" width="6" height="7" fill="{edge}"/>'
                f'<rect x="{cx - 12}" y="{cy + 14}" width="24" height="7" rx="1.5" fill="{fill}" stroke="{edge}" stroke-width="2"/>')
    if theme_id == "rpg":
        d = (f"M{cx},{cy - r} L{cx + r * .9},{cy - r * .62} V{cy + r * .05} C{cx + r * .9},{cy + r * .6} {cx + r * .4},{cy + r * .9} "
             f"{cx},{cy + r * 1.05} C{cx - r * .4},{cy + r * .9} {cx - r * .9},{cy + r * .6} {cx - r * .9},{cy + r * .05} V{cy - r * .62}z")
        return f'<path d="{d}" fill="{fill}" stroke="{edge}" stroke-width="2"/>'
    if theme_id in ("scifi_hud", "anime"):
        pts = " ".join(f"{cx + r * x:.1f},{cy + r * y:.1f}" for x, y in ((0, -1), (.87, -.5), (.87, .5), (0, 1), (-.87, .5), (-.87, -.5)))
        return f'<polygon points="{pts}" fill="{fill}" stroke="{edge}" stroke-width="2"/>'
    if theme_id == "tcg_card":
        return (f'<polygon points="{cx},{cy - r * 1.08} {cx + r * 1.08},{cy} {cx},{cy + r * 1.08} {cx - r * 1.08},{cy}" '
                f'fill="{fill}" stroke="{edge}" stroke-width="2"/>')
    if theme_id in ("matrix_8bit", "arcade"):
        s = r * .9
        return f'<rect x="{cx - s:.1f}" y="{cy - s:.1f}" width="{2 * s:.1f}" height="{2 * s:.1f}" fill="{fill}" stroke="{edge}" stroke-width="2"/>'
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{edge}" stroke-width="2"/>'


ACH_COLS = 8  # one row: the card sits next to the mini-game, at half width
ACH_ROW = 108


def render_achievements(stats: UserStats, theme_id: str, opts: RenderOptions, height: int | None = None) -> str:
    """Eight medals in one row. ``height`` stretches the card (content centred) to match the mini-game beside it."""
    if theme_id == "tcg_card":
        return _render_badge_case(stats, opts, height)
    st = style_for(theme_id, opts.mode)
    tx = pick(ACH_TEXT, opts.lang)
    lang = opts.lang
    font = esc(st.font)
    pad = _inner_pad(theme_id)
    values = achievement_values(stats)
    natural = HEAD + 2 + ACH_ROW + 16 + (10 if theme_id in ("football_manager", "kawaii_pink") else 0)
    h = max(natural, height or 0)
    shift = (h - natural) / 2
    title = opts.custom_title or tx["titles"].get(theme_id) or tx["title"]
    skin = _skin(theme_id, "achievements")
    if skin.title:
        title = skin.title
    tiers = [tier_of(values[a.key], a.limits) for a in ACHIEVEMENTS]
    subtitle = f"@{stats.username} · " + tx["unlocked"].format(n=sum(1 for t in tiers if t), total=len(ACHIEVEMENTS))
    parts = _frame(theme_id, st, skin, h, title, subtitle, lang, live_badge=False)
    col_w = (W - 2 * pad) / ACH_COLS
    light = opts.mode == "light" and theme_id in ("fluent", "material", "kawaii_pink", "minimal")
    retro = theme_id in ("matrix_8bit",)
    name_size = 11 if st.font == MONO or st.upper else 12
    name_unit = _char_width(st, name_size) * (1.2 if st.upper and st.font != MONO else 1)  # capitals are wider
    for i, (ach, tier) in enumerate(zip(ACHIEVEMENTS, tiers)):
        cx = pad + i * col_w + col_w / 2
        top = HEAD + 2 + shift
        cy = top + 28
        value = values[ach.key]
        if tier:
            name = TIERS[tier - 1]
            fill, edge = TIER_COLORS[name]
            if retro:
                fill, edge = st.accent, st.sub
            glyph_color = "#1B1B1B" if not retro else "#050505"
            opacity = ""
        else:
            fill, edge = (st.border, st.border)
            glyph_color = st.bg
            opacity = ' opacity=".35"'
        g = [f'<g class="medal" style="animation-delay:{i * 0.08:.2f}s">', f"<g{opacity}>"]
        if tier == 3 and not retro:
            g.append(f'<circle class="glow" cx="{cx:.1f}" cy="{cy}" r="28" fill="{fill}" fill-opacity=".18"/>')
        g.append(_medal(theme_id, round(cx, 1), cy, 22, fill, edge))
        if theme_id == "football_manager":  # smaller glyph, inside the trophy's bowl
            g.append(f'<path transform="translate({cx - 8.8:.1f} {cy - 17.6}) scale(1.1)" d="{ach.glyph}" fill="{glyph_color}"/>')
        else:
            g.append(f'<path transform="translate({cx - 10.8:.1f} {cy - 10.8}) scale(1.35)" d="{ach.glyph}" fill="{glyph_color}"/>')
        g.append("</g>")
        for p in range(3):  # three pips: how many tiers are done
            px = cx - 12 + p * 12
            on = p < tier
            g.append(f'<circle cx="{px:.1f}" cy="{top + 58}" r="3.2" fill="{fill if on else "none"}" stroke="{edge if on else st.border}" '
                     f'stroke-opacity="{1 if on else .6}"/>')
        label = tx["names"][ach.key]
        width = col_w - 6
        g.append(f'<text x="{cx:.1f}" y="{top + 77}" text-anchor="middle" font-family="{font}" font-size="{name_size}" font-weight="700" '
                 f'fill="{st.text}">{esc(fit(label.upper() if st.upper else label, (width - 4) / name_unit))}</text>')
        g.append(f'<text x="{cx:.1f}" y="{top + 91}" text-anchor="middle" font-family="{font}" font-size="10" fill="{st.sub}">'
                 f'{esc(fit(f"{_short(value)} {tx['units'][ach.key]}", width / _char_width(st, 10)))}</text>')
        status = tx["tiers"][TIERS[tier - 1]] if tier else tx["locked"]
        nxt = f" → {_short(ach.limits[tier])}" if tier < 3 else " ★"
        tier_color = (TIER_COLORS[TIERS[tier - 1]][1 if light else 0] if tier and not retro else st.accent if tier else st.sub)
        g.append(f'<text x="{cx:.1f}" y="{top + 105}" text-anchor="middle" font-family="{font}" font-size="10" font-weight="700" '
                 f'fill="{tier_color}">{esc(fit(status + nxt, width / _char_width(st, 10)))}</text>')
        g.append("</g>")
        parts.append("".join(g))
    style = ("@keyframes pop{from{opacity:0;transform:scale(.6)}to{opacity:1;transform:scale(1)}}"
             ".medal{animation:pop .5s cubic-bezier(.3,1.4,.6,1) both;transform-box:fill-box;transform-origin:center}"
             "@keyframes glow{0%,100%{opacity:.35}50%{opacity:1}}.glow{animation:glow 2.4s ease-in-out infinite}"
             "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}.blink{animation:blink 1s steps(1) infinite}"
             "@keyframes sweep{from{transform:translateY(0)}to{transform:translateY(" + f"{h - HEAD - 6}px" + ")}}"
             ".sweep{animation:sweep 4s linear infinite}")
    desc = "; ".join(f"{tx['names'][a.key]}: {tx['tiers'][TIERS[t - 1]] if t else tx['locked']}" for a, t in zip(ACHIEVEMENTS, tiers))
    return svg_document(W, h, "".join(parts), style=style, title=title, desc=desc)


# ------------------------------------------------------------------------- War Cards: badge case

# One metal and one shape per achievement, like a case of collectible badges: (light, dark, shape).
INSIGNIA = {
    "streak": ("#FDBA74", "#B91C1C", "flame"),
    "stars": ("#FEF08A", "#CA8A04", "burst"),
    "commits": ("#E2E8F0", "#475569", "gear"),
    "prs": ("#86EFAC", "#15803D", "leaf"),
    "languages": ("#E9D5FF", "#7E22CE", "crystal"),
    "veteran": ("#F5D0A9", "#92400E", "shield"),
    "followers": ("#FBCFE8", "#BE185D", "heart"),
    "active": ("#BAE6FD", "#1D4ED8", "orb"),
}
TIER_RING = {1: "#CD7F32", 2: "#D9DEE6", 3: "#FFD54A"}


def _insignia_path(shape: str, cx: float, cy: float, r: float) -> str:
    """Outline of an insignia (original geometric shapes, no existing badge reproduced)."""
    def poly(points):
        return "M" + " L".join(f"{cx + r * x:.1f},{cy + r * y:.1f}" for x, y in points) + "z"

    def ring(n, inner, start=-90.0):
        from math import cos, radians, sin
        pts = []
        for i in range(2 * n):
            a = radians(start + i * 180 / n)
            k = 1 if i % 2 == 0 else inner
            pts.append((k * cos(a), k * sin(a)))
        return poly(pts)

    def c(*xy):
        return " ".join(f"{cx + r * x:.1f},{cy + r * y:.1f}" for x, y in zip(xy[::2], xy[1::2]))

    if shape == "flame":
        return (f"M{c(0, -1.08)} C{c(.35, -.5, .95, -.15, .9, .35)} C{c(.85, .85, .4, 1, 0, 1)} "
                f"C{c(-.4, 1, -.85, .85, -.9, .35)} C{c(-.95, -.15, -.35, -.5, 0, -1.08)}z")
    if shape == "burst":
        return ring(8, .62)
    if shape == "gear":
        return ring(12, .8, -90 + 7.5)
    if shape == "leaf":
        return f"M{c(-.85, .85)} C{c(-1, -.35, -.35, -1, .92, -.92)} C{c(1, .35, .35, 1, -.85, .85)}z"
    if shape == "crystal":
        return poly(((0, -1.05), (.9, -.52), (.9, .52), (0, 1.05), (-.9, .52), (-.9, -.52)))
    if shape == "shield":
        return (f"M{c(0, -1)} L{c(.9, -.62)} V{cy + r * .05:.1f} C{c(.9, .6, .4, .9, 0, 1.05)} "
                f"C{c(-.4, .9, -.9, .6, -.9, .05)} V{cy - r * .62:.1f}z")
    if shape == "heart":
        return f"M{c(0, .98)} C{c(-1.35, .05, -.78, -1.1, 0, -.42)} C{c(.78, -1.1, 1.35, .05, 0, .98)}z"
    return f"M{cx - r:.1f},{cy:.1f} a{r},{r} 0 1 0 {2 * r},0 a{r},{r} 0 1 0 {-2 * r},0z"


def _render_badge_case(stats: UserStats, opts: RenderOptions, height: int | None) -> str:
    """War Cards: a holo-foil card holding a velvet case with eight collectible insignias, one shape and metal each."""
    from .tcg_card import SANS, SERIF, _sparkle

    tx = pick(ACH_TEXT, opts.lang)
    values = achievement_values(stats)
    tiers = [tier_of(values[a.key], a.limits) for a in ACHIEVEMENTS]
    unlocked = sum(1 for t in tiers if t)
    natural = 204
    h = max(natural, height or 0)
    shift = (h - natural) / 2
    title = opts.custom_title or tx["titles"]["tcg_card"]
    serif, sans = esc(SERIF), esc(SANS)
    defs = ['<linearGradient id="bfoil" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FF5F6D"/>'
            '<stop offset=".18" stop-color="#FFC371"/><stop offset=".34" stop-color="#FFF6A5"/><stop offset=".5" stop-color="#7CF5C7"/>'
            '<stop offset=".66" stop-color="#6EC8FF"/><stop offset=".82" stop-color="#B28CFF"/><stop offset="1" stop-color="#FF8AD8"/></linearGradient>',
            '<linearGradient id="bshine" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset=".5" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>',
            '<radialGradient id="velvet" cx=".5" cy=".35" r=".8"><stop offset="0" stop-color="#2A1650"/>'
            '<stop offset="1" stop-color="#120A24"/></radialGradient>',
            '<radialGradient id="slot" cx=".5" cy=".4" r=".6"><stop offset="0" stop-color="#0B0716"/>'
            '<stop offset="1" stop-color="#1F1238"/></radialGradient>',
            '<radialGradient id="borb" cx=".35" cy=".35" r=".7"><stop offset="0" stop-color="#BFDBFE"/>'
            '<stop offset=".6" stop-color="#2563EB"/><stop offset="1" stop-color="#1E1B4B"/></radialGradient>',
            f'<clipPath id="bclip"><rect width="{W}" height="{h}" rx="18"/></clipPath>']
    for key, (light, dark, _) in INSIGNIA.items():
        defs.append(f'<linearGradient id="m_{key}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF"/>'
                    f'<stop offset=".22" stop-color="{light}"/><stop offset=".7" stop-color="{dark}"/>'
                    f'<stop offset="1" stop-color="{light}"/></linearGradient>')
    parts = [f"<defs>{''.join(defs)}</defs>",
             # holo foil frame with a moving shine, dark panel inside
             f'<rect width="{W}" height="{h}" rx="18" fill="url(#bfoil)"/>',
             f'<g clip-path="url(#bclip)"><g class="holo"><rect x="0" y="-20" width="220" height="{h + 40}" fill="url(#bshine)" '
             'transform="skewX(-20)"/></g></g>',
             f'<rect x="9" y="9" width="{W - 18}" height="{h - 18}" rx="12" fill="#141729"/>',
             f'<rect x="9" y="9" width="{W - 18}" height="{h - 18}" rx="12" fill="none" stroke="#FDE68A" stroke-opacity=".55" stroke-width="1.5"/>']
    # name bar, like the top of the card: title on the left, collected count in an energy orb on the right
    top = 18 + shift
    parts.append(f'<rect x="22" y="{top}" width="{W - 44}" height="34" rx="9" fill="#1B1530" stroke="#F59E0B" stroke-width="2"/>')
    parts.append(f'<text x="38" y="{top + 23}" font-family="{serif}" font-size="19" font-weight="700" fill="#F8FAFC">'
                 f'{esc(fit(title, 34))}</text>')
    count = tx["unlocked"].format(n=unlocked, total=len(ACHIEVEMENTS))
    parts.append(f'<text x="{W - 72}" y="{top + 22}" text-anchor="end" font-family="{sans}" font-size="11.5" fill="#CBD5E1">'
                 f'@{esc(stats.username)} · {esc(fit(count, 30))}</text>')
    parts.append(f'<circle class="orb" cx="{W - 46}" cy="{top + 17}" r="15" fill="url(#borb)" stroke="#BFDBFE" stroke-width="2"/>'
                 f'<text x="{W - 46}" y="{top + 22}" text-anchor="middle" font-family="{sans}" font-size="13" font-weight="800" '
                 f'fill="#FFFFFF">{unlocked}</text>')
    # velvet case
    case_y = top + 44
    parts.append(f'<rect x="22" y="{case_y}" width="{W - 44}" height="{natural - 18 - 44 - 14}" rx="10" fill="url(#velvet)" '
                 'stroke="#B45309" stroke-width="1.5"/>')
    col_w = (W - 44) / len(ACHIEVEMENTS)
    name_unit = _char_width(style_for("tcg_card", "dark"), 11.5)
    for i, (ach, tier) in enumerate(zip(ACHIEVEMENTS, tiers)):
        cx = round(22 + i * col_w + col_w / 2, 1)
        cy = case_y + 33
        light, dark, shape = INSIGNIA[ach.key]
        g = [f'<g class="medal" style="animation-delay:{i * 0.08:.2f}s">']
        ring = TIER_RING.get(tier, "#3B2F5C")
        if tier == 3:
            g.append(f'<circle class="glow" cx="{cx}" cy="{cy}" r="30" fill="#FFD54A" fill-opacity=".22"/>')
        g.append(f'<circle cx="{cx}" cy="{cy}" r="25" fill="url(#slot)" stroke="{ring}" stroke-width="{3 if tier else 1.5}"/>')
        path = _insignia_path(shape, cx, cy, 17)
        if tier:
            g.append(f'<path d="{path}" fill="url(#m_{ach.key})" stroke="{dark}" stroke-width="1.6" stroke-linejoin="round"/>')
            g.append(f'<ellipse cx="{cx - 5}" cy="{cy - 8}" rx="6" ry="3" fill="#FFFFFF" fill-opacity=".55" transform="rotate(-30 {cx - 5} {cy - 8})"/>')
            g.append(f'<path transform="translate({cx - 7.2:.1f} {cy - 6.2:.1f}) scale(.9)" d="{ach.glyph}" fill="#FFFFFF" '
                     f'stroke="{dark}" stroke-width=".8" paint-order="stroke"/>')
            if tier == 3:
                g.append(_sparkle(cx + 18, cy - 18, 6, 0.3 + i * 0.2))
        else:  # empty slot: the badge's silhouette, still to be won
            g.append(f'<path d="{path}" fill="#2A2145" stroke="#4C3F73" stroke-width="1.2" stroke-dasharray="3 2"/>')
        # tier stars under the slot
        for p in range(3):
            on = p < tier
            g.append(f'<text x="{cx - 11 + p * 11:.1f}" y="{cy + 39}" text-anchor="middle" font-family="{sans}" font-size="10" '
                     f'fill="{TIER_RING[tier] if on else "#4C3F73"}">★</text>')
        label = tx["names"][ach.key]
        g.append(f'<text x="{cx}" y="{cy + 55}" text-anchor="middle" font-family="{serif}" font-size="11.5" font-weight="700" '
                 f'fill="#F8FAFC">{esc(fit(label, (col_w - 6) / name_unit))}</text>')
        status = tx["tiers"][TIERS[tier - 1]] if tier else tx["locked"]
        nxt = f" → {_short(ach.limits[tier])}" if tier < 3 else " ★"
        g.append(f'<text x="{cx}" y="{cy + 68}" text-anchor="middle" font-family="{sans}" font-size="9.5" fill="#CBD5E1">'
                 f'{esc(fit(f"{_short(values[ach.key])} {tx['units'][ach.key]}", (col_w - 4) / 5.2))}</text>')
        g.append(f'<text x="{cx}" y="{cy + 81}" text-anchor="middle" font-family="{sans}" font-size="9.5" font-weight="700" '
                 f'fill="{TIER_RING[tier] if tier else "#94A3B8"}">{esc(fit(status + nxt, (col_w - 4) / 5.4))}</text>')
        g.append("</g>")
        parts.append("".join(g))
    # a few sparkles on the foil
    for x, y, r, d in ((14, 30, 5, 0.0), (786, 40, 5, 0.8), (10, h - 40, 4, 1.4), (790, h - 30, 6, 0.4), (400, 5, 4, 1.1), (600, h - 5, 4, 1.8)):
        parts.append(_sparkle(x, y, r, d))
    style = ("@keyframes pop{from{opacity:0;transform:scale(.6)}to{opacity:1;transform:scale(1)}}"
             ".medal{animation:pop .5s cubic-bezier(.3,1.4,.6,1) both;transform-box:fill-box;transform-origin:center}"
             "@keyframes glow{0%,100%{opacity:.35}50%{opacity:1}}.glow{animation:glow 2.4s ease-in-out infinite}"
             ".holo{animation:holo 4s linear infinite}@keyframes holo{from{transform:translateX(-300px)}to{transform:translateX(1000px)}}"
             ".orb{transform-box:fill-box;transform-origin:center;animation:orb 2.4s ease-in-out infinite}@keyframes orb{50%{transform:scale(1.08)}}"
             ".tw{transform-box:fill-box;transform-origin:center;animation:tw 2.6s ease-in-out infinite both}"
             "@keyframes tw{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.25;transform:scale(.55)}}")
    desc = "; ".join(f"{tx['names'][a.key]}: {tx['tiers'][TIERS[t - 1]] if t else tx['locked']}" for a, t in zip(ACHIEVEMENTS, tiers))
    return svg_document(W, h, "".join(parts), style=style, title=title, desc=desc)


__all__ = ["TECHS", "ACHIEVEMENTS", "catalog", "parse_stack", "render_stack", "render_achievements", "achievement_values",
           "tier_of"]
