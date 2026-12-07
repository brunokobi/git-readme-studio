"""Minimal: a clean, recruiter-friendly profile card.

Plain words instead of game metaphors (commits, pull requests, top projects), one neutral palette,
generous white space and a single dark accent. Light by default, with a dark variant.
"""

import unicodedata
from dataclasses import dataclass
from datetime import date, timedelta

from ..i18n import fit as fit_units
from ..i18n import is_wide, pick, weekday_name
from ..models import UserStats
from .base import SANS, RenderOptions, Theme, archetype, esc, fit_name, fmt_compact, fmt_int, name_of, svg_document


@dataclass(frozen=True)
class Palette:
    bg: str
    border: str
    text: str
    sub: str
    faint: str
    track: str
    accent: str
    on_accent: str
    heat: tuple[str, str, str, str, str]
    brand: str = "#1F4E79"  # resume headings, headline and skill dots


LIGHT = Palette("#FFFFFF", "#E5E7EB", "#111827", "#6B7280", "#F3F4F6", "#E5E7EB", "#1E293B", "#FFFFFF",
                ("#EEF2F6", "#C7D2DE", "#8FA3B8", "#4B6584", "#1E293B"))
DARK = Palette("#0D1117", "#30363D", "#E6EDF3", "#8B949E", "#161B22", "#21262D", "#E6EDF3", "#0D1117",
               ("#161B22", "#21364D", "#2F5A85", "#4F86BF", "#9CC3EE"), "#79B8FF")

