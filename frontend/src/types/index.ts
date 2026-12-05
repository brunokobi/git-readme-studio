export type ThemeGroup = "games" | "corporate";
export type Mode = "dark" | "light";

export interface ThemeInfo {
  id: string;
  name: string;
  group: ThemeGroup;
  description: string;
  modes: string[];
}

export interface ThemesResponse {
  themes: ThemeInfo[];
  aliases: Record<string, string>;
  hideable: string[];
}

export interface CardOptions {
  user: string;
  theme: string;
  mode: Mode;
  hide: string[];
  customTitle: string;
}

export type ExportFormat = "markdown" | "html" | "actions";
