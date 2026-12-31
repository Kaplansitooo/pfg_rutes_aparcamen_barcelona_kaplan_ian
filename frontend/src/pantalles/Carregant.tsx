import { useEffect, useState } from "react";
import { Capcalera } from "../components/Comuns";

const CAMI = "M14 170H90L112 148V96L134 74H214L236 52V18H336";
const ESPERA_LLARGA_MS = 5_000;

export function Carregant({ ambAparcament, enObrirCompte }: { ambAparcament: boolean; enObrirCompte: () => void }) {
  const [llarga, setLlarga] = useState(false);

  useEffect(() => {
    const rellotge = setTimeout(() => setLlarga(true), ESPERA_LLARGA_MS);
    return () => clearTimeout(rellotge);
  }, []);

  return (
    <main className="pantalla fons">
      <Capcalera enObrirCompte={enObrirCompte} />
      <div className="calculant">
        <svg aria-hidden="true" viewBox="0 0 350 190">
          <path className="cami" d={CAMI} />
          <path className="avanc" pathLength={100} d={CAMI} />
          <circle className="inici" cx="14" cy="170" r="12" />
          <circle className="final" cx="336" cy="18" r="12" />
        </svg>
        <h1 tabIndex={-1} data-titol>Trazando tu ruta</h1>
        <p role="status">{ambAparcament ? "Buscamos paradas abiertas y sitio para aparcar." : "Buscamos paradas abiertas."}</p>
      </div>
      <p className="nota-baix" data-visible={llarga}>
        {llarga && "A veces tarda hasta un minuto en arrancar."}
      </p>
    </main>
  );
}
