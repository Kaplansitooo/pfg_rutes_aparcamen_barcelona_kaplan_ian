import { useEffect, useRef, useState } from "react";
import { demanarRuta, despertarServidor, ErrorApi, obtenirUbicacio } from "./api";
import { Aparcament } from "./components/Aparcament";
import { Avisos } from "./components/Avisos";
import { Entes } from "./components/Entes";
import { Formulari } from "./components/Formulari";
import { Recorregut } from "./components/Recorregut";
import type { Resposta } from "./tipus";

const ESPERA_LLARGA_MS = 6_000;
const AVIS_JA_VISIBLE = "enllac_partit";

const TITOLS: Record<Resposta["estat"], string> = {
  ok: "",
  falta_informacio: "Nos falta un dato",
  sense_ruta: "No hay ninguna ruta posible a esa hora",
  no_disponible: "No hemos podido leer tu frase",
};

export function App() {
  const [frase, setFrase] = useState("");
  const [ambAparcament, setAmbAparcament] = useState(true);
  const [carregant, setCarregant] = useState(false);
  const [esperaLlarga, setEsperaLlarga] = useState(false);
  const [resposta, setResposta] = useState<Resposta | null>(null);
  const [error, setError] = useState<string | null>(null);
  const camp = useRef<HTMLTextAreaElement>(null);
  const zonaResultat = useRef<HTMLDivElement>(null);

  useEffect(() => {
    despertarServidor().catch(() => undefined);
  }, []);

  useEffect(() => {
    if (!carregant) return;
    const temporitzador = setTimeout(() => setEsperaLlarga(true), ESPERA_LLARGA_MS);
    return () => {
      clearTimeout(temporitzador);
      setEsperaLlarga(false);
    };
  }, [carregant]);

  useEffect(() => {
    if (resposta || error) zonaResultat.current?.querySelector<HTMLElement>("h2")?.focus();
  }, [resposta, error]);

  async function crearRuta() {
    setCarregant(true);
    setResposta(null);
    setError(null);
    try {
      setResposta(await demanarRuta(frase.trim(), await obtenirUbicacio(), ambAparcament));
    } catch (motiu) {
      setError(motiu instanceof ErrorApi ? motiu.message : "Algo ha fallado. Vuelve a intentarlo.");
    } finally {
      setCarregant(false);
    }
  }

  const avisos = resposta?.avisos.filter((avis) => avis.codi !== AVIS_JA_VISIBLE) ?? [];
  const enllacos = (tipus: string) => resposta?.enllacos.filter((enllac) => enllac.tipus === tipus) ?? [];

  return (
    <>
      <header>
        <h1>Rutas y aparcamiento en Barcelona</h1>
        <Formulari
          frase={frase}
          ambAparcament={ambAparcament}
          carregant={carregant}
          camp={camp}
          enCanviarFrase={setFrase}
          enCanviarAparcament={setAmbAparcament}
          enEnviar={crearRuta}
        />
      </header>
      <main ref={zonaResultat}>
        <p className="estat" role="status">
          {carregant &&
            (esperaLlarga
              ? "El servidor se está despertando. La primera ruta puede tardar hasta un minuto."
              : "Buscando paradas abiertas y sitio para aparcar…")}
        </p>
        {error && (
          <section>
            <h2 tabIndex={-1}>No hemos podido crear la ruta</h2>
            <p>{error}</p>
          </section>
        )}
        {resposta && resposta.estat !== "ok" && (
          <section>
            <h2 tabIndex={-1}>{TITOLS[resposta.estat]}</h2>
            <Avisos avisos={avisos} />
            {resposta.entes && <Entes entes={resposta.entes} />}
            <button type="button" className="secundari" onClick={() => camp.current?.focus()}>
              Cambiar la frase
            </button>
          </section>
        )}
        {resposta?.estat === "ok" && resposta.ruta && resposta.entes && (
          <>
            <Recorregut
              ruta={resposta.ruta}
              origen={resposta.entes.origen}
              desti={resposta.entes.desti}
              avisos={avisos}
              enllacos={enllacos("ruta")}
            />
            {resposta.aparcament && (
              <Aparcament
                aparcament={resposta.aparcament}
                estadaMin={resposta.entes.estada_min}
                enllacos={enllacos("aparcament")}
              />
            )}
          </>
        )}
      </main>
      <footer>
        <p>
          Datos de <a href="https://www.openstreetmap.org/copyright">colaboradores de OpenStreetMap</a>, Open Data BCN y
          el Ministerio para la Transición Ecológica. Comprueba siempre la señal antes de aparcar.
        </p>
      </footer>
    </>
  );
}
