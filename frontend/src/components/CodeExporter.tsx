import { useState } from "react";
import { useI18n } from "../i18n";
import type { ExportFormat } from "../types";

interface Props {
  snippets: Record<ExportFormat, string>;
  disabled: boolean;
}

const TABS: { id: ExportFormat; label: string }[] = [
  { id: "readme", label: "" },  // label is translated (m.exporter.readmeTab)
  { id: "markdown", label: "Markdown" },
  { id: "html", label: "HTML" },
  { id: "actions", label: "GitHub Actions" },
];

async function copyText(text: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    const area = document.createElement("textarea");
    area.value = text;
    area.setAttribute("readonly", "");
    area.style.position = "fixed";
    area.style.opacity = "0";
    document.body.appendChild(area);
    area.select();
    const ok = document.execCommand("copy");
    area.remove();
    return ok;
  }
}

export default function CodeExporter({ snippets, disabled }: Props) {
  const [tab, setTab] = useState<ExportFormat>("readme");
  const [copied, setCopied] = useState<ExportFormat | null>(null);
  const { t: m } = useI18n();

  const onCopy = async () => {
    if (disabled) return;
    if (await copyText(snippets[tab])) {
      setCopied(tab);
      window.setTimeout(() => setCopied(null), 1800);
    }
  };

  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/60">
      <div className="flex flex-wrap items-center gap-1 border-b border-slate-800 p-2" role="tablist">
        {TABS.map((t) => (
          <button
            key={t.id}
            type="button"
            role="tab"
            aria-selected={tab === t.id}
            onClick={() => setTab(t.id)}
            className={`rounded-lg px-3 py-1.5 text-sm transition ${
              tab === t.id ? "bg-slate-800 text-white" : "text-slate-400 hover:text-slate-200"
            }`}
          >
            {t.id === "readme" ? m.exporter.readmeTab : t.label}
          </button>
        ))}
        <button
          type="button"
          onClick={onCopy}
          disabled={disabled}
          className="ml-auto rounded-lg bg-emerald-500 px-4 py-1.5 text-sm font-semibold text-slate-950 transition hover:bg-emerald-400 disabled:cursor-not-allowed disabled:bg-slate-700 disabled:text-slate-400"
        >
          {copied === tab ? m.exporter.copied : m.exporter.copy}
        </button>
      </div>
      <p className="px-4 pt-3 text-xs text-slate-400">{disabled ? m.exporter.needUser : m.exporter.hints[tab]}</p>
      <pre className="max-h-80 overflow-auto p-4 font-mono text-[12.5px] leading-relaxed text-slate-200 whitespace-pre-wrap break-all">
        {disabled ? "…" : snippets[tab]}
      </pre>
    </div>
  );
}
