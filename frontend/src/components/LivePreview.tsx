import { useEffect, useState } from "react";
import { useI18n } from "../i18n";

interface Props {
  src: string;
  isSample: boolean;
  username: string;
  kind?: "card" | "snake" | "news" | "stack" | "achievements";
}

export default function LivePreview({ src, isSample, username, kind = "card" }: Props) {
  const { t } = useI18n();
  const p = t.preview;
  const what = { card: p.card, snake: p.game, news: p.news, stack: p.stack, achievements: p.achievements }[kind];
  const [loading, setLoading] = useState(true);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    setLoading(true);
    setFailed(false);
  }, [src]);

  return (
    <div className="relative overflow-hidden rounded-2xl border border-slate-800 bg-[repeating-conic-gradient(#000_0%_25%,#03120a_0%_50%)] bg-[length:24px_24px] p-3 sm:p-5">
      <div className="mb-3 flex items-center justify-between text-xs text-slate-400">
        <span>{kind === "news" ? p.live(what) : kind === "stack" ? what : isSample ? p.sample(what) : p.ofUser(what, username)}</span>
        {loading && !failed && <span className="animate-pulse text-emerald-300">{p.generating}</span>}
      </div>
      {failed ? (
        <div className="flex min-h-40 items-center justify-center rounded-xl border border-dashed border-rose-500/50 text-sm text-rose-300">
          {p.serverError}
        </div>
      ) : (
        <img
          key={src}
          src={src}
          alt={isSample ? p.sampleAlt(what) : p.ofUser(what, username)}
          onLoad={() => setLoading(false)}
          onError={() => {
            setLoading(false);
            setFailed(true);
          }}
          className={`mx-auto w-full max-w-[800px] transition-opacity duration-300 ${loading ? "opacity-40" : "opacity-100"}`}
        />
      )}
    </div>
  );
}
