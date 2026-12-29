import { durada, euros, nomZona } from "../format";
import type { Aparcament as DadesAparcament, Enllac, LlocAparcament } from "../tipus";
import { Avisos } from "./Avisos";
import { Enllacos } from "./Enllacos";

function preu(lloc: LlocAparcament): string {
  if (lloc.estat === "gratuit") return "Gratis";
  if (lloc.estat === "pagament" && lloc.cost_euros !== null) return `${euros(lloc.cost_euros)} €`;
  return "Precio desconocido";
}

type Props = { aparcament: DadesAparcament; estadaMin: number; enllacos: Enllac[] };

export function Aparcament({ aparcament, estadaMin, enllacos }: Props) {
  const { parades, reserva } = aparcament;
  if (parades.length === 0 && reserva === null) return null;
  return (
    <section aria-labelledby="titol-aparcament">
      <h2 id="titol-aparcament">Dónde aparcar</h2>
      {parades.length > 0 && (
        <>
          <p className="ajuda">
            Precio para {durada(estadaMin)}. Las plazas son las que hay en la calle, no las que están libres.
          </p>
          <ol className="vorera">
            {parades.map((lloc) => (
              <li key={lloc.identificador} data-zona={lloc.tipus}>
                <h3>{nomZona(lloc.tipus)}</h3>
                <p className="preu">{preu(lloc)}</p>
                <p>
                  A {lloc.minuts_a_peu} min a pie{lloc.places !== null && `, ${lloc.places} plazas`}
                </p>
                <Avisos avisos={lloc.avisos} />
              </li>
            ))}
          </ol>
        </>
      )}
      {reserva && (
        <div className="reserva">
          <h3>{parades.length > 0 ? "Si no encuentras sitio" : "Parking cerrado"}</h3>
          <p>
            {reserva.nom}, a {reserva.minuts_a_peu} min a pie de tu destino.
          </p>
          <Avisos avisos={reserva.avisos} />
        </div>
      )}
      <Enllacos enllacos={enllacos} text="Abrir la ruta de aparcamiento" />
    </section>
  );
}
