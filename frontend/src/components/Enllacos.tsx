import type { Enllac } from "../tipus";

export function Enllacos({ enllacos, text }: { enllacos: Enllac[]; text: string }) {
  if (enllacos.length === 0) return null;
  return (
    <div className="enllacos">
      {enllacos.map((enllac, index) => (
        <a key={enllac.url} className="accio" href={enllac.url} target="_blank" rel="noopener noreferrer">
          {enllacos.length === 1 ? text : `${text}, parte ${index + 1} de ${enllacos.length}`}
        </a>
      ))}
      {enllacos.length > 1 && (
        <p className="ajuda">Google Maps admite pocas paradas por enlace. Abre la parte siguiente al acabar cada una.</p>
      )}
    </div>
  );
}
