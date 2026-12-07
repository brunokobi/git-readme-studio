import { useI18n } from "../i18n";
import { MAX_STACK } from "../lib/studio";
import type { StackCatalog } from "../types";

interface Props {
  catalog: StackCatalog | null;
  selected: string[];
  onChange: (next: string[]) => void;
}

/** Technology chips grouped by category; the order they are clicked is the order on the card. */
export default function StackPicker({ catalog, selected, onChange }: Props) {
  const { t } = useI18n();
  const toggle = (id: string) =>
    onChange(selected.includes(id) ? selected.filter((s) => s !== id) : selected.length < MAX_STACK ? [...selected, id] : selected);

  return (
    <details className="group rounded-lg border border-slate-700 p-3" open={selected.length > 0}>
      <summary className="cursor-pointer select-none text-sm text-white">
        {t.stackLabel} <span className="text-xs text-slate-400">{t.stackOptional}</span>
        {selected.length > 0 && <span className="ml-2 text-xs text-emerald-300">{selected.length}/{MAX_STACK}</span>}
      </summary>
      <div className="mt-2 flex items-start justify-between gap-3">
        <p className="text-xs text-slate-400">{t.stackHint}</p>
        {selected.length > 0 && (
          <button type="button" onClick={() => onChange([])} className="shrink-0 text-xs text-rose-300 hover:text-rose-200">
            {t.stackClear}
          </button>
        )}
      </div>
      {catalog ? (
        <div className="mt-3 space-y-3">
          {catalog.categories.map((cat) => (
            <div key={cat}>
              <span className="mb-1.5 block text-[11px] font-semibold uppercase tracking-wider text-slate-500">
                {t.stackCategories[cat] ?? cat}
              </span>
              <div className="flex flex-wrap gap-1.5">
                {catalog.techs
                  .filter((tech) => tech.category === cat)
                  .map((tech) => {
                    const on = selected.includes(tech.id);
                    return (
                      <button
                        key={tech.id}
                        type="button"
                        aria-pressed={on}
                        onClick={() => toggle(tech.id)}
                        className={`rounded-full border px-2.5 py-0.5 text-xs transition ${
                          on
                            ? "border-emerald-400 bg-emerald-500/15 text-emerald-200"
                            : "border-slate-700 text-slate-300 hover:border-slate-500"
                        }`}
                      >
                        {tech.name}
                      </button>
                    );
                  })}
              </div>
            </div>
          ))}
        </div>
      ) : (
        <p className="mt-3 text-xs text-slate-500">…</p>
      )}
    </details>
  );
}