TEXT = {
    "en": {
        "summary_h": "PROFILE", "projects_h": "SELECTED PROJECTS", "skills_h": "SKILLS", "metrics_h": "KEY FIGURES",
        "activity_h": "ACTIVITY", "summary": "{years} years on GitHub, {repos} public repositories and {commits} commits, with {contrib} contributions in the last year.",
        "updated": "updated {d}",
        "languages": "LANGUAGES", "no_languages": "No language data yet", "metrics": "KEY METRICS",
        "labels": {"commits": "Commits", "prs": "Pull requests", "issues": "Issues", "stars": "Stars", "forks": "Forks",
                   "followers": "Followers", "activity": "This year", "streak": "Streak", "best": "Best streak",
                   "age": "Years"},
        "activity": "ACTIVITY · 12 WEEKS", "peak": "Peak day: {day} · {n} this year",
        "contrib": "{n} contributions this year", "no_activity": "No recent activity",
        "projects": "TOP 10 PROJECTS", "projects_short": "TOP PROJECTS", "no_projects": "No public repositories yet",
        "focus": "Focus: {area}",
        "areas": {"data": "Data & AI", "frontend": "Frontend", "backend": "Backend", "systems": "Systems",
                  "enterprise": "Enterprise software", "devops": "DevOps & Cloud", "mobile": "Mobile",
                  "general": "Software engineering"},
        "repos": "{n} repos", "commits": "commits", "footer": "{stars} stars · {followers} followers",
        "visitor": "Visit from {label}", "other": "Other", "hidden": "Hidden", "years_on": "{n} years on GitHub",
        "title": "GitHub profile of @{user}", "desc": "{name}: {commits} commits, {repos} repositories",
    },
    "pt": {
        "summary_h": "RESUMO PROFISSIONAL", "projects_h": "PROJETOS EM DESTAQUE", "skills_h": "COMPETÊNCIAS",
        "metrics_h": "INDICADORES", "activity_h": "ATIVIDADE",
        "summary": "{years} anos no GitHub, {repos} repositórios públicos e {commits} commits, com {contrib} contribuições no último ano.",
        "updated": "atualizado em {d}",
        "languages": "LINGUAGENS", "no_languages": "Sem dados de linguagem ainda", "metrics": "PRINCIPAIS MÉTRICAS",
        "labels": {"commits": "Commits", "prs": "Pull requests", "issues": "Issues", "stars": "Estrelas", "forks": "Forks",
                   "followers": "Seguidores", "activity": "Este ano", "streak": "Sequência", "best": "Recorde",
                   "age": "Anos"},
        "activity": "ATIVIDADE · 12 SEMANAS", "peak": "Dia de pico: {day} · {n} este ano",
        "contrib": "{n} contribuições este ano", "no_activity": "Sem atividade recente",
        "projects": "TOP 10 PROJETOS", "projects_short": "PRINCIPAIS PROJETOS",
        "no_projects": "Nenhum repositório público ainda", "focus": "Foco: {area}",
        "areas": {"data": "Dados e IA", "frontend": "Frontend", "backend": "Backend", "systems": "Sistemas",
                  "enterprise": "Software corporativo", "devops": "DevOps e Cloud", "mobile": "Mobile",
                  "general": "Engenharia de software"},
        "repos": "{n} repos", "commits": "commits", "footer": "{stars} estrelas · {followers} seguidores",
        "visitor": "Visita de {label}", "other": "Outra", "hidden": "Oculto", "years_on": "{n} anos no GitHub",
        "title": "Perfil do GitHub de @{user}", "desc": "{name}: {commits} commits, {repos} repositórios",
    },
    "de": {
        "summary_h": "PROFIL", "projects_h": "AUSGEWÄHLTE PROJEKTE", "skills_h": "KENNTNISSE", "metrics_h": "KENNZAHLEN",
        "activity_h": "AKTIVITÄT",
        "summary": "{years} Jahre auf GitHub, {repos} öffentliche Repositories und {commits} Commits, mit {contrib} Beiträgen im letzten Jahr.",
        "updated": "aktualisiert {d}",
        "languages": "SPRACHEN", "no_languages": "Noch keine Sprachdaten", "metrics": "KENNZAHLEN",
        "labels": {"commits": "Commits", "prs": "Pull Requests", "issues": "Issues", "stars": "Sterne", "forks": "Forks",
                   "followers": "Follower", "activity": "Dieses Jahr", "streak": "Serie", "best": "Beste Serie",
                   "age": "Jahre"},
        "activity": "AKTIVITÄT · 12 WOCHEN", "peak": "Spitzentag: {day} · {n} dieses Jahr",
        "contrib": "{n} Beiträge dieses Jahr", "no_activity": "Keine aktuelle Aktivität",
        "projects": "TOP-10-PROJEKTE", "projects_short": "TOP-PROJEKTE",
        "no_projects": "Noch keine öffentlichen Repositories", "focus": "Schwerpunkt: {area}",
        "areas": {"data": "Daten & KI", "frontend": "Frontend", "backend": "Backend", "systems": "Systeme",
                  "enterprise": "Unternehmenssoftware", "devops": "DevOps & Cloud", "mobile": "Mobile",
                  "general": "Softwareentwicklung"},
        "repos": "{n} Repos", "commits": "Commits", "footer": "{stars} Sterne · {followers} Follower",
        "visitor": "Besuch aus {label}", "other": "Andere", "hidden": "Verborgen", "years_on": "{n} Jahre auf GitHub",
        "title": "GitHub-Profil von @{user}", "desc": "{name}: {commits} Commits, {repos} Repositories",
    },
    "hi": {
        "summary_h": "सारांश", "projects_h": "चुनिंदा प्रोजेक्ट", "skills_h": "कौशल", "metrics_h": "मुख्य आँकड़े",
        "activity_h": "गतिविधि",
        "summary": "GitHub पर {years} वर्ष, {repos} सार्वजनिक रिपॉज़िटरी और {commits} कमिट, पिछले साल {contrib} योगदान।",
        "updated": "अपडेट {d}",
        "languages": "भाषाएँ", "no_languages": "अभी भाषा डेटा नहीं", "metrics": "मुख्य मेट्रिक्स",
        "labels": {"commits": "कमिट", "prs": "पुल रिक्वेस्ट", "issues": "इश्यू", "stars": "स्टार", "forks": "फ़ोर्क",
                   "followers": "फ़ॉलोअर", "activity": "इस साल", "streak": "स्ट्रीक", "best": "सर्वश्रेष्ठ स्ट्रीक",
                   "age": "वर्ष"},
        "activity": "गतिविधि · 12 हफ़्ते", "peak": "सबसे सक्रिय दिन: {day} · इस साल {n}",
        "contrib": "इस साल {n} योगदान", "no_activity": "हाल में कोई गतिविधि नहीं",
        "projects": "टॉप 10 प्रोजेक्ट", "projects_short": "मुख्य प्रोजेक्ट",
        "no_projects": "अभी कोई सार्वजनिक रिपॉज़िटरी नहीं", "focus": "फ़ोकस: {area}",
        "areas": {"data": "डेटा और AI", "frontend": "फ्रंटएंड", "backend": "बैकएंड", "systems": "सिस्टम्स",
                  "enterprise": "एंटरप्राइज़ सॉफ़्टवेयर", "devops": "DevOps और क्लाउड", "mobile": "मोबाइल",
                  "general": "सॉफ़्टवेयर इंजीनियरिंग"},
        "repos": "{n} रिपो", "commits": "कमिट", "footer": "{stars} स्टार · {followers} फ़ॉलोअर",
        "visitor": "{label} से विज़िट", "other": "अन्य", "hidden": "छिपा हुआ", "years_on": "GitHub पर {n} वर्ष",
        "title": "@{user} की GitHub प्रोफ़ाइल", "desc": "{name}: {commits} कमिट, {repos} रिपॉज़िटरी",
    },
    "zh": {
        "summary_h": "个人简介", "projects_h": "精选项目", "skills_h": "技能", "metrics_h": "关键数据", "activity_h": "活动",
        "summary": "在 GitHub 上 {years} 年，{repos} 个公开仓库、{commits} 次提交，过去一年 {contrib} 次贡献。",
        "updated": "更新于 {d}",
        "languages": "编程语言", "no_languages": "暂无语言数据", "metrics": "关键指标",
        "labels": {"commits": "提交", "prs": "拉取请求", "issues": "议题", "stars": "星标", "forks": "复刻",
                   "followers": "关注者", "activity": "今年", "streak": "连续", "best": "最长连续", "age": "年"},
        "activity": "活动 · 12 周", "peak": "高峰日：{day} · 今年 {n}", "contrib": "今年 {n} 次贡献",
        "no_activity": "近期无活动", "projects": "前 10 个项目", "projects_short": "主要项目",
        "no_projects": "暂无公开仓库", "focus": "方向：{area}",
        "areas": {"data": "数据与 AI", "frontend": "前端", "backend": "后端", "systems": "系统", "enterprise": "企业软件",
                  "devops": "DevOps 与云", "mobile": "移动端", "general": "软件工程"},
        "repos": "{n} 个仓库", "commits": "次提交", "footer": "{stars} 星标 · {followers} 关注者",
        "visitor": "来自 {label} 的访问", "other": "其他", "hidden": "已隐藏", "years_on": "GitHub 上 {n} 年",
        "title": "@{user} 的 GitHub 主页", "desc": "{name}：{commits} 次提交，{repos} 个仓库",
    },
    "ja": {
        "summary_h": "概要", "projects_h": "主なプロジェクト", "skills_h": "スキル", "metrics_h": "主要指標", "activity_h": "アクティビティ",
        "summary": "GitHub 歴 {years} 年、公開リポジトリ {repos}、コミット {commits}、過去1年の貢献 {contrib}。",
        "updated": "更新 {d}",
        "languages": "言語", "no_languages": "言語データはまだありません", "metrics": "主要指標",
        "labels": {"commits": "コミット", "prs": "プルリクエスト", "issues": "イシュー", "stars": "スター", "forks": "フォーク",
                   "followers": "フォロワー", "activity": "今年", "streak": "連続", "best": "最長連続", "age": "年"},
        "activity": "アクティビティ · 12週", "peak": "ピーク: {day} · 今年 {n}", "contrib": "今年の貢献 {n}",
        "no_activity": "最近のアクティビティなし", "projects": "トップ10プロジェクト", "projects_short": "主なプロジェクト",
        "no_projects": "公開リポジトリはまだありません", "focus": "専門: {area}",
        "areas": {"data": "データ & AI", "frontend": "フロントエンド", "backend": "バックエンド", "systems": "システム",
                  "enterprise": "エンタープライズ", "devops": "DevOps & クラウド", "mobile": "モバイル",
                  "general": "ソフトウェア開発"},
        "repos": "{n} リポジトリ", "commits": "コミット", "footer": "スター {stars} · フォロワー {followers}",
        "visitor": "{label} からの訪問", "other": "その他", "hidden": "非表示", "years_on": "GitHub 歴 {n} 年",
        "title": "@{user} の GitHub プロフィール", "desc": "{name}: コミット {commits}、リポジトリ {repos}",
    },
}

