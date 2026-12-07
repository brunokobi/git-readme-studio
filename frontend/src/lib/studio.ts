import { MESSAGES, type Lang, type Messages } from "../i18n";
import type { CardOptions, ContactKind, Contacts, ThemeInfo, ThemesResponse } from "../types";

type SnippetText = Messages["snippet"];
type ContactText = Messages["contactText"];
const PT = MESSAGES.pt;

/** Base URL that goes into the copied snippets. Same origin by default (the backend serves the studio). */
export const PUBLIC_BASE = (import.meta.env.VITE_PUBLIC_API_URL as string | undefined)?.replace(/\/$/, "") || window.location.origin;

/** Repository that hosts the GitHub Action (action.yml at its root). */
export const ACTION_REPO = (import.meta.env.VITE_ACTION_REPO as string | undefined) || "brunokobi/git-readme-studio";

const USERNAME_RE = /^[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){0,38}$/;

export function normalizeUsername(raw: string): string {
  return raw.trim().replace(/^@/, "").replace(/^https?:\/\/github\.com\//i, "").split(/[/?#]/)[0];
}

export function isValidUsername(name: string): boolean {
  return USERNAME_RE.test(name);
}

export const HIDE_LABELS: Record<string, string> = {
  commits: "Commits",
  prs: "Pull requests",
  issues: "Issues",
  stars: "Estrelas",
  forks: "Forks",
  repos: "Repositórios",
  followers: "Seguidores",
  streak: "Streak",
  age: "Idade da conta",
  languages: "Linguagens",
  top_repos: "Top repositórios",
  avatar: "Avatar",
  activity: "Mapa de atividade",
};

export const FALLBACK_THEMES: ThemesResponse = {
  themes: [
    { id: "matrix_8bit", name: "Matrix BK", group: "games", description: "Terminal retro verde com assinatura.", modes: ["dark", "light"], layouts: ["compact", "full"] },
    { id: "neon_sunset", name: "Neon Sunset", group: "games", description: "HUD neon de mundo aberto.", modes: ["dark", "light"], layouts: ["compact", "full"] },
    { id: "rpg", name: "Fantasy RPG", group: "games", description: "Ficha de personagem.", modes: ["dark", "light"], layouts: ["compact", "full"] },
    { id: "arcade", name: "Arcade", group: "games", description: "Tela de fliperama.", modes: ["dark", "light"], layouts: ["compact", "full"] },
    { id: "scifi_hud", name: "Tactical Ops", group: "games", description: "Console de operações táticas.", modes: ["dark", "light"], layouts: ["compact", "full"] },
    { id: "tcg_card", name: "War Cards", group: "games", description: "Carta colecionável holográfica.", modes: ["dark", "light"], layouts: ["compact", "full"] },
    { id: "anime", name: "Anime Hero", group: "games", description: "Janela de status de caçador: portal, sombras e rank S, A ou B.", modes: ["dark", "light"], layouts: ["compact", "full"] },
    { id: "football_manager", name: "Football Card", group: "games", description: "Carta de jogador colecionável.", modes: ["dark", "light"], layouts: ["compact", "full"] },
    { id: "kawaii_pink", name: "Candy Pink", group: "cute", description: "Painel fofo em rosa pastel.", modes: ["light", "dark"], layouts: ["compact", "full"], default_mode: "light" },
    { id: "fluent", name: "Fluent", group: "corporate", description: "Estilo Microsoft 365.", modes: ["light", "dark"], layouts: ["compact", "full"], default_mode: "light" },
    { id: "material", name: "Material", group: "corporate", description: "Estilo Google.", modes: ["light", "dark"], layouts: ["compact", "full"], default_mode: "light" },
    { id: "minimal", name: "Minimal", group: "corporate", description: "Card minimalista para recrutadores.", modes: ["light", "dark"], layouts: ["compact", "full"], default_mode: "light" },
  ],
  aliases: {},
  hideable: Object.keys(HIDE_LABELS),
};

/** The mode a theme opens in: the game themes in dark; Candy Pink, Fluent, Material and Minimal in light. */
export function defaultMode(themeId: string, themes: ThemeInfo[] = FALLBACK_THEMES.themes): "dark" | "light" {
  return themes.find((t) => t.id === themeId)?.default_mode === "light" ? "light" : "dark";
}

export function supportsLight(theme: ThemeInfo | undefined): boolean {
  return !!theme?.modes.includes("light");
}

export function supportsFull(theme: ThemeInfo | undefined): boolean {
  return !!theme?.layouts?.includes("full");
}

function cardParams(opts: CardOptions, theme: ThemeInfo | undefined, withUser: boolean): URLSearchParams {
  const params = new URLSearchParams();
  if (withUser) params.set("user", opts.user);
  params.set("theme", opts.theme);
  if (opts.lang && opts.lang !== "pt") params.set("lang", opts.lang);
  if (supportsLight(theme) && opts.mode === "light") params.set("mode", "light");
  if (opts.hide.length) params.set("hide", opts.hide.join(","));
  if (opts.customTitle.trim()) params.set("custom_title", opts.customTitle.trim());
  if (opts.layout === "compact") params.set("layout", "compact");
  return params;
}

export function cardUrl(opts: CardOptions, theme: ThemeInfo | undefined, base = PUBLIC_BASE): string {
  return `${base}/api/card?${cardParams(opts, theme, true)}`;
}

export function demoUrl(opts: Omit<CardOptions, "user">, theme: ThemeInfo | undefined): string {
  return `/api/demo?${cardParams({ ...opts, user: "" }, theme, false)}`;
}

function snakeParams(opts: Omit<CardOptions, "user"> & { user?: string }, theme: ThemeInfo | undefined): URLSearchParams {
  const params = new URLSearchParams();
  if (opts.user) params.set("user", opts.user);
  params.set("theme", opts.theme);
  if (opts.lang && opts.lang !== "pt") params.set("lang", opts.lang);
  if (supportsLight(theme) && opts.mode === "light") params.set("mode", "light");
  return params;
}

export function snakeUrl(opts: CardOptions, theme: ThemeInfo | undefined, base = PUBLIC_BASE): string {
  return `${base}/api/snake?${snakeParams(opts, theme)}`;
}

export function demoSnakeUrl(opts: Omit<CardOptions, "user">, theme: ThemeInfo | undefined): string {
  return `/api/demo/snake?${snakeParams(opts, theme)}`;
}

/** Page the news card links to (the card itself is one image, so it links as a whole). */
export const NEWS_PAGE = "https://brunokobi.tech/news";
export const NEWS_LIMITS = [3, 5, 10];

export function newsUrl(opts: Pick<CardOptions, "theme" | "mode" | "newsLimit" | "lang">, theme: ThemeInfo | undefined, base = PUBLIC_BASE): string {
  const params = new URLSearchParams({ theme: opts.theme });
  if (opts.lang && opts.lang !== "pt") params.set("lang", opts.lang);
  if (supportsLight(theme) && opts.mode === "light") params.set("mode", "light");
  if (opts.newsLimit !== 5) params.set("limit", String(opts.newsLimit));
  return `${base}/api/news?${params}`;
}

export const MAX_STACK = 30;

export function stackUrl(opts: Pick<CardOptions, "theme" | "mode" | "lang" | "stack">, theme: ThemeInfo | undefined, base = PUBLIC_BASE): string {
  const params = new URLSearchParams({ items: opts.stack.join(","), theme: opts.theme });
  if (opts.lang && opts.lang !== "pt") params.set("lang", opts.lang);
  if (supportsLight(theme) && opts.mode === "light") params.set("mode", "light");
  return `${base}/api/stack?${params}`;
}

export function achievementsUrl(opts: Omit<CardOptions, "user"> & { user?: string }, theme: ThemeInfo | undefined, base = PUBLIC_BASE): string {
  return opts.user ? `${base}/api/achievements?${snakeParams(opts, theme)}` : `${base}/api/demo/achievements?${snakeParams(opts, theme)}`;
}

export function visitorUrl(themeId: string, mode: string, lang = "pt"): string {
  const params = new URLSearchParams({ theme: themeId, mode });
  if (lang !== "pt") params.set("lang", lang);
  return `/api/visitor.svg?${params}`;
}

// ------------------------------------------------------------------ contacts

export const CONTACTS: { kind: ContactKind; label: string; placeholder: string }[] = [
  { kind: "linkedin", label: "LinkedIn", placeholder: "seu-usuario ou URL do perfil" },
  { kind: "instagram", label: "Instagram", placeholder: "@usuario" },
  { kind: "x", label: "X (Twitter)", placeholder: "@usuario" },
  { kind: "youtube", label: "YouTube", placeholder: "@canal" },
  { kind: "portfolio", label: "Portfólio / site", placeholder: "meusite.dev" },
  { kind: "whatsapp", label: "WhatsApp", placeholder: "+55 27 99999-0000" },
  { kind: "phone", label: "Telefone", placeholder: "+55 27 3333-0000" },
  { kind: "email", label: "E-mail", placeholder: "voce@email.com" },
  { kind: "telegram", label: "Telegram", placeholder: "@usuario" },
];

const handle = (raw: string) =>
  raw.trim().replace(/^https?:\/\/[^/]+\/(in\/)?@?/i, "").replace(/^@/, "").split(/[/?#\s]/)[0];
const digits = (raw: string) => raw.replace(/\D/g, "");

/** Text shown on the badge and the link around it, or null when the value can't be used. */
export function contactLink(kind: ContactKind, raw: string): { shown: string; href: string } | null {
  const value = raw.trim();
  if (!value) return null;
  switch (kind) {
    case "linkedin": {
      const h = handle(value);
      return h ? { shown: `/in/${h}`, href: `https://www.linkedin.com/in/${encodeURIComponent(h)}` } : null;
    }
    case "instagram":
    case "x":
    case "telegram":
    case "youtube": {
      const h = handle(value);
      if (!h) return null;
      const base = { instagram: "https://instagram.com/", x: "https://x.com/", telegram: "https://t.me/", youtube: "https://youtube.com/@" }[kind];
      return { shown: `@${h}`, href: base + encodeURIComponent(h) };
    }
    case "portfolio": {
      const url = /^https?:\/\//i.test(value) ? value : `https://${value}`;
      try {
        const parsed = new URL(url);
        return { shown: (parsed.host + parsed.pathname).replace(/\/$/, ""), href: parsed.href };
      } catch {
        return null;
      }
    }
    case "whatsapp":
      return digits(value).length >= 8 ? { shown: value, href: `https://wa.me/${digits(value)}` } : null;
    case "phone":
      return digits(value).length >= 8 ? { shown: value, href: `tel:+${digits(value)}` } : null;
    case "email":
      return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value) ? { shown: value, href: `mailto:${value}` } : null;
  }
}

export function badgeUrl(kind: ContactKind, shown: string, opts: Pick<CardOptions, "theme" | "mode" | "lang">, theme: ThemeInfo | undefined, base = PUBLIC_BASE): string {
  const params = new URLSearchParams({ kind, value: shown, theme: opts.theme });
  if (opts.lang && opts.lang !== "pt") params.set("lang", opts.lang);
  if (supportsLight(theme) && opts.mode === "light") params.set("mode", "light");
  return `${base}/api/badge?${params}`;
}

export function contactBadges(opts: CardOptions, theme: ThemeInfo | undefined, base = PUBLIC_BASE, labels: ContactText = PT.contactText) {
  return CONTACTS.flatMap(({ kind }) => {
    const label = labels[kind].label;
    const link = contactLink(kind, opts.contacts[kind] ?? "");
    return link ? [{ kind, label, href: link.href, src: badgeUrl(kind, link.shown, opts, theme, base) }] : [];
  });
}

export const STUDIO_URL = "https://readme.brunokobi.tech";

/** Small "made with" badge that links back to the studio, appended to every snippet. */
export function madeWithBadge(
  opts: Pick<CardOptions, "theme" | "mode" | "lang">,
  theme: ThemeInfo | undefined,
  s: SnippetText = PT.snippet,
  base = PUBLIC_BASE,
): { src: string; href: string; alt: string } {
  const params = new URLSearchParams({ theme: opts.theme });
  if (opts.lang && opts.lang !== "pt") params.set("lang", opts.lang);
  if (supportsLight(theme) && opts.mode === "light") params.set("mode", "light");
  return {
    src: `${base}/api/made-with?${params}`,
    href: STUDIO_URL,
    alt: `${s.madeWith} Git README Studio BK`,
  };
}

/** Mini-game and achievements at half width (49% each), side by side: [src, alt] pairs in that order. */
export const HALF_WIDTH = "49%";

function halfCards(opts: CardOptions, theme: ThemeInfo | undefined, s: SnippetText): { src: string; alt: string }[] {
  const out: { src: string; alt: string }[] = [];
  if (opts.snake) out.push({ src: snakeUrl(opts, theme), alt: s.gameAlt(opts.user) });
  if (opts.achievements) out.push({ src: achievementsUrl(opts, theme), alt: s.achievementsAlt(opts.user) });
  return out;
}

function halfTags(opts: CardOptions, theme: ThemeInfo | undefined, s: SnippetText): string {
  return halfCards(opts, theme, s)
    .map((c) => `<img src="${c.src.replace(/&/g, "&amp;")}" alt="${c.alt}" width="${HALF_WIDTH}" align="top" />`)
    .join(" ");
}

export function markdownSnippet(opts: CardOptions, theme: ThemeInfo | undefined, s: SnippetText = PT.snippet, labels: ContactText = PT.contactText): string {
  const card = `[![${s.statsAlt(opts.user)}](${cardUrl(opts, theme)})](https://github.com/${opts.user})`;
  const parts = [card];
  if (opts.snake || opts.achievements) parts.push(`<p align="center">${halfTags(opts, theme, s)}</p>`);
  if (opts.stack.length) parts.push(`![${s.stackAlt}](${stackUrl(opts, theme)})`);
  if (opts.news) parts.push(`[![${s.newsAlt}](${newsUrl(opts, theme)})](${NEWS_PAGE})`);
  const badges = contactBadges(opts, theme, PUBLIC_BASE, labels);
  if (badges.length) parts.push(badges.map((b) => `[![${b.label}](${b.src})](${b.href})`).join(" "));
  if (opts.madeWith) {
    const made = madeWithBadge(opts, theme, s);
    parts.push(`[![${made.alt}](${made.src})](${made.href})`);
  }
  return parts.join("\n\n");
}

export function htmlSnippet(opts: CardOptions, theme: ThemeInfo | undefined, s: SnippetText = PT.snippet, labels: ContactText = PT.contactText): string {
  const badges = contactBadges(opts, theme, PUBLIC_BASE, labels);
  return [
    '<p align="center">',
    `  <a href="https://github.com/${opts.user}">`,
    `    <img src="${cardUrl(opts, theme).replace(/&/g, "&amp;")}" alt="${s.statsAlt(opts.user)}" width="800" />`,
    "  </a>",
    ...(opts.snake || opts.achievements ? ["  <br />", `  ${halfTags(opts, theme, s)}`] : []),
    ...(opts.stack.length
      ? ["  <br />", `  <img src="${stackUrl(opts, theme).replace(/&/g, "&amp;")}" alt="${s.stackAlt}" width="800" />`]
      : []),
    ...(opts.news
      ? ["  <br />", `  <a href="${NEWS_PAGE}"><img src="${newsUrl(opts, theme).replace(/&/g, "&amp;")}" alt="${s.newsAlt}" width="800" /></a>`]
      : []),
    "</p>",
    ...(badges.length
      ? [
          '<p align="center">',
          ...badges.map(
            (b) => `  <a href="${b.href.replace(/&/g, "&amp;")}"><img src="${b.src.replace(/&/g, "&amp;")}" alt="${b.label}" height="40" /></a>`,
          ),
          "</p>",
        ]
      : []),
    ...(opts.madeWith
      ? [
          '<p align="center">',
          `  <a href="${STUDIO_URL}"><img src="${madeWithBadge(opts, theme, s).src.replace(/&/g, "&amp;")}" alt="${madeWithBadge(opts, theme, s).alt}" height="40" /></a>`,
          "</p>",
        ]
      : []),
  ].join("\n");
}

/** A whole profile README.md: greeting, one section per card, contacts and the "made with" badge. */
export function readmeSnippet(opts: CardOptions, theme: ThemeInfo | undefined, s: SnippetText = PT.snippet, labels: ContactText = PT.contactText): string {
  const r = s.readme;
  const amp = (url: string) => url.replace(/&/g, "&amp;");
  const img = (src: string, alt: string, href?: string) => {
    const tag = `<img src="${amp(src)}" alt="${alt}" width="800" />`;
    return href ? `<a href="${amp(href)}">${tag}</a>` : tag;
  };
  const section = (title: string, body: string) => `## ${title}\n\n<p align="center">\n  ${body}\n</p>`;
  const out = [
    `<h1 align="center">${r.hello(opts.user)}</h1>`,
    `<p align="center">${r.intro}</p>`,
    section(r.sections.stats, img(cardUrl(opts, theme), s.statsAlt(opts.user), `https://github.com/${opts.user}`)),
  ];
  if (opts.snake || opts.achievements) {
    const title = [opts.snake && r.sections.game, opts.achievements && r.sections.achievements].filter(Boolean).join(" · ");
    out.push(section(title, halfTags(opts, theme, s)));
  }
  if (opts.stack.length) out.push(section(r.sections.stack, img(stackUrl(opts, theme), s.stackAlt)));
  if (opts.news) out.push(section(r.sections.news, img(newsUrl(opts, theme), s.newsAlt, NEWS_PAGE)));
  const badges = contactBadges(opts, theme, PUBLIC_BASE, labels);
  if (badges.length) {
    out.push(section(r.sections.contacts, badges.map((b) => `<a href="${amp(b.href)}"><img src="${amp(b.src)}" alt="${b.label}" height="40" /></a>`).join("\n  ")));
  }
  if (opts.madeWith) {
    const made = madeWithBadge(opts, theme, s);
    out.push(`---\n\n<p align="center">\n  <a href="${made.href}"><img src="${amp(made.src)}" alt="${made.alt}" height="40" /></a>\n</p>`);
  }
  return out.join("\n\n") + "\n";
}

function yamlQuote(value: string): string {
  return `"${value.replace(/\\/g, "\\\\").replace(/"/g, '\\"')}"`;
}

export function actionsSnippet(opts: CardOptions, theme: ThemeInfo | undefined, s: SnippetText = PT.snippet, labels: ContactText = PT.contactText): string {
  const inputs = [`          user: ${opts.user}`, `          theme: ${opts.theme}`];
  if (supportsLight(theme) && opts.mode === "light") inputs.push("          mode: light");
  if (opts.hide.length) inputs.push(`          hide: ${opts.hide.join(",")}`);
  if (opts.customTitle.trim()) inputs.push(`          custom_title: ${yamlQuote(opts.customTitle.trim())}`);
  if (opts.layout === "compact") inputs.push("          layout: compact");
  if (opts.lang && opts.lang !== "pt") inputs.push(`          lang: ${opts.lang}`);
  inputs.push("          out: stats.svg");
  if (opts.snake) inputs.push("          snake_out: snake.svg");
  const readme = opts.snake ? "![GitHub stats](./stats.svg)  +  ![Mini-game](./snake.svg)" : "![GitHub stats](./stats.svg)";
  const badgeLines = contactBadges(opts, theme, PUBLIC_BASE, labels).map((b) => `# [![${b.label}](${b.src})](${b.href})`);
  if (opts.news) badgeLines.unshift(`# [![${s.newsAlt}](${newsUrl(opts, theme)})](${NEWS_PAGE})`);
  if (opts.achievements) badgeLines.unshift(`# ![${s.achievementsAlt(opts.user)}](${achievementsUrl(opts, theme)})`);
  if (opts.stack.length) badgeLines.unshift(`# ![${s.stackAlt}](${stackUrl(opts, theme)})`);
  if (opts.madeWith) {
    const made = madeWithBadge(opts, theme, s);
    badgeLines.push(`# [![${made.alt}](${made.src})](${made.href})`);
  }
  const badgeNote = badgeLines.length ? `\n# ${s.liveImages}\n${badgeLines.join("\n")}` : "";
  const addFiles = opts.snake ? "stats.svg snake.svg" : "stats.svg";
  return `# .github/workflows/update-readme-stats.yml no repositório ${opts.user}/${opts.user}
# ${s.noSecret}
# ${s.useInReadme}  ${readme}${badgeNote}
name: Update README stats

on:
  schedule:
    - cron: "0 6 * * *"
  workflow_dispatch:

permissions:
  contents: write

jobs:
  stats:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: ${ACTION_REPO}@main
        with:
${inputs.join("\n")}
      - name: Commit card
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add ${addFiles}
          git diff --cached --quiet || git commit -m "chore: update stats card"
          git push
`;
}

/** Read initial state from the page URL so a configured studio can be shared as a link. */
export function readUrlState(): Partial<CardOptions> {
  const q = new URLSearchParams(window.location.search);
  const state: Partial<CardOptions> = {};
  const user = q.get("user");
  if (user && isValidUsername(normalizeUsername(user))) state.user = normalizeUsername(user);
  if (q.get("theme")) state.theme = q.get("theme")!;
  if (q.get("mode") === "light" || q.get("mode") === "dark") state.mode = q.get("mode") as CardOptions["mode"];
  if (q.get("hide")) state.hide = q.get("hide")!.split(",").filter(Boolean);
  if (q.get("custom_title")) state.customTitle = q.get("custom_title")!;
  if (q.get("layout") === "compact") state.layout = "compact";
  if (q.get("snake") === "0") state.snake = false;
  if (q.get("news") === "1") state.news = true;
  if (q.get("news") === "0") state.news = false;
  if (q.get("made") === "0") state.madeWith = false;
  if (q.get("ach") === "0") state.achievements = false;
  const stack = (q.get("stack") ?? "").split(",").map((p) => p.trim().toLowerCase()).filter((p) => /^[a-z0-9]{1,20}$/.test(p));
  if (stack.length) state.stack = [...new Set(stack)].slice(0, MAX_STACK);
  const limit = Number(q.get("news_limit"));
  if (NEWS_LIMITS.includes(limit)) state.newsLimit = limit;
  const contacts: Contacts = {};
  for (const { kind } of CONTACTS) {
    const v = q.get(`c_${kind}`);
    if (v) contacts[kind] = v.slice(0, 80);
  }
  if (Object.keys(contacts).length) state.contacts = contacts;
  return state;
}

export function writeUrlState(opts: CardOptions, lang: Lang = "pt"): void {
  const params = new URLSearchParams();
  if (lang !== "pt") params.set("lang", lang);
  if (opts.user) params.set("user", opts.user);
  params.set("theme", opts.theme);
  params.set("mode", opts.mode);  // always written: some themes open in light by default
  if (opts.hide.length) params.set("hide", opts.hide.join(","));
  if (opts.customTitle.trim()) params.set("custom_title", opts.customTitle.trim());
  if (opts.layout === "compact") params.set("layout", "compact");
  if (!opts.snake) params.set("snake", "0");
  if (!opts.news) params.set("news", "0");  // AI news is on by default
  if (!opts.madeWith) params.set("made", "0");  // so is the "made with" badge
  if (!opts.achievements) params.set("ach", "0");  // and the achievements card
  if (opts.stack.length) params.set("stack", opts.stack.join(","));
  if (opts.news && opts.newsLimit !== 5) params.set("news_limit", String(opts.newsLimit));
  for (const { kind } of CONTACTS) if (opts.contacts[kind]?.trim()) params.set(`c_${kind}`, opts.contacts[kind]!.trim());
  window.history.replaceState(null, "", `${window.location.pathname}?${params}`);
}
