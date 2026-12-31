import { AvisPetit, Credits, Enllacos } from "../components/Comuns";
import { adrecaZona, durada, euros, mapsFins, zona } from "../format";
import type { Aparcament, Avis, Enllac, Lloc, ZonaAparcament } from "../tipus";

function preu(lloc: ZonaAparcament): string {
  if (lloc.estat === "gratuit") return "Gratis";
  if (lloc.estat === "pagament" && lloc.cost_euros !== null) return `${euros(lloc.cost_euros)} €`;
  return "Sin precio";
}

type Props = {
  aparcament: Aparcament;
  desti: Lloc | null;
  estadaMin: number;
  avisos: Avis[];
  enllacos: Enllac[];
  enObrirMaps: () => void;
};

export function Aparcar({ aparcament, desti, estadaMin, avisos, enllacos, enObrirMaps }: Props) {
  const { parades, reserva } = aparcament;
  const total = parades.length;
  const nomReserva = reserva?.nom ? `${reserva.nom}, ` : "";
  const propis: Enllac[] =
    enllacos.length > 0 || (total === 0 && !reserva)
      ? enllacos
      : [{ tipus: "aparcament", etiqueta: "", url: mapsFins(parades[0] ?? reserva!, "driving") }];
  const text = total > 1 ? `Abrir las ${total} zonas en Google Maps` : "Abrir en Google Maps";

  return (
    <>
      <div className="desplaca">
        <h1 tabIndex={-1} data-titol>
          {total > 1 ? "Busca sitio en este orden" : total === 1 ? "Aparca en esta zona" : reserva ? "Ve a este parking" : "No hay sitio cerca"}
        </h1>
        {total > 0 && (
          <p className="suau">Precio para {durada(estadaMin)}. Mira siempre la señal antes de aparcar.</p>
        )}
        {avisos.map((avis) => <AvisPetit key={avis.codi + avis.text} text={avis.text} />)}
        <ol className="passos">
          {parades.map((lloc, index) => {
            const { nom, color } = zona(lloc.tipus);
            const avis = lloc.avisos.filter((a) => a.codi !== "comprovar_senyal").map((a) => a.text).join(" ");
            const dades = [nom, lloc.places !== null && `${lloc.places} plazas`, `${lloc.minuts_a_peu} min a pie`];
            return (
              <li key={lloc.identificador} className="zona">
                <span className="bola" aria-hidden="true" style={{ background: color }}>{index + 1}</span>
                <span className="text-pas">
                  <b>{lloc.adreca ? adrecaZona(lloc.adreca) : `Zona ${nom.toLowerCase()}`}</b>
                  {dades.filter(Boolean).join(", ")}
                  {avis && <span className="alerta">{avis}</span>}
                </span>
                <b className="preu">{preu(lloc)}</b>
              </li>
            );
          })}
        </ol>
        {reserva && (
          <p className="suau reserva">
            <b>{total > 0 ? "Si no encuentras sitio, " : "Parking cerrado: "}</b>
            {total > 0 ? "hay un parking cerrado: " : ""}
            {nomReserva}a {reserva.minuts_a_peu} min a pie. {reserva.avisos.map((a) => a.text).join(" ")}
          </p>
        )}
      </div>
      <Enllacos enllacos={propis} text={text} enObrir={enObrirMaps} />
      {desti && (
        <a className="segona" href={mapsFins(desti, "walking")} target="_blank" rel="noopener noreferrer" onClick={enObrirMaps}>
          Ya he aparcado, ir a pie al destino
        </a>
      )}
      <Credits />
    </>
  );
}
