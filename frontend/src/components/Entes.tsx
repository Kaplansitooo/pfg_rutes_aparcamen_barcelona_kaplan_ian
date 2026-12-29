import { dia, hora, nomCategoria } from "../format";
import type { Entes as DadesEntes } from "../tipus";

export function Entes({ entes }: { entes: DadesEntes }) {
  const files = [
    ["Salida", entes.origen?.nom],
    ["Paradas", entes.parades.map((parada) => parada.nom ?? nomCategoria(parada.categoria)).join(", ")],
    ["Destino", entes.desti?.nom],
    ["Llegada", entes.arribada && `${dia(entes.arribada)} a las ${hora(entes.arribada)}`],
    ["Hora de salida", entes.sortida && `${dia(entes.sortida)} a las ${hora(entes.sortida)}`],
  ].filter(([, valor]) => valor);
  if (files.length === 0) return null;
  return (
    <div className="entes">
      <h3>Hemos entendido esto</h3>
      <dl>
        {files.map(([nom, valor]) => (
          <div key={nom}>
            <dt>{nom}</dt>
            <dd>{valor}</dd>
          </div>
        ))}
      </dl>
    </div>
  );
}
