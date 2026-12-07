import type { Mode, ThemeInfo } from "../types";
import { demoUrl, supportsLight } from "../lib/studio";
import { useI18n } from "../i18n";

interface Props {
  themes: ThemeInfo[];
  selected: string;
  /** the mode the user picked as a filter, or null to show every theme in its own default mode */
  mode: Mode | null;
  onSelect: (id: string) => void;
}

export default function ThemeSelector({ themes, selected, mode, onSelect }: Props) {
  const { t, lang } = useI18n();
  return (
    <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
      {themes.map((theme) => {
        const active = theme.id === selected;
        const preferred: Mode = mode ?? (theme.default_mode === "light" ? "light" : "dark");
        const thumbMode: Mode = supportsLight(theme) ? preferred : "dark";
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
                src={demoUrl({ theme: theme.id, mode: thumbMode, hide: [], customTitle: "", layout: "compact", snake: false, news: false, newsLimit: 5, madeWith: false, stack: [], achievements: false, lang, contacts: {} }, theme)}
                alt={t.thumbAlt(theme.name)}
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
  );
}
