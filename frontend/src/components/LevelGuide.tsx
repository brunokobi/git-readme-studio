import { useI18n } from "../i18n";
import { levelGuide } from "../lib/levels";

/** "How the level changes" panel, shown only for themes whose look depends on the profile's level. */
export default function LevelGuide({ themeId }: { themeId: string }) {
  const { t, lang } = useI18n();
  const guide = levelGuide(themeId, lang);
  if (!guide) return null;
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-4">
      <span className="hud-label text-xs font-semibold tracking-widest text-emerald-500">{t.levelsHeading}</span>
      <h3 className="mt-1 text-sm font-semibold text-slate-100">{guide.title}</h3>
      <p className="mt-1 text-xs leading-relaxed text-slate-400">{guide.how}</p>
      <ul className="mt-3 flex flex-wrap gap-2">
        {guide.tiers.map((tier) => (
          <li
            key={tier.label + tier.rule}
            className="flex items-center gap-2 rounded-lg border bg-slate-950/60 px-2.5 py-1.5"
            style={{ borderColor: `${tier.color}66` }}
          >
            <span className="text-sm font-bold" style={{ color: tier.color }}>
              {tier.label}
            </span>
            <span className="font-mono text-[11px] text-slate-400">{tier.rule}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