NO_SPACING = ("hi", "zh", "ja")

STYLE = (
    f".s{{font-family:{SANS}}}"
    ".grow{transform-box:fill-box;transform-origin:left;animation:grow .9s ease-out both}"
    "@keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
    ".fade{animation:fade .5s ease-out both}@keyframes fade{from{opacity:0}to{opacity:1}}"
)


def palette(mode: str) -> Palette:
    return LIGHT if mode == "light" else DARK


def _ls(lang: str, value: float) -> str:
    return "" if lang in NO_SPACING else f' letter-spacing="{value:g}"'


def _px(text: str, size: float, bold: bool = False) -> float:
    """Approximate width of sans text; CJK a full em, combining marks nothing."""
    em = 0.0
    for ch in text:
        if unicodedata.category(ch) == "Mn":
            continue
        if is_wide(ch):
            em += 1.0
        elif "ऀ" <= ch <= "ॿ":
            em += 0.7
        elif ch in "MWmw@%#&":
            em += 0.9
        elif ch in "iljI.,:;'|!() ":
            em += 0.3
        elif ch.isupper() or ch.isdigit():
            em += 0.66
        else:
            em += 0.55
    return em * size * (1.06 if bold else 1)


def _day(index: int, lang: str) -> str:
    """Short weekday for the heatmap rows: three letters, or the last glyph in Chinese (周一 -> 一)."""
    name = weekday_name(index, lang)
    return name[-1] if lang == "zh" else name[:3]


