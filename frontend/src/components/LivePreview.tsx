import { useEffect, useState } from "react";

interface Props {
  src: string;
  isSample: boolean;
  username: string;
  kind?: "card" | "snake" | "news";
}

export default function LivePreview({ src, isSample, username, kind = "card" }: Props) {
  const what = kind === "snake" ? "Minijogo" : kind === "news" ? "Notícias de IA" : "Card";
  const [loading, setLoading] = useState(true);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    setLoading(true);
    setFailed(false);
  }, [src]);

  return (
    <div className="relative overflow-hidden rounded-2xl border border-slate-800 bg-[repeating-conic-gradient(#0f172a_0%_25%,#111b31_0%_50%)] bg-[length:24px_24px] p-3 sm:p-5">
      <div className="mb-3 flex items-center justify-between text-xs text-slate-400">
        <span>{kind === "news" ? `${what}, ao vivo` : isSample ? `${what} com um perfil de exemplo` : `${what} de @${username}`}</span>
        {loading && !failed && <span className="animate-pulse text-emerald-300">gerando…</span>}
      </div>
      {failed ? (
        <div className="flex min-h-40 items-center justify-center rounded-xl border border-dashed border-rose-500/50 text-sm text-rose-300">
          Não foi possível falar com o servidor. Tente de novo em instantes.
        </div>
      ) : (
        <img
          key={src}
          src={src}
          alt={isSample ? `${what} de exemplo` : `${what} de @${username}`}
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
