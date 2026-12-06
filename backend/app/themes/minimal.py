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
from .base import SANS, RenderOptions, Theme, archetype, esc, fmt_compact, fmt_int, svg_document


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


LIGHT = Palette("#FFFFFF", "#E5E7EB", "#111827", "#6B7280", "#F3F4F6", "#E5E7EB", "#1E293B", "#FFFFFF",
                ("#EEF2F6", "#C7D2DE", "#8FA3B8", "#4B6584", "#1E293B"))
DARK = Palette("#0D1117", "#30363D", "#E6EDF3", "#8B949E", "#161B22", "#21262D", "#E6EDF3", "#0D1117",
               ("#161B22", "#21364D", "#2F5A85", "#4F86BF", "#9CC3EE"))

TEXT = {
    "en": {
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


class MinimalTheme(Theme):
    id = "minimal"
    name = "Minimal"
    group = "corporate"
    description = ("Card limpo e direto, pensado para recrutadores: linguagens com porcentagem, métricas principais, "
                   "atividade das últimas 12 semanas e top 10 projetos, em tons neutros. Claro por padrão, com versão escura.")
    modes = ("light", "dark")
    default_mode = "light"
    layouts = ("compact", "full")

    width = 800
    height = 440

    # ------------------------------------------------------------------ pieces

    def _section(self, x: float, y: float, text: str, p: Palette, lang: str, max_px: float = 420) -> str:
        return (f'<text x="{x}" y="{y}" class="s" font-size="11" font-weight="700" fill="{p.sub}"{_ls(lang, 1.4)}>'
                f'{esc(_fit(text, max_px, 11 if lang in NO_SPACING else 12.5, True))}</text>')

    def _header(self, stats: UserStats, opts: RenderOptions, tx: dict, p: Palette, compact: bool) -> str:
        w, lang = self.width, opts.lang
        out = []
        right = w - 40
        pill = ""
        if opts.show("repos"):
            label = tx["repos"].format(n=fmt_int(stats.public_repos))
            pw = _px(label, 12, True) + 22
            pill = (f'<rect x="{right - pw:.1f}" y="{38 if compact else 44}" width="{pw:.1f}" height="26" rx="13" fill="{p.faint}" '
                    f'stroke="{p.border}"/><text x="{right - pw / 2:.1f}" y="{55 if compact else 61}" text-anchor="middle" '
                    f'class="s" font-size="12" font-weight="700" fill="{p.text}">{esc(label)}</text>')
            right -= pw + 14
        value_w = 0.0
        if opts.show("commits"):
            value = fmt_compact(stats.total_commits)
            label = tx["commits"]
            value_w = _px(value, 26, True) + _px(label, 12) + 8
            out.append(f'<text x="{right}" y="{62 if compact else 68}" text-anchor="end" class="s" fill="{p.text}">'
                       f'<tspan font-size="26" font-weight="700">{esc(value)}</tspan>'
                       f'<tspan font-size="12" fill="{p.sub}" dx="6">{esc(label)}</tspan></text>')
        name_room = right - value_w - 60
        y_name = 62 if compact else 70
        out.append(f'<text x="40" y="{y_name}" class="s" font-size="{26 if compact else 30}" font-weight="700" '
                   f'fill="{p.text}">{esc(_fit(stats.display_name, name_room, 26 if compact else 30, True))}</text>')
        if compact:
            bits = [f"@{stats.username}"]
            if stats.location:
                bits.append(fit_units(stats.location, 26))
            bits.append(tx["focus"].format(area=tx["areas"][archetype(stats)]))
            out.append(f'<text x="40" y="86" class="s" font-size="13" fill="{p.sub}">'
                       f'{esc(_fit(" · ".join(bits), w - 80, 13))}</text>')
        out.append(pill)
        return "".join(out)

    def _languages(self, stats: UserStats, opts: RenderOptions, tx: dict, p: Palette, x: float, y: float, right: float,
                   step: float, size: float) -> str:
        out = [self._section(x, y, tx["languages"], p, opts.lang)]
        if not opts.show("languages"):
            out.append(f'<text x="{x}" y="{y + 30}" class="s" font-size="13" fill="{p.sub}">{esc(tx["hidden"])}</text>')
            return "".join(out)
        if not stats.languages:
            out.append(f'<text x="{x}" y="{y + 30}" class="s" font-size="13" fill="{p.sub}">{esc(tx["no_languages"])}</text>')
            return "".join(out)
        for i, lng in enumerate(stats.languages[:5]):
            ry = y + 30 + i * step
            pct = f"{lng.percentage:.0f}%"
            out.append(
                f'<circle cx="{x + 5}" cy="{ry - size * 0.35:.1f}" r="5" fill="{esc(lng.color)}"/>'
                f'<text x="{x + 18}" y="{ry}" class="s" font-size="{size}" fill="{p.text}">'
                f'{esc(_fit(lng.name, right - x - 80, size))}</text>'
                f'<text x="{right}" y="{ry}" text-anchor="end" class="s" font-size="{size + 2}" font-weight="700" fill="{p.text}">'
                f'{pct}</text>'
                f'<rect x="{x}" y="{ry + 8}" width="{right - x}" height="4" rx="2" fill="{p.track}"/>'
                f'<rect class="grow" style="animation-delay:{0.08 * i:.2f}s" x="{x}" y="{ry + 8}" '
                f'width="{max(3.0, (right - x) * lng.percentage / 100):.1f}" height="4" rx="2" fill="{p.accent}" '
                f'fill-opacity="{1 - i * 0.14:.2f}"/>'
            )
        return "".join(out)

    def _metrics(self, stats: UserStats, opts: RenderOptions, tx: dict, p: Palette, x: float, y: float, right: float,
                 cols: int, limit: int) -> str:
        lb = tx["labels"]
        items = [("commits", lb["commits"], stats.total_commits), ("prs", lb["prs"], stats.total_prs),
                 ("issues", lb["issues"], stats.total_issues), ("stars", lb["stars"], stats.total_stars),
                 ("forks", lb["forks"], stats.total_forks), ("followers", lb["followers"], stats.followers),
                 ("activity", lb["activity"], stats.contributions_last_year), ("streak", lb["streak"], stats.streak_days),
                 ("streak", lb["best"], stats.longest_streak_days), ("age", lb["age"], stats.account_age_years)]
        items = [i for i in items if opts.show(i[0])][:limit]
        out = [self._section(x, y, tx["metrics"], p, opts.lang)]
        if not items:
            out.append(f'<text x="{x}" y="{y + 30}" class="s" font-size="13" fill="{p.sub}">{esc(tx["hidden"])}</text>')
            return "".join(out)
        gap = 8
        tw = (right - x - gap * (cols - 1)) / cols
        for i, (_, label, value) in enumerate(items):
            col, row = i % cols, i // cols
            tx_, ty = x + col * (tw + gap), y + 12 + row * 60
            out.append(
                f'<g class="fade" style="animation-delay:{0.04 * i:.2f}s">'
                f'<rect x="{tx_:.1f}" y="{ty}" width="{tw:.1f}" height="52" rx="8" fill="{p.bg}" stroke="{p.border}"/>'
                f'<text x="{tx_ + tw / 2:.1f}" y="{ty + 26}" text-anchor="middle" class="s" font-size="19" font-weight="700" '
                f'fill="{p.text}">{esc(fmt_compact(value))}</text>'
                f'<text x="{tx_ + tw / 2:.1f}" y="{ty + 43}" text-anchor="middle" class="s" font-size="11" fill="{p.sub}">'
                f'{esc(_fit(label, tw - 10, 11))}</text></g>'
            )
        return "".join(out)

    def _activity(self, stats: UserStats, opts: RenderOptions, tx: dict, p: Palette, x: float, y: float) -> str:
        lang = opts.lang
        out = [self._section(x, y, tx["activity"], p, lang, max_px=240)]
        if not opts.show("activity"):
            out.append(f'<text x="{x}" y="{y + 30}" class="s" font-size="13" fill="{p.sub}">{esc(tx["hidden"])}</text>')
            return "".join(out)
        cell, gap = 11, 3
        gx, gy = x + 22, y + 14
        for d in range(7):
            out.append(f'<text x="{x}" y="{gy + d * (cell + gap) + 9}" class="s" font-size="8" fill="{p.sub}">'
                       f'{esc(_day(d, lang))}</text>')
            for c in range(13):
                out.append(f'<rect x="{gx + c * (cell + gap)}" y="{gy + d * (cell + gap)}" width="{cell}" height="{cell}" '
                           f'rx="2" fill="{p.heat[0]}"/>')
        activity = stats.recent_activity[-84:]
        if activity and any(activity):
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
                if count == 0 or col > 12:
                    continue
                level = min(4, 1 + int(3 * count / peak))
                out.append(f'<rect x="{gx + col * (cell + gap)}" y="{gy + day.weekday() * (cell + gap)}" width="{cell}" '
                           f'height="{cell}" rx="2" fill="{p.heat[level]}"/>')
        else:
            out.append(f'<text x="{gx + 90}" y="{gy + 52}" text-anchor="middle" class="s" font-size="12" fill="{p.sub}">'
                       f'{esc(tx["no_activity"])}</text>')
        totals = (list(stats.weekday_totals) + [0] * 7)[:7]
        top = max(totals)
        bx0 = gx + 13 * (cell + gap) + 8
        for d, total in enumerate(totals):
            by = gy + d * (cell + gap) + 2
            out.append(f'<rect x="{bx0}" y="{by}" width="44" height="{cell - 4}" rx="3.5" fill="{p.track}"/>')
            if top and total:
                out.append(f'<rect class="grow" x="{bx0}" y="{by}" width="{max(3, 44 * total / top):.1f}" height="{cell - 4}" '
                           f'rx="3.5" fill="{p.accent}" fill-opacity="{1 if total == top else .45}"/>')
        n = fmt_compact(stats.contributions_last_year)
        line = (tx["peak"].format(day=weekday_name(totals.index(top), lang), n=n) if top
                else tx["contrib"].format(n=n))
        out.append(f'<text x="{x}" y="{gy + 7 * (cell + gap) + 14}" class="s" font-size="12" fill="{p.sub}">'
                   f'{esc(_fit(line, 250, 12))}</text>')
        return "".join(out)

    def _projects(self, stats: UserStats, opts: RenderOptions, tx: dict, p: Palette, x: float, y: float, width: float) -> str:
        repos = stats.top_repos[:10]
        out = [self._section(x, y, tx["projects"], p, opts.lang, max_px=width)]
        if not repos:
            out.append(f'<text x="{x}" y="{y + 34}" class="s" font-size="13" fill="{p.sub}">{esc(tx["no_projects"])}</text>')
            return "".join(out)
        gap, rh = 28, 40
        cw = (width - gap) / 2
        for i, repo in enumerate(repos):
            col, row = i // 5, i % 5
            cx, cy = x + col * (cw + gap), y + 14 + row * rh
            stars = f"★ {fmt_compact(repo.stars)}"
            meta = " · ".join(b for b in (repo.primary_language or tx["other"], f"⑂ {fmt_compact(repo.forks)}") if b)
            out.append(
                f'<g class="fade" style="animation-delay:{0.15 + 0.04 * i:.2f}s">'
                f'<rect x="{cx}" y="{cy + 6}" width="3" height="{rh - 12}" rx="1.5" fill="{esc(repo.language_color)}"/>'
                f'<text x="{cx + 24}" y="{cy + 25}" text-anchor="middle" class="s" font-size="14" fill="{p.sub}">{i + 1}</text>'
                f'<text x="{cx + 42}" y="{cy + 19}" class="s" font-size="14" font-weight="600" fill="{p.text}">'
                f'{esc(_fit(repo.name, cw - 110, 14, True))}</text>'
                f'<text x="{cx + 42}" y="{cy + 34}" class="s" font-size="11" fill="{p.sub}">{esc(_fit(meta, cw - 110, 11))}</text>'
                f'<text x="{cx + cw}" y="{cy + 25}" text-anchor="end" class="s" font-size="14" font-weight="600" fill="{p.text}">'
                f'{esc(stars)}</text>'
                + (f'<line x1="{cx + 10}" y1="{cy + rh}" x2="{cx + cw}" y2="{cy + rh}" stroke="{p.border}"/>' if row < 4 else "")
                + "</g>"
            )
        return "".join(out)

    def _footer(self, stats: UserStats, opts: RenderOptions, tx: dict, p: Palette, y: float) -> str:
        w = self.width
        left = f"@{stats.username} · github.com/{stats.username}"
        if opts.custom_title:
            left = f"{opts.custom_title} · {left}"
        out = []
        bits = {}
        if opts.show("stars"):
            bits["stars"] = fmt_compact(stats.total_stars)
        if opts.show("followers"):
            bits["followers"] = fmt_compact(stats.followers)
        pill_w = 0.0
        if len(bits) == 2:
            text = tx["footer"].format(**bits)
            pill_w = _px(text, 13, True) + 32
            out.append(f'<rect x="{w - 40 - pill_w:.1f}" y="{y - 21}" width="{pill_w:.1f}" height="32" rx="16" fill="{p.accent}"/>'
                       f'<text x="{w - 40 - pill_w / 2:.1f}" y="{y}" text-anchor="middle" class="s" font-size="13" '
                       f'font-weight="700" fill="{p.on_accent}">{esc(text)}</text>')
        out.insert(0, f'<text x="40" y="{y}" class="s" font-size="12" fill="{p.sub}">'
                      f'{esc(_fit(left, w - 100 - pill_w, 12))}</text>')
        return "".join(out)

    # ------------------------------------------------------------------ layouts

    def _frame(self, h: int, p: Palette) -> str:
        return f'<rect x="1" y="1" width="{self.width - 2}" height="{h - 2}" rx="16" fill="{p.bg}" stroke="{p.border}"/>'

    def _render_compact(self, stats: UserStats, opts: RenderOptions, tx: dict, p: Palette) -> str:
        w, h = self.width, self.height
        parts = [self._frame(h, p), self._header(stats, opts, tx, p, True),
                 f'<line x1="40" y1="106" x2="{w - 40}" y2="106" stroke="{p.border}"/>',
                 self._languages(stats, opts, tx, p, 40, 136, 370, 30, 13),
                 self._metrics(stats, opts, tx, p, 410, 136, w - 40, 3, 6)]
        if opts.show("top_repos"):
            parts.append(self._section(40, 316, tx["projects_short"], p, opts.lang))
            repos = stats.top_repos[:3]
            if not repos:
                parts.append(f'<text x="40" y="350" class="s" font-size="13" fill="{p.sub}">{esc(tx["no_projects"])}</text>')
            cw = (w - 80 - 24) / 3
            for i, repo in enumerate(repos):
                cx = 40 + i * (cw + 12)
                meta = f"{repo.primary_language or tx['other']} · ★ {fmt_compact(repo.stars)}"
                parts.append(
                    f'<g class="fade" style="animation-delay:{0.2 + 0.06 * i:.2f}s">'
                    f'<rect x="{cx:.1f}" y="328" width="{cw:.1f}" height="54" rx="8" fill="{p.bg}" stroke="{p.border}"/>'
                    f'<rect x="{cx:.1f}" y="328" width="4" height="54" rx="2" fill="{esc(repo.language_color)}"/>'
                    f'<text x="{cx + 16:.1f}" y="351" class="s" font-size="14" font-weight="600" fill="{p.text}">'
                    f'{esc(_fit(repo.name, cw - 26, 14, True))}</text>'
                    f'<text x="{cx + 16:.1f}" y="370" class="s" font-size="11.5" fill="{p.sub}">{esc(_fit(meta, cw - 26, 11.5))}</text></g>'
                )
        parts.append(f'<text x="40" y="414" class="s" font-size="12" fill="{p.sub}">'
                     f'{esc(_fit(f"github.com/{stats.username}" + (f" · {opts.custom_title}" if opts.custom_title else ""), 400, 12))}</text>')
        if opts.show("age"):
            parts.append(f'<text x="{w - 40}" y="414" text-anchor="end" class="s" font-size="12" fill="{p.sub}">'
                         f'{esc(tx["years_on"].format(n=stats.account_age_years))}</text>')
        return svg_document(w, h, "".join(parts), style=STYLE, title=tx["title"].format(user=stats.username),
                            desc=tx["desc"].format(name=stats.display_name, commits=stats.total_commits,
                                                   repos=stats.public_repos))

    def _render_full(self, stats: UserStats, opts: RenderOptions, tx: dict, p: Palette) -> str:
        w = self.width
        show_projects = opts.show("top_repos")
        h = 866 if show_projects else 640
        parts = [self._frame(h, p), self._header(stats, opts, tx, p, False)]
        # photo + focus line
        ax, ay, asz = 40, 96, 236
        parts.append(f'<rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="12" fill="{p.faint}"/>')
        if opts.show("avatar") and stats.avatar_b64:
            parts.append(f'<clipPath id="mav"><rect x="{ax}" y="{ay}" width="{asz}" height="{asz}" rx="12"/></clipPath>'
                         f'<image href="{esc(stats.avatar_b64)}" x="{ax}" y="{ay}" width="{asz}" height="{asz}" '
                         'clip-path="url(#mav)" preserveAspectRatio="xMidYMid slice"/>')
        else:
            cx, cy, r = ax + asz / 2, ay + asz / 2, asz * 0.32
            parts.append(f'<polygon points="{cx},{cy - r} {cx + r},{cy} {cx},{cy + r} {cx - r},{cy}" fill="none" '
                         f'stroke="{p.border}" stroke-width="2.5"/><circle cx="{cx}" cy="{cy}" r="{r * .45:.1f}" fill="{p.border}"/>')
        focus = tx["focus"].format(area=tx["areas"][archetype(stats)])
        where = f"@{stats.username}" + (f" · {fit_units(stats.location, 22)}" if stats.location else "")
        parts.append(f'<text x="{ax}" y="{ay + asz + 26}" class="s" font-size="14" font-weight="600" fill="{p.text}">'
                     f'{esc(_fit(focus, asz, 14, True))}</text>'
                     f'<text x="{ax}" y="{ay + asz + 46}" class="s" font-size="12.5" fill="{p.sub}">{esc(_fit(where, asz, 12.5))}</text>')
        # languages + bio
        bx, right = 310, w - 40
        parts.append(self._languages(stats, opts, tx, p, bx, 112, right, 44, 15))
        if stats.bio:
            parts.append(f'<text x="{bx}" y="{ay + asz + 26}" class="s" font-size="13.5" font-style="italic" fill="{p.sub}">'
                         f'“{esc(_fit(stats.bio, right - bx - 20, 13.5))}”</text>')
        parts.append(self._activity(stats, opts, tx, p, ax, 410))
        parts.append(self._metrics(stats, opts, tx, p, bx, 410, right, 5, 10))
        if show_projects:
            parts.append(f'<line x1="40" y1="562" x2="{w - 40}" y2="562" stroke="{p.border}"/>')
            parts.append(self._projects(stats, opts, tx, p, 40, 594, w - 80))
        parts.append(f'<line x1="40" y1="{h - 62}" x2="{w - 40}" y2="{h - 62}" stroke="{p.border}"/>')
        parts.append(self._footer(stats, opts, tx, p, h - 30))
        return svg_document(w, h, "".join(parts), style=STYLE, title=tx["title"].format(user=stats.username),
                            desc=tx["desc"].format(name=stats.display_name, commits=stats.total_commits,
                                                   repos=stats.public_repos))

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
