import type { CardOptions, ThemeInfo, ThemesResponse } from "../types";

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
    { id: "matrix_8bit", name: "Matrix 8-Bit", group: "games", description: "Terminal retro verde com assinatura.", modes: ["dark"], layouts: ["compact", "full"] },
    { id: "neon_sunset", name: "Neon Sunset HUD", group: "games", description: "HUD neon de mundo aberto.", modes: ["dark"], layouts: ["compact", "full"] },
    { id: "rpg", name: "Fantasy RPG Sheet", group: "games", description: "Ficha de personagem.", modes: ["dark"], layouts: ["compact", "full"] },
    { id: "arcade", name: "Arcade High Score", group: "games", description: "Tela de fliperama.", modes: ["dark"], layouts: ["compact", "full"] },
    { id: "scifi_hud", name: "Sci-Fi Tactical HUD", group: "games", description: "Visor tático de cockpit.", modes: ["dark"], layouts: ["compact", "full"] },
    { id: "tcg_card", name: "Trading Card", group: "games", description: "Carta colecionável.", modes: ["dark"], layouts: ["compact", "full"] },
    { id: "football_manager", name: "Football Player Card", group: "games", description: "Carta de jogador colecionável.", modes: ["dark"], layouts: ["compact", "full"] },
    { id: "fluent", name: "Fluent Enterprise", group: "corporate", description: "Estilo Microsoft 365.", modes: ["light", "dark"], layouts: ["compact", "full"] },
    { id: "material", name: "Material Console", group: "corporate", description: "Estilo Google.", modes: ["light", "dark"], layouts: ["compact", "full"] },
  ],
  aliases: {},
  hideable: Object.keys(HIDE_LABELS),
};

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
  if (supportsLight(theme) && opts.mode === "light") params.set("mode", "light");
  return params;
}

export function snakeUrl(opts: CardOptions, theme: ThemeInfo | undefined, base = PUBLIC_BASE): string {
  return `${base}/api/snake?${snakeParams(opts, theme)}`;
}

export function demoSnakeUrl(opts: Omit<CardOptions, "user">, theme: ThemeInfo | undefined): string {
  return `/api/demo/snake?${snakeParams(opts, theme)}`;
}

export function visitorUrl(themeId: string, mode: string): string {
  return `/api/visitor.svg?${new URLSearchParams({ theme: themeId, mode })}`;
}

export function markdownSnippet(opts: CardOptions, theme: ThemeInfo | undefined): string {
  const card = `[![GitHub stats de @${opts.user}](${cardUrl(opts, theme)})](https://github.com/${opts.user})`;
  if (!opts.snake) return card;
  return `${card}\n\n![Minijogo de contribuições de @${opts.user}](${snakeUrl(opts, theme)})`;
}

export function htmlSnippet(opts: CardOptions, theme: ThemeInfo | undefined): string {
  return [
    '<p align="center">',
    `  <a href="https://github.com/${opts.user}">`,
    `    <img src="${cardUrl(opts, theme).replace(/&/g, "&amp;")}" alt="GitHub stats de @${opts.user}" width="800" />`,
    "  </a>",
    ...(opts.snake
      ? ["  <br />", `  <img src="${snakeUrl(opts, theme).replace(/&/g, "&amp;")}" alt="Minijogo de contribuições de @${opts.user}" width="800" />`]
      : []),
    "</p>",
  ].join("\n");
}

function yamlQuote(value: string): string {
  return `"${value.replace(/\\/g, "\\\\").replace(/"/g, '\\"')}"`;
}

export function actionsSnippet(opts: CardOptions, theme: ThemeInfo | undefined): string {
  const inputs = [`          user: ${opts.user}`, `          theme: ${opts.theme}`];
  if (supportsLight(theme) && opts.mode === "light") inputs.push("          mode: light");
  if (opts.hide.length) inputs.push(`          hide: ${opts.hide.join(",")}`);
  if (opts.customTitle.trim()) inputs.push(`          custom_title: ${yamlQuote(opts.customTitle.trim())}`);
  if (opts.layout === "compact") inputs.push("          layout: compact");
  inputs.push("          out: stats.svg");
  if (opts.snake) inputs.push("          snake_out: snake.svg");
  const readme = opts.snake ? "![GitHub stats](./stats.svg)  e  ![Minijogo](./snake.svg)" : "![GitHub stats](./stats.svg)";
  const addFiles = opts.snake ? "stats.svg snake.svg" : "stats.svg";
  return `# .github/workflows/update-readme-stats.yml no repositório ${opts.user}/${opts.user}
# Não precisa de nenhum segredo: usa o token automático do GitHub.
# No README.md use:  ${readme}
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
  if (q.get("snake") === "1") state.snake = true;
  return state;
}

export function writeUrlState(opts: CardOptions): void {
  const params = new URLSearchParams();
  if (opts.user) params.set("user", opts.user);
  params.set("theme", opts.theme);
  if (opts.mode === "light") params.set("mode", "light");
  if (opts.hide.length) params.set("hide", opts.hide.join(","));
  if (opts.customTitle.trim()) params.set("custom_title", opts.customTitle.trim());
  if (opts.layout === "compact") params.set("layout", "compact");
  if (opts.snake) params.set("snake", "1");
  window.history.replaceState(null, "", `${window.location.pathname}?${params}`);
}
