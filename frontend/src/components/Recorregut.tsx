import { dia, durada, euros, hora, nomCategoria } from "../format";
import type { Avis, Enllac, Lloc, Ruta } from "../tipus";
import { Avisos } from "./Avisos";
import { Enllacos } from "./Enllacos";

type Props = { ruta: Ruta; origen: Lloc | null; desti: Lloc | null; avisos: Avis[]; enllacos: Enllac[] };

export function Recorregut({ ruta, origen, desti, avisos, enllacos }: Props) {
  return (
    <section aria-labelledby="titol-ruta">
      <h2 id="titol-ruta" tabIndex={-1}>
        {dia(ruta.sortida)}, sal a las {hora(ruta.sortida)} y llega a las {hora(ruta.arribada_desti)}
      </h2>
      <Avisos avisos={avisos} />
      <ol className="recorregut">
        <li>
          <time dateTime={ruta.sortida}>{hora(ruta.sortida)}</time>
          <div>
            <h3>{origen?.nom ?? "Tu ubicación"}</h3>
            <p>Salida</p>
          </div>
        </li>
        {ruta.parades.map((parada) => (
          <li key={`${parada.arribada}-${parada.latitud}`}>
            <time dateTime={parada.arribada}>{hora(parada.arribada)}</time>
            <div>
              <h3>{parada.nom ?? nomCategoria(parada.categoria)}</h3>
              <p>
                {nomCategoria(parada.categoria)}, {durada(parada.durada_min)} de parada
                {parada.preu_litre !== null && `, ${euros(parada.preu_litre, 3)} €/l`}
              </p>
              <Avisos avisos={parada.avisos} />
            </div>
          </li>
        ))}
        <li className="final">
          <time dateTime={ruta.arribada_desti}>{hora(ruta.arribada_desti)}</time>
          <div>
            <h3>{desti?.nom ?? "Destino"}</h3>
            <p>Llegada, {durada(ruta.temps_total_min)} en total</p>
          </div>
        </li>
      </ol>
      <Enllacos enllacos={enllacos} text="Abrir la ruta en Google Maps" />
    </section>
  );
}
