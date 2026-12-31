import { AvisPetit, Credits, Enllacos } from "../components/Comuns";
import { durada, hora, quanSurt } from "../format";
import type { Pas } from "../passos";
import type { Avis, Enllac, Ruta as DadesRuta } from "../tipus";

type Props = {
  ruta: DadesRuta;
  passos: Pas[];
  actiu: number | null;
  avisos: Avis[];
  enllacos: Enllac[];
  ambAparcament: boolean;
  enTriar: (index: number | null) => void;
  enObrirMaps: () => void;
  enAparcar: () => void;
};

export function Ruta(props: Props) {
  const { ruta, passos, actiu, avisos, enllacos, ambAparcament, enTriar, enObrirMaps, enAparcar } = props;

  if (actiu !== null) {
    const pas = passos[actiu];
    const ultim = actiu === passos.length - 1;
    return (
      <>
        <div className="progres" aria-hidden="true">
          {passos.map((p, index) => (
            <span key={index} style={index <= actiu ? { background: p.color } : undefined} />
          ))}
        </div>
        <div className="desplaca un-pas" aria-live="polite">
          <div className="fila-titol">
            <p className="numero-pas">Paso {actiu + 1} de {passos.length}</p>
            <button type="button" className="enllac" onClick={() => enTriar(null)}>Ver todo</button>
          </div>
          <h1 className="titol-pas" tabIndex={-1} data-titol>
            <span>{pas.titol}</span>
            <time>{pas.hora}</time>
          </h1>
          <p className="suau">{pas.detall}</p>
          {pas.avis && <AvisPetit text={pas.avis} />}
        </div>
        <div className="dos-botons">
          <button type="button" className="segona" disabled={actiu === 0} onClick={() => enTriar(actiu - 1)}>Anterior</button>
          {!ultim && <button type="button" className="segona" onClick={() => enTriar(actiu + 1)}>Siguiente</button>}
          {ultim && ambAparcament && <button type="button" className="segona" onClick={enAparcar}>Dónde aparcar</button>}
        </div>
        <Enllacos enllacos={enllacos} text="Empezar en Google Maps" enObrir={enObrirMaps} />
      </>
    );
  }

  return (
    <>
      <div className="desplaca">
        <h1 tabIndex={-1} data-titol>{quanSurt(ruta.sortida)}</h1>
        <p className="suau">Llegas a las {hora(ruta.arribada_desti)}, {durada(ruta.temps_total_min)} en total. Toca un paso para verlo en el mapa.</p>
        {avisos.map((avis) => <AvisPetit key={avis.codi + avis.text} text={avis.text} />)}
        <ol className="passos">
          {passos.map((pas, index) => (
            <li key={index}>
              <button type="button" onClick={() => enTriar(index)}>
                <span className="bola" aria-hidden="true" style={{ background: pas.color }}>{index + 1}</span>
                <span className="text-pas">
                  <b>{pas.titol}</b>
                  {pas.avis ? <span className="alerta">{pas.avis}</span> : pas.resum}
                </span>
                <time>{pas.hora}</time>
              </button>
            </li>
          ))}
        </ol>
      </div>
      <Enllacos enllacos={enllacos} text="Empezar en Google Maps" enObrir={enObrirMaps} />
      <Credits />
    </>
  );
}
