import { useEffect, useState } from "react";
import { ubicacioSiHiHaPermis } from "../api";
import { Capcalera, Enllacos } from "../components/Comuns";
import { distancia, mapsFins, textDistancia } from "../format";
import type { Pas } from "../passos";
import type { Resposta } from "../tipus";

type Props = {
  resposta: Resposta;
  passos: Pas[];
  enArribar: () => void;
  enObrirMaps: () => void;
  enVeureRuta: () => void;
  enEditarFrase: () => void;
  enAltraRuta: () => void;
  enObrirCompte: () => void;
};

export function Tornada(props: Props) {
  const { resposta, passos, enArribar, enObrirMaps, enVeureRuta, enEditarFrase, enAltraRuta, enObrirCompte } = props;
  const [metres, setMetres] = useState<number | null>(null);
  const desti = resposta.entes?.desti;
  const nom = desti?.nom ?? "tu destino";
  const ambAparcament = resposta.aparcament !== null;

  useEffect(() => {
    ubicacioSiHiHaPermis().then((ubicacio) => ubicacio && desti && setMetres(distancia(ubicacio, desti)));
  }, [desti]);

  return (
    <main className="pantalla fons">
      <Capcalera enObrirCompte={enObrirCompte} />
      <h1 tabIndex={-1} data-titol>¿Ya has llegado?</h1>
      <p className="gran">
        {metres === null ? `Tu ruta a ${nom} sigue guardada.` : `Estás a ${textDistancia(metres)} de ${nom}.`}
      </p>
      <div className="baix">
        <div className="targeta">
          <h2>Tu ruta</h2>
          <ol className="passos-petits">
            {passos.map((pas, index) => (
              <li key={index}>
                <span className="bola" aria-hidden="true" style={{ background: pas.color }}>{index + 1}</span>
                <span>{pas.titol}</span>
                <time>{pas.hora}</time>
              </li>
            ))}
          </ol>
          <button type="button" className="accio" onClick={enArribar}>
            {ambAparcament ? "Sí, busca dónde aparcar" : "Sí, he llegado"}
          </button>
          <Enllacos
            enllacos={resposta.enllacos.filter((enllac) => enllac.tipus === "ruta")}
            text="Todavía no, volver a Google Maps"
            secundari
            enObrir={enObrirMaps}
          />
          {desti && (
            <a
              className="segona"
              href={mapsFins(desti, "driving")}
              target="_blank"
              rel="noopener noreferrer"
              onClick={enObrirMaps}
            >
              Ir directo al destino
            </a>
          )}
        </div>
        <div className="xips">
          <button type="button" onClick={enVeureRuta}>Ver ruta</button>
          <button type="button" onClick={enEditarFrase}>Editar frase</button>
          <button type="button" onClick={enAltraRuta}>Otra ruta</button>
        </div>
      </div>
    </main>
  );
}
