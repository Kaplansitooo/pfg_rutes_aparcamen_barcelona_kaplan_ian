import type { ReactNode } from "react";
import type { Enllac } from "../tipus";

type Nom = "usuari" | "micro" | "avis" | "tancar";

const DIBUIXOS: Record<Nom, ReactNode> = {
  usuari: (
    <>
      <circle cx="12" cy="8" r="4" />
      <path d="M4.5 20.5c1-4 4-6 7.5-6s6.5 2 7.5 6" />
    </>
  ),
  micro: (
    <>
      <rect x="9" y="3" width="6" height="11" rx="3" />
      <path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3" />
    </>
  ),
  avis: <path d="M12 3.5 22 20.5H2ZM12 10v5M12 17.4v.6" />,
  tancar: <path d="M5 5l14 14M19 5 5 19" />,
};

export function Icona({ nom, mida = 22 }: { nom: Nom; mida?: number }) {
  return (
    <svg
      aria-hidden="true"
      width={mida}
      height={mida}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2.2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      {DIBUIXOS[nom]}
    </svg>
  );
}

export function Capcalera({ enObrirCompte, enMarca }: { enObrirCompte: () => void; enMarca?: () => void }) {
  return (
    <header className="capcalera">
      {enMarca ? (
        <button type="button" className="marca" aria-label="VORAM, ver la animación" onClick={enMarca}>VORAM</button>
      ) : (
        <p className="marca">VORAM</p>
      )}
      <button type="button" className="rodo" aria-label="Tu cuenta" onClick={enObrirCompte}>
        <Icona nom="usuari" />
      </button>
    </header>
  );
}

export const AvisPetit = ({ text }: { text: string }) => (
  <p className="avis-petit" role="status">
    <Icona nom="avis" mida={18} />
    {text}
  </p>
);

type PropsEnllacos = { enllacos: Enllac[]; text: string; secundari?: boolean; enObrir: () => void };

export const Enllacos = ({ enllacos, text, secundari, enObrir }: PropsEnllacos) => (
  <>
    {enllacos.map((enllac, index) => (
      <a
        key={enllac.url}
        className={index === 0 && !secundari ? "accio" : "segona"}
        href={enllac.url}
        target="_blank"
        rel="noopener noreferrer"
        onClick={enObrir}
      >
        {index === 0 ? text : `Parte ${index + 1} de ${enllacos.length}`}
      </a>
    ))}
  </>
);

export const Credits = () => (
  <p className="credits">
    <a href="https://openfreemap.org" target="_blank" rel="noopener noreferrer">OpenFreeMap</a>{" "}
    <a href="https://www.openmaptiles.org" target="_blank" rel="noopener noreferrer">© OpenMapTiles</a>, datos de{" "}
    <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener noreferrer">OpenStreetMap</a>
  </p>
);
