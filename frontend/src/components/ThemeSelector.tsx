import type { Mode, ThemeGroup, ThemeInfo } from "../types";
import { demoUrl, supportsLight } from "../lib/studio";

interface Props {
  themes: ThemeInfo[];
  selected: string;
  mode: Mode;
  onSelect: (id: string) => void;
}

const GROUPS: { id: ThemeGroup; label: string }[] = [
  { id: "games", label: "Games & cultura geek" },
  { id: "corporate", label: "Corporativo" },
];

export default function ThemeSelector({ themes, selected, mode, onSelect }: Props) {
  return (
    <div className="space-y-5">
      {GROUPS.map((group) => {
        const items = themes.filter((t) => t.group === group.id);
        if (!items.length) return null;
        return (
          <section key={group.id}>
            <h3 className="mb-2 hud-label text-xs font-semibold tracking-widest text-emerald-500">{group.label}</h3>
            <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
              {items.map((theme) => {
                const active = theme.id === selected;
                const thumbMode: Mode = supportsLight(theme) ? mode : "dark";
                return (
                  <button
                    key={theme.id}
                    type="button"
                    onClick={() => onSelect(theme.id)}
                    aria-pressed={active}
                    title={theme.description}
                    className={`group overflow-hidden rounded-xl border text-left transition focus:outline-none focus-visible:ring-2 focus-visible:ring-emerald-400 ${
                      active ? "border-emerald-400 ring-2 ring-emerald-400/40" : "border-slate-800 hover:border-slate-600"
                    }`}
                  >
                    <div className="aspect-[800/440] overflow-hidden bg-slate-900">
                      <img
                        src={demoUrl({ theme: theme.id, mode: thumbMode, hide: [], customTitle: "", layout: "compact", snake: false, news: false, newsLimit: 5, contacts: {} }, theme)}
                        alt={`Miniatura do tema ${theme.name}`}
                        loading="lazy"
                        className="h-full w-full object-cover object-top transition group-hover:scale-[1.03]"
                      />
                    </div>
                    <div className="px-2.5 py-2">
                      <div className={`text-sm font-medium ${active ? "text-emerald-300" : "text-slate-200"}`}>{theme.name}</div>
                      <div className="font-mono text-[11px] text-slate-500">{theme.id}</div>
                    </div>
                  </button>
                );
              })}
            </div>
          </section>
        );
      })}
    </div>
  );
}
