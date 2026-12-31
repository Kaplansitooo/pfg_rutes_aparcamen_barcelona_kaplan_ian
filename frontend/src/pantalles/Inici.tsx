import { type FormEvent, useEffect, useRef, useState } from "react";
import { AvisPetit, Capcalera, Icona } from "../components/Comuns";
import { potDictar, useDictat } from "../dictat";
import { majuscula, quanFa } from "../format";
import type { Recent } from "../tipus";

const MAX_CARACTERS = 500;
const EXEMPLE = "Mañana a las 10 en Plaza España, pasando por una farmacia y un Mercadona";
const BARRES = [18, 34, 46, 28, 50, 36, 22, 40, 26];

export type DadesFrase = {
  frase: string;
  ambAparcament: boolean;
  enCanviarFrase: (frase: string) => void;
  enCanviarAparcament: (actiu: boolean) => void;
  enEnviar: () => void;
  enDictar?: () => void;
};

export function TargetaFrase(props: DadesFrase) {
  const { frase, ambAparcament, enCanviarFrase, enCanviarAparcament, enEnviar, enDictar } = props;
  const camp = useRef<HTMLTextAreaElement>(null);

  function enviar(esdeveniment: FormEvent) {
    esdeveniment.preventDefault();
    if (frase.trim()) enEnviar();
    else camp.current?.focus();
  }

  return (
    <form className="targeta" onSubmit={enviar}>
      <div className="camp-frase">
        <textarea
          id="frase"
          ref={camp}
          aria-label="Escribe a dónde vas y qué necesitas"
          value={frase}
          maxLength={MAX_CARACTERS}
          rows={3}
          enterKeyHint="go"
          placeholder={EXEMPLE}
          onChange={(esdeveniment) => enCanviarFrase(esdeveniment.target.value)}
          onKeyDown={(esdeveniment) => {
            if (esdeveniment.key === "Enter" && !esdeveniment.shiftKey) enviar(esdeveniment);
          }}
        />
        {enDictar && (
          <button type="button" className="rodo micro" aria-label="Dictar la frase" onClick={enDictar}>
            <Icona nom="micro" />
          </button>
        )}
      </div>
      <label className="casella">
        <input
          type="checkbox"
          checked={ambAparcament}
          onChange={(esdeveniment) => enCanviarAparcament(esdeveniment.target.checked)}
        />
        Buscar dónde aparcar
      </label>
      <button type="submit" className="accio">Ver mi ruta</button>
    </form>
  );
}

export type Installacio = { text: string; enInstallar: (() => void) | null; enTancar: () => void };

type Props = Omit<DadesFrase, "enDictar"> & {
  avis: string | null;
  recents: Recent[];
  installacio: Installacio | null;
  enAvisar: (text: string | null) => void;
  enAnarA: (lloc: "casa" | "trabajo") => void;
  enEsborrarRecents: () => void;
  enObrirCompte: () => void;
  enMarca: () => void;
};

export function Inici(props: Props) {
  const { avis, recents, installacio, enAvisar, enAnarA, enEsborrarRecents, enObrirCompte, enMarca, enCanviarFrase } = props;
  const [obert, setObert] = useState(false);
  const dialeg = useRef<HTMLDialogElement>(null);
  const dictat = useDictat((text) => enCanviarFrase(majuscula(text)), enAvisar);
  const dictant = dictat.text !== null;

  useEffect(() => {
    if (obert) dialeg.current?.showModal();
  }, [obert]);

  function triar(frase: string) {
    enCanviarFrase(frase);
    dialeg.current?.close();
  }

  return (
    <main className="pantalla fons">
      <Capcalera enObrirCompte={enObrirCompte} enMarca={enMarca} />
      <h1 className="pregunta" tabIndex={-1} data-titol>
        {dictant ? "Te escucho" : <>¿A dónde <br />te llevo?</>}
      </h1>
      <div className="baix">
        {!dictant && avis && <AvisPetit text={avis} />}
        {!dictant && !avis && installacio && (
          <div className="installar">
            <img src="/icones/icona.svg" alt="" width="44" height="44" />
            <span>{installacio.text}</span>
            {installacio.enInstallar && (
              <button type="button" className="accio petita" onClick={installacio.enInstallar}>
                Instalar
              </button>
            )}
            <button type="button" className="tancar" aria-label="Ahora no" onClick={installacio.enTancar}>
              <Icona nom="tancar" mida={18} />
            </button>
          </div>
        )}
        {dictant ? (
          <div className="targeta">
            <p className="sentit" aria-live="polite">{dictat.text}</p>
            <div className="veu" aria-hidden="true">
              {BARRES.map((alt, index) => (
                <span key={index} style={{ height: alt, animationDuration: `${380 + ((index * 97) % 260)}ms` }} />
              ))}
            </div>
            <button type="button" className="accio" onClick={dictat.acabar}>Terminar</button>
            <button type="button" className="segona" onClick={dictat.cancelar}>Cancelar</button>
          </div>
        ) : (
          <TargetaFrase
            {...props}
            enDictar={
              potDictar
                ? () => {
                    enAvisar(null);
                    dictat.comencar();
                  }
                : undefined
            }
          />
        )}
        {!dictant && (
          <div className="xips">
            <button type="button" onClick={() => enAnarA("casa")}>Casa</button>
            <button type="button" onClick={() => enAnarA("trabajo")}>Trabajo</button>
            {recents.length > 0 && <button type="button" onClick={() => setObert(true)}>Recientes</button>}
          </div>
        )}
        {!dictant && (
          <p className="peu">
            Una IA lee tu frase: no pongas datos personales. Datos de{" "}
            <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener noreferrer">OpenStreetMap</a>,
            Open Data BCN y MITECO.
          </p>
        )}
      </div>
      {obert && (
        <dialog
          ref={dialeg}
          className="full-dialeg"
          aria-labelledby="titol-recents"
          onClose={() => setObert(false)}
          onClick={(esdeveniment) => esdeveniment.target === dialeg.current && dialeg.current.close()}
        >
          <div>
            <div className="fila-titol">
              <h2 id="titol-recents">Rutas recientes</h2>
              <button type="button" className="enllac" onClick={() => dialeg.current?.close()}>Cerrar</button>
            </div>
            <ul className="recents">
              {recents.map((recent) => (
                <li key={recent.quan}>
                  <button type="button" onClick={() => triar(recent.frase)}>
                    <span>{recent.frase}</span>
                    <time>{quanFa(recent.quan)}</time>
                  </button>
                </li>
              ))}
            </ul>
            <div className="fila-titol peu-recents">
              <span>Solo se guardan en este dispositivo.</span>
              <button
                type="button"
                className="enllac"
                onClick={() => {
                  enEsborrarRecents();
                  dialeg.current?.close();
                }}
              >
                Borrar todas
              </button>
            </div>
          </div>
        </dialog>
      )}
    </main>
  );
}

