interface Props {
  src: string;
}

export default function VisitorRadar({ src }: Props) {
  return (
    <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-4">
      <h3 className="mb-3 hud-label text-xs font-semibold tracking-widest text-emerald-500">Radar de visitante</h3>
      <img src={src} alt="Sua localização aproximada, estimada pelo IP" className="max-w-full" />
      <p className="mt-3 text-xs leading-relaxed text-slate-400">
        Este badge mostra a sua cidade aproximada: no momento em que a imagem carrega, o servidor consulta o seu IP
        num serviço de geolocalização e não guarda o IP. Ele <strong className="text-slate-300">não funciona dentro de um README</strong>: o GitHub busca as
        imagens pelo proxy dele (camo), então o servidor só enxergaria o IP do GitHub, nunca o de quem visita o perfil.
      </p>
    </div>
  );
}