def _fit(text: str | None, max_px: float, size: float, bold: bool = False) -> str:
    text = " ".join((text or "").split())
    if _px(text, size, bold) <= max_px:
        return text
    while len(text) > 1 and _px(text + "…", size, bold) > max_px:
        text = text[:-1]
    return text.rstrip() + "…"


def _wrap(text: str, max_px: float, size: float, lines: int) -> list[str]:
    """Break text into at most ``lines`` lines of ``max_px``; words for spaced scripts, characters for CJK."""
    text = " ".join((text or "").split())
    tokens = text.split(" ") if " " in text else list(text)
    joiner = " " if " " in text else ""
    out: list[str] = []
    current = ""
    for i, token in enumerate(tokens):
        trial = f"{current}{joiner}{token}" if current else token
        if _px(trial, size) <= max_px:
            current = trial
            continue
        out.append(current)
        current = token
        if len(out) == lines:
            out[-1] = _fit(out[-1] + joiner + joiner.join(tokens[i:]), max_px, size)
            return out
    if current:
        out.append(current)
    return out[:lines]


class MinimalTheme(Theme):
    id = "minimal"
    name = "Minimal"
    group = "corporate"
    description = ("Currículo de uma página, pensado para recrutadores: nome, área e contato no topo, resumo profissional, "
                   "projetos em destaque e, na lateral, competências, indicadores e atividade. Claro por padrão, com versão escura.")
    modes = ("light", "dark")
    default_mode = "light"
    layouts = ("compact", "full")

    width = 800
    height = 440

    # ------------------------------------------------------------------ pieces
    # A résumé on one page: header with name, headline and contact line; a main column (profile summary,
    # projects written like jobs, the highlight right-aligned where a résumé puts the dates) and a tinted
    # sidebar (skills with level dots, key figures with dotted leaders, recent activity).

    MAIN_X, MAIN_R = 40, 468
    SIDE_X, SIDE_R = 508, 760

    def _heading(self, x: float, y: float, right: float, text: str, p: Palette, lang: str) -> str:
        size = 11 if lang in NO_SPACING else 11.5
        return (f'<text x="{x}" y="{y}" class="s" font-size="{size}" font-weight="700" fill="{p.brand}"{_ls(lang, 1.6)}>'
                f'{esc(_fit(text, right - x, 12.5, True))}</text>'
                f'<line x1="{x}" y1="{y + 7}" x2="{right}" y2="{y + 7}" stroke="{p.brand}" stroke-opacity=".35" stroke-width="1"/>')

    def _header(self, stats: UserStats, opts: RenderOptions, tx: dict, p: Palette, compact: bool) -> tuple[str, float]:
        w = self.width
        out = [f'<clipPath id="mtop"><rect x="1" y="1" width="{w - 2}" height="40" rx="16"/></clipPath>'
               f'<rect x="1" y="1" width="{w - 2}" height="6" fill="{p.brand}" clip-path="url(#mtop)"/>']
        r = 34 if compact else 46
        cx, cy = w - 40 - r, (30 if compact else 34) + r
        if opts.show("avatar") and stats.avatar_b64:
            out.append(f'<clipPath id="mav"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
                       f'<image href="{esc(stats.avatar_b64)}" x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}" '
                       'clip-path="url(#mav)" preserveAspectRatio="xMidYMid slice"/>'
                       f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{p.border}" stroke-width="2"/>')
        else:  # initials in a circle, as résumé templates do without a photo
            initials = "".join(part[0] for part in (stats.display_name or stats.username).split()[:2]).upper()
            out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{p.faint}" stroke="{p.border}" stroke-width="2"/>'
                       f'<text x="{cx}" y="{cy + r * .3:.1f}" text-anchor="middle" class="s" font-size="{r * .8:.0f}" '
                       f'font-weight="700" fill="{p.brand}">{esc(initials)}</text>')
        room = cx - r - 60
        y = 66 if compact else 76
        out.append(f'<text x="40" y="{y}" class="s"{fit_name(name_of(stats), room, 28 if compact else 32, bold=True)} '
                   f'font-weight="700" fill="{p.text}">{esc(name_of(stats))}</text>')
        headline = tx["areas"][archetype(stats)]
        if opts.custom_title:
            headline = f"{opts.custom_title} · {headline}"
        out.append(f'<text x="40" y="{y + 25}" class="s" font-size="15" font-weight="600" fill="{p.brand}">'
                   f'{esc(_fit(headline, room, 15, True))}</text>')
        bits = [f"github.com/{stats.username}"]
        if stats.location:
            bits.append(fit_units(stats.location, 26))
        if stats.company:
            bits.append(fit_units(stats.company, 20))
        if opts.show("age"):
            bits.append(tx["years_on"].format(n=stats.account_age_years))
        out.append(f'<text x="40" y="{y + 47}" class="s" font-size="12.5" fill="{p.sub}">{esc(_fit("  ·  ".join(bits), room, 12.5))}</text>')
        bottom = max(y + 66, cy + r + 18)
        out.append(f'<line x1="40" y1="{bottom}" x2="{w - 40}" y2="{bottom}" stroke="{p.border}"/>')
        return "".join(out), bottom

    def _summary(self, stats: UserStats, opts: RenderOptions, tx: dict, p: Palette, y: float, lines: int) -> tuple[str, float]:
        x, right, lang = self.MAIN_X, self.MAIN_R, opts.lang
        out = [self._heading(x, y, right, tx["summary_h"], p, lang)]
        text = tx["summary"].format(years=stats.account_age_years, repos=fmt_int(stats.public_repos),
                                    commits=fmt_compact(stats.total_commits), contrib=fmt_compact(stats.contributions_last_year))
        if stats.bio:
            text = " ".join(stats.bio.split()).rstrip(".") + ". " + text
        ty = y + 28
        for line in _wrap(text, right - x, 13, lines):
            out.append(f'<text x="{x}" y="{ty}" class="s fade" font-size="13" fill="{p.text}">{esc(line)}</text>')
            ty += 19
        return "".join(out), ty + 6

    def _projects(self, stats: UserStats, opts: RenderOptions, tx: dict, p: Palette, y: float, count: int,
                  limit: float = 0) -> tuple[str, float]:
        """Up to ``count`` projects; with ``limit``, only as many as fit above that line (at least three)."""
        x, right, lang = self.MAIN_X, self.MAIN_R, opts.lang
        out = [self._heading(x, y, right, tx["projects_h"], p, lang)]
        repos = stats.top_repos[:count]
        ty = y + 30
        if not repos:
            out.append(f'<text x="{x}" y="{ty}" class="s" font-size="13" fill="{p.sub}">{esc(tx["no_projects"])}</text>')
            return "".join(out), ty + 16
        for i, repo in enumerate(repos):
            stars = f"★ {fmt_compact(repo.stars)}"
            meta = [repo.primary_language or tx["other"], f"⑂ {fmt_compact(repo.forks)}"]
            if repo.updated_at[:7].count("-") == 1:
                yr, mo = repo.updated_at[:4], repo.updated_at[5:7]
                meta.append(tx["updated"].format(d=f"{yr}/{mo}" if lang in ("zh", "ja") else f"{mo}/{yr}"))
            star_w = _px(stars, 13, True)
            block = [f'<g class="fade" style="animation-delay:{0.1 + 0.05 * i:.2f}s">',
                     f'<circle cx="{x + 4}" cy="{ty - 4.5}" r="3.5" fill="{esc(repo.language_color)}"/>',
                     f'<text x="{x + 14}" y="{ty}" class="s" font-size="14" font-weight="700" fill="{p.text}">'
                     f'{esc(_fit(repo.name, right - x - 30 - star_w, 14, True))}</text>',
                     f'<text x="{right}" y="{ty}" text-anchor="end" class="s" font-size="13" font-weight="700" fill="{p.text}">{esc(stars)}</text>',
                     f'<text x="{x + 14}" y="{ty + 16}" class="s" font-size="11.5" font-style="italic" fill="{p.sub}">'
                     f'{esc(_fit(" · ".join(meta), right - x - 14, 11.5))}</text>']
            step = 56 if repo.description else 40
            if limit and i >= 3 and ty + step - 16 > limit:
                break
            if repo.description:
                block.append(f'<text x="{x + 14}" y="{ty + 33}" class="s" font-size="12.5" fill="{p.text}">'
                             f'{esc(_fit(repo.description, right - x - 14, 12.5))}</text>')
            block.append("</g>")
            out.append("".join(block))
            ty += step
        return "".join(out), ty - 10

    def _skills(self, stats: UserStats, opts: RenderOptions, tx: dict, p: Palette, y: float) -> tuple[str, float]:
        x, right, lang = self.SIDE_X, self.SIDE_R, opts.lang
        out = [self._heading(x, y, right, tx["skills_h"], p, lang)]
        ty = y + 30
        if not opts.show("languages") or not stats.languages:
            note = tx["hidden"] if not opts.show("languages") else tx["no_languages"]
            out.append(f'<text x="{x}" y="{ty}" class="s" font-size="12.5" fill="{p.sub}">{esc(_fit(note, right - x, 12.5))}</text>')
            return "".join(out), ty + 16
        top = max(lng.percentage for lng in stats.languages[:5]) or 1
        for i, lng in enumerate(stats.languages[:5]):
            level = max(1, round(5 * lng.percentage / top))
            dots = "".join(f'<circle cx="{right - 62 + d * 13}" cy="{ty - 4.5}" r="4.2" fill="{p.brand if d < level else p.track}"/>'
                           for d in range(5))
            out.append(f'<g class="fade" style="animation-delay:{0.06 * i:.2f}s">'
                       f'<text x="{x}" y="{ty}" class="s" font-size="13" font-weight="600" fill="{p.text}">'
                       f'{esc(_fit(lng.name, right - x - 112, 13, True))}</text>'
                       f'<text x="{right - 74}" y="{ty}" text-anchor="end" class="s" font-size="11" fill="{p.sub}">'
                       f'{lng.percentage:.0f}%</text>{dots}</g>')
            ty += 22
        return "".join(out), ty - 4

    def _figures(self, stats: UserStats, opts: RenderOptions, tx: dict, p: Palette, y: float, limit: int) -> tuple[str, float]:
        x, right, lang = self.SIDE_X, self.SIDE_R, opts.lang
        lb = tx["labels"]
        items = [("commits", lb["commits"], stats.total_commits), ("prs", lb["prs"], stats.total_prs),
                 ("issues", lb["issues"], stats.total_issues), ("stars", lb["stars"], stats.total_stars),
                 ("forks", lb["forks"], stats.total_forks), ("followers", lb["followers"], stats.followers),
                 ("repos", tx["repos"].format(n="").strip().capitalize(), stats.public_repos),
                 ("activity", lb["activity"], stats.contributions_last_year), ("streak", lb["best"], stats.longest_streak_days)]
        items = [i for i in items if opts.show(i[0])][:limit]
        out = [self._heading(x, y, right, tx["metrics_h"], p, lang)]
        ty = y + 30
        if not items:
            out.append(f'<text x="{x}" y="{ty}" class="s" font-size="12.5" fill="{p.sub}">{esc(tx["hidden"])}</text>')
            return "".join(out), ty + 16
        for i, (_, label, value) in enumerate(items):
            v = fmt_compact(value)
            lw = _px(_fit(label, right - x - 70, 12.5), 12.5)
            vw = _px(v, 13, True)
            out.append(f'<g class="fade" style="animation-delay:{0.05 * i:.2f}s">'
                       f'<text x="{x}" y="{ty}" class="s" font-size="12.5" fill="{p.sub}">{esc(_fit(label, right - x - 70, 12.5))}</text>'
                       f'<line x1="{x + lw + 6:.1f}" y1="{ty - 3}" x2="{right - vw - 6:.1f}" y2="{ty - 3}" stroke="{p.border}" '
                       'stroke-dasharray="1.5 3"/>'
                       f'<text x="{right}" y="{ty}" text-anchor="end" class="s" font-size="13" font-weight="700" fill="{p.text}">{esc(v)}</text></g>')
            ty += 21
        return "".join(out), ty - 4

    def _activity(self, stats: UserStats, opts: RenderOptions, tx: dict, p: Palette, y: float) -> tuple[str, float]:
        x, right, lang = self.SIDE_X, self.SIDE_R, opts.lang
        out = [self._heading(x, y, right, tx["activity_h"], p, lang)]
        cell, gap = 13, 2.7
        gx, gy = x, y + 20
        grid = [[0] * 13 for _ in range(7)]
        activity = stats.recent_activity[-84:]
        peak = max(activity) if activity else 0
        if activity and peak:
            try:
                end = date.fromisoformat(stats.recent_activity_end) if stats.recent_activity_end else date.today()
            except ValueError:
                end = date.today()
            start = end - timedelta(days=len(activity) - 1)
            first_monday = start - timedelta(days=start.weekday())
            for i, count in enumerate(activity):
                day = start + timedelta(days=i)
                col = (day - first_monday).days // 7
                if count and col <= 12:
                    grid[day.weekday()][col] = min(4, 1 + int(3 * count / peak))
        for d in range(7):
            for c in range(13):
                out.append(f'<rect x="{gx + c * (cell + gap):.1f}" y="{gy + d * (cell + gap):.1f}" width="{cell}" height="{cell}" '
                           f'rx="2.5" fill="{p.heat[grid[d][c]] if grid[d][c] else p.bg}"/>')
        n = fmt_compact(stats.contributions_last_year)
        ty = gy + 7 * (cell + gap) + 14
        out.append(f'<text x="{x}" y="{ty}" class="s" font-size="11.5" fill="{p.sub}">'
                   f'{esc(_fit(tx["contrib"].format(n=n) if peak else tx["no_activity"], right - x, 11.5))}</text>')
        return "".join(out), ty

    # ------------------------------------------------------------------ layouts

    def _frame(self, h: int, p: Palette) -> str:
        return f'<rect x="1" y="1" width="{self.width - 2}" height="{h - 2}" rx="16" fill="{p.bg}" stroke="{p.border}"/>'

    def _resume(self, stats: UserStats, opts: RenderOptions, tx: dict, p: Palette, compact: bool) -> str:
        w = self.width
        header, top = self._header(stats, opts, tx, p, compact)
        y0 = top + 30
        side, sy = self._skills(stats, opts, tx, p, y0)
        figs, sy = self._figures(stats, opts, tx, p, sy + 24, 5 if compact else 9)
        side += figs
        if not compact and opts.show("activity"):
            act, sy = self._activity(stats, opts, tx, p, sy + 24)
            side += act
        main, my = self._summary(stats, opts, tx, p, y0, 3)
        if opts.show("top_repos"):  # projects fill the column down to where the sidebar ends
            proj, my = self._projects(stats, opts, tx, p, my + 18, 3 if compact else 10, 0 if compact else sy)
            main += proj
        bottom = max(my, sy) + 22
        h = int(bottom + 26)
        panel = (f'<rect x="{self.SIDE_X - 18}" y="{top + 12}" width="{w - 40 - self.SIDE_X + 36}" height="{bottom - top - 18}" '
                 f'rx="10" fill="{p.faint}"/>')
        body = self._frame(h, p) + panel + header + main + side
        return svg_document(w, h, body, style=STYLE, title=tx["title"].format(user=stats.username),
                            desc=tx["desc"].format(name=stats.display_name, commits=stats.total_commits,
                                                   repos=stats.public_repos))

    def _render_compact(self, stats: UserStats, opts: RenderOptions, tx: dict, p: Palette) -> str:
        return self._resume(stats, opts, tx, p, True)

    def _render_full(self, stats: UserStats, opts: RenderOptions, tx: dict, p: Palette) -> str:
        return self._resume(stats, opts, tx, p, False)

    # ------------------------------------------------------------------ API

    def render(self, stats: UserStats, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        p = palette(opts.mode)
        if opts.layout == "full":
            return self._render_full(stats, opts, tx, p)
        return self._render_compact(stats, opts, tx, p)

    def render_error(self, title: str, detail: str, opts: RenderOptions) -> str:
        p = palette(opts.mode)
        w, h = self.width, 180
        body = (self._frame(h, p)
                + f'<text x="{w / 2}" y="84" text-anchor="middle" class="s" font-size="26" font-weight="700" fill="{p.text}">'
                f'{esc(fit_units(title, 40))}</text>'
                + f'<text x="{w / 2}" y="116" text-anchor="middle" class="s" font-size="14" fill="{p.sub}">'
                f'{esc(_fit(detail, w - 80, 14))}</text>')
        return svg_document(w, h, body, style=STYLE, title=title, desc=detail)

    def render_visitor(self, label: str, opts: RenderOptions) -> str:
        tx = pick(TEXT, opts.lang)
        p = palette(opts.mode)
        w, h = 520, 56
        text = tx["visitor"].format(label=fit_units(label, 32))
        body = (f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="28" fill="{p.bg}" stroke="{p.border}"/>'
                f'<circle cx="30" cy="28" r="5" fill="{p.accent}"/>'
                f'<text x="46" y="33" class="s" font-size="14" font-weight="600" fill="{p.text}">{esc(_fit(text, w - 70, 14))}</text>')
        return svg_document(w, h, body, style=STYLE, title=text)
