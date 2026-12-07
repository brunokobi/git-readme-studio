export type ThemeGroup = "games" | "corporate" | "cute";
export type Mode = "dark" | "light";
export type Layout = "compact" | "full";

export interface ThemeInfo {
  id: string;
  name: string;
  group: ThemeGroup;
  description: string;
  modes: string[];
  layouts?: string[];
  game?: string;
  default_mode?: string;
}

export interface ThemesResponse {
  themes: ThemeInfo[];
  aliases: Record<string, string>;
  hideable: string[];
}

export type ContactKind =
  | "linkedin" | "instagram" | "x" | "youtube" | "portfolio" | "whatsapp" | "phone" | "email" | "telegram";

export type Contacts = Partial<Record<ContactKind, string>>;

export interface CardOptions {
  user: string;
  theme: string;
  mode: Mode;
  hide: string[];
  customTitle: string;
  layout: Layout;
  snake: boolean;
  news: boolean;
  newsLimit: number;
  /** "made with" badge at the end of the snippets (on by default) */
  madeWith: boolean;
  /** technology ids for the stack card, in the order picked (empty = no stack card) */
  stack: string[];
  /** achievements card (on by default) */
  achievements: boolean;
  lang: string;
  contacts: Contacts;
}

export type ExportFormat = "markdown" | "html" | "actions" | "readme";

export interface StackCatalog {
  categories: string[];
  techs: { id: string; name: string; category: string }[];
}
