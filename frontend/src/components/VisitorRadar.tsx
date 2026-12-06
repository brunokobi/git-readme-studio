import { useI18n } from "../i18n";

interface Props {
  src: string;
}

export default function VisitorRadar({ src }: Props) {
  const { t } = useI18n();
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-4">
      <h3 className="mb-3 hud-label text-xs font-semibold tracking-widest text-emerald-500">{t.radar.title}</h3>
      <img src={src} alt={t.radar.alt} className="max-w-full" />
      <p className="mt-3 text-xs leading-relaxed text-slate-400">
        {t.radar.before}
        <strong className="text-slate-300">{t.radar.strong}</strong>
        {t.radar.after}
      </p>
    </div>
  );
}
