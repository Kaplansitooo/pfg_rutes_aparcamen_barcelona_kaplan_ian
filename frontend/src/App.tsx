import { lazy, Suspense, useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { demanarRuta, despertarServidor, ErrorApi, obtenirUbicacio, veureLlocs } from "./api";
import { Capcalera, Credits } from "./components/Comuns";
import type { Linia, Marca } from "./components/Mapa";
import { desar, llegir } from "./desat";
import { esIphone, jaInstallada, useAmpla, useInstallar, useNit } from "./entorn";
import { hora, hores, quanSurt, zona } from "./format";
import { useNavegacio } from "./navegacio";
import { Aparcar } from "./pantalles/Aparcar";
import { Carregant } from "./pantalles/Carregant";
import { Compte } from "./pantalles/Compte";
import { Entrada } from "./pantalles/Entrada";
import { Falta } from "./pantalles/Falta";
import { Inici, type Installacio, TargetaFrase } from "./pantalles/Inici";
import { Ruta } from "./pantalles/Ruta";
import { Tornada } from "./pantalles/Tornada";
import { passosDe, tramsDe } from "./passos";
import type { Avis, LlocDesat, Punt, Recent, RutaDesada, Sessio, Ubicacio } from "./tipus";

const carregarMapa = () => import("./components/Mapa");
const Mapa = lazy(carregarMapa);

const MAX_RECENTS = 5;
const ESPERA_MAPA_MS = 5_000;
const HORES_VIGENT = -4;
const AVISOS_APARCAR = ["sense_aparcament", "poques_opcions", "sense_reserva", "radi_ampliat", "temps_ampliat"];
const SESSIO_CADUCADA = "Tu sesión ha caducado. Entra otra vez para usar tus lugares.";

const avui = () => new Date().toDateString();
const unir = (avisos: Avis[]) => avisos.map((avis) => avis.text).join(" ");
const senseMoviment = () => matchMedia("(prefers-reduced-motion: reduce)").matches;

function rutaDesada(): RutaDesada | null {
  const desada = llegir<RutaDesada | null>("ruta", null);
  return desada?.resposta.ruta && hores(desada.resposta.ruta.arribada_desti) > HORES_VIGENT ? desada : null;
}

export function App() {
  const [frase, setFrase] = useState(() => (location.hash || rutaDesada()?.oberta ? (rutaDesada()?.frase ?? "") : ""));
  const [ambAparcament, setAmbAparcament] = useState(() => llegir("aparcament", true));
  const [carregant, setCarregant] = useState(false);
  const [avis, setAvis] = useState<string | null>(null);
  const [desada, setDesada] = useState(rutaDesada);
  const [pendent, setPendent] = useState<RutaDesada | null>(null);
  const [actiu, setActiu] = useState<number | null>(null);
  const [recents, setRecents] = useState(() => llegir<Recent[]>("recents", []));
  const [sessio, setSessio] = useState(() => llegir<Sessio | null>("sessio", null));
  const [llocs, setLlocs] = useState(() => llegir<LlocDesat[]>("llocs", []));
  const [nomNou, setNomNou] = useState("");
  const [entrada, setEntrada] = useState(() => llegir("entrada", "") !== avui() && !senseMoviment());
  const [installarTancat, setInstallarTancat] = useState(() => llegir("installar", false));
  const [copiat, setCopiat] = useState(false);
  const [altFull, setAltFull] = useState(0);
  const torn = useRef(0);
  const full = useRef<HTMLDivElement>(null);

  const cancelar = useCallback(() => {
    torn.current += 1;
    setCarregant(false);
    setActiu(null);
  }, []);
  const { pantalla: demanada, anar, tornar } = useNavegacio(cancelar);
  const pantalla =
    ((demanada === "ruta" || demanada === "tornada") && !desada) ||
    (demanada === "aparcar" && !desada?.resposta.aparcament) ||
    (demanada === "falta" && !pendent)
      ? "inici"
      : demanada;
  const nit = useNit(pantalla === "compte");
  const ampla = useAmpla();
  const esdevenimentInstallar = useInstallar();

  const passos = useMemo(() => (desada ? passosDe(desada) : []), [desada]);
  const resposta = desada?.resposta ?? null;
  const aparcament = resposta?.aparcament ?? null;
  const enMapa = !carregant && (pantalla === "ruta" || pantalla === "aparcar");

  const tancarSessio = useCallback(() => {
    setSessio(null);
    setLlocs([]);
    desar("sessio", null);
    desar("llocs", null);
  }, []);

  const guardarLlocs = useCallback((nous: LlocDesat[]) => {
    setLlocs(nous);
    desar("llocs", nous);
  }, []);

  const guardarRuta = useCallback((nova: RutaDesada | null) => {
    setDesada(nova);
    desar("ruta", nova);
  }, []);

  useEffect(() => {
    despertarServidor().catch(() => undefined);
    if (rutaDesada()?.oberta === "ruta") anar("tornada", true);
    const rellotge = setTimeout(() => carregarMapa().catch(() => undefined), ESPERA_MAPA_MS);
    return () => clearTimeout(rellotge);
  }, [anar]);

  useEffect(() => {
    if (!sessio) return;
    veureLlocs(sessio.testimoni).then(guardarLlocs, (motiu) => {
      if (motiu instanceof ErrorApi && motiu.estat === 401) tancarSessio();
    });
  }, [sessio, guardarLlocs, tancarSessio]);

  useEffect(() => {
    if (ampla) return;
    const mirar = () => {
      if (document.visibilityState === "visible" && rutaDesada()?.oberta === "ruta") anar("tornada");
    };
    document.addEventListener("visibilitychange", mirar);
    return () => document.removeEventListener("visibilitychange", mirar);
  }, [ampla, anar]);

  useEffect(() => {
    if (!entrada) document.querySelector<HTMLElement>("[data-titol]")?.focus({ preventScroll: true });
    full.current?.querySelector(".desplaca")?.scrollTo(0, 0);
  }, [pantalla, carregant, actiu, entrada]);

  useLayoutEffect(() => {
    if (!enMapa || !full.current) return;
    const observador = new ResizeObserver(([mida]) => setAltFull(Math.round(mida.target.clientHeight)));
    observador.observe(full.current);
    return () => observador.disconnect();
  }, [enMapa]);

  function editarFrase() {
    setFrase(desada!.frase);
    setAvis(null);
    guardarRuta({ ...desada!, oberta: null });
    anar("inici", true);
  }

  async function crearRuta(text: string, perRecordar = true, ubicacioDonada?: Ubicacio) {
    const meu = ++torn.current;
    const cancelat = () => meu !== torn.current;
    setAvis(null);
    setActiu(null);
    setCarregant(true);
    try {
      const ubicacio = ubicacioDonada ?? (await obtenirUbicacio());
      const nova = await demanarRuta(text, ubicacio, ambAparcament, sessio?.testimoni);
      if (cancelat()) return;
      const dades: RutaDesada = { frase: text, resposta: nova, ubicacio, oberta: null };
      if (nova.estat === "ok" && nova.ruta) {
        guardarRuta(dades);
        setPendent(null);
        if (perRecordar) {
          const llista = [{ frase: text, quan: Date.now() }, ...recents.filter((r) => r.frase !== text)].slice(0, MAX_RECENTS);
          setRecents(llista);
          desar("recents", llista);
        }
        anar("ruta", pantalla === "falta");
      } else if (nova.estat === "falta_informacio") {
        setPendent(dades);
        anar("falta");
      } else {
        setAvis(unir(nova.avisos));
        anar("inici", true);
      }
    } catch (motiu) {
      if (cancelat()) return;
      const caducada = motiu instanceof ErrorApi && motiu.estat === 401;
      if (caducada) tancarSessio();
      setAvis(caducada ? SESSIO_CADUCADA : motiu instanceof ErrorApi ? motiu.message : "Algo ha fallado. Prueba otra vez.");
      anar("inici", true);
    } finally {
      if (!cancelat()) setCarregant(false);
    }
  }

  function anarA(lloc: "casa" | "trabajo") {
    if (sessio && llocs.some((desat) => desat.nom === lloc)) {
      crearRuta(lloc === "casa" ? "Voy a casa" : "Voy al trabajo", false);
      return;
    }
    setNomNou(lloc);
    anar("compte");
  }

  async function usarUbicacio() {
    const ubicacio = await obtenirUbicacio();
    if (ubicacio) crearRuta(pendent!.frase, true, ubicacio);
    else setAvis("No podemos ver tu ubicación. Dale permiso en los ajustes del navegador o escribe desde dónde sales.");
  }

  function completar(afegit: string) {
    const text = `${pendent!.frase.replace(/[\s.]+$/, "")}. ${afegit}`;
    setFrase(text);
    crearRuta(text);
  }

  async function compartir() {
    if (!resposta?.ruta) return;
    const { ruta, entes, enllacos } = resposta;
    const text = `${quanSurt(ruta.sortida)} y llega a ${entes?.desti?.nom ?? "tu destino"} a las ${hora(ruta.arribada_desti)}.`;
    const adreces = enllacos.filter((enllac) => enllac.tipus === "ruta").map((enllac) => enllac.url);
    const tot = [text, ...adreces].join("\n");
    try {
      if (navigator.share) await navigator.share({ title: "Mi ruta con VORAM", text: tot });
      else {
        await navigator.clipboard.writeText(tot);
        setCopiat(true);
        setTimeout(() => setCopiat(false), 2_500);
      }
    } catch {
      return;
    }
  }

  function canviarFrase(text: string) {
    setFrase(text);
    setAvis(null);
  }

  const obrirCompte = () => {
    setNomNou("");
    anar("compte");
  };
  const obrirMaps = (tipus: "ruta" | "aparcament") => () => desada && guardarRuta({ ...desada, oberta: tipus });
  const enllacosDe = (tipus: string) => resposta?.enllacos.filter((enllac) => enllac.tipus === tipus) ?? [];

  const tancarInstallar = () => {
    setInstallarTancat(true);
    desar("installar", true);
  };
  const installacio: Installacio | null =
    installarTancat || jaInstallada() || recents.length === 0 || !(esdevenimentInstallar || esIphone())
      ? null
      : {
          text: esdevenimentInstallar ? "Pon VORAM en tu móvil" : "Ponla en tu móvil: Compartir y «Añadir a pantalla de inicio»",
          enInstallar: esdevenimentInstallar && (() => esdevenimentInstallar.prompt().finally(tancarInstallar)),
          enTancar: tancarInstallar,
        };

  const dadesFrase = {
    frase,
    ambAparcament,
    enCanviarFrase: canviarFrase,
    enCanviarAparcament: (si: boolean) => {
      setAmbAparcament(si);
      desar("aparcament", si);
    },
    enEnviar: () => crearRuta(frase.trim()),
  };

  const vista = useMemo(() => {
    if (!enMapa) return { marques: [], linies: [], enfocar: [] };
    if (pantalla === "aparcar" && aparcament) {
      const { parades, reserva, tracat } = aparcament;
      const punts = parades.map((lloc): Punt => [lloc.longitud, lloc.latitud]);
      const desti = passos[passos.length - 1]?.punt;
      const marques: Marca[] = [
        ...(desti ? [{ text: "", nom: "Tu destino", punt: desti, color: "", tipus: "desti" as const }] : []),
        ...parades.map((lloc, index) => ({
          text: String(index + 1),
          nom: `Zona ${index + 1}`,
          punt: punts[index],
          color: zona(lloc.tipus).color,
          tipus: "zona" as const,
        })),
        ...(reserva
          ? [{ text: "P", nom: "Parking cerrado", punt: [reserva.longitud, reserva.latitud] as Punt, color: "", tipus: "zona" as const }]
          : []),
      ];
      const linies: Linia[] = [
        ...parades.flatMap((lloc) =>
          (lloc.linia?.coordinates ?? []).map((tram) => ({ punts: tram, color: zona(lloc.tipus).color, tipus: "zona" as const })),
        ),
        ...tramsDe(tracat, punts).map((tram) => ({ punts: tram, color: nit ? "#f2f7f4" : "#12302a", tipus: "circuit" as const })),
      ];
      return { marques, linies, enfocar: marques.map((marca) => marca.punt) };
    }
    const marques = passos.flatMap((pas, index): Marca[] =>
      pas.punt ? [{ text: String(index + 1), nom: `Paso ${index + 1}: ${pas.titol}`, punt: pas.punt, color: pas.color, tipus: "pas" }] : [],
    );
    const trams = tramsDe(resposta?.ruta?.tracat, passos.map((pas) => pas.punt));
    const tramActiu = actiu === null ? null : Math.min(actiu, trams.length - 1);
    const linies = trams.map((punts, index): Linia => ({
      punts,
      color: nit ? "#cfe8c4" : passos[index].color,
      tipus: "ruta",
      tenue: tramActiu !== null && tramActiu !== index,
    }));
    const enfocar = tramActiu === null ? [...trams.flat(), ...marques.map((marca) => marca.punt)] : (trams[tramActiu] ?? []);
    return { marques, linies, enfocar };
  }, [enMapa, pantalla, aparcament, passos, resposta, actiu, nit]);

  function contingut() {
    if (carregant) return <Carregant ambAparcament={ambAparcament} enObrirCompte={obrirCompte} />;
    if (pantalla === "compte") {
      return (
        <Compte
          sessio={sessio}
          llocs={llocs}
          nomInicial={nomNou}
          enEntrar={(nova) => {
            setSessio(nova);
            desar("sessio", nova);
          }}
          enCanviarLlocs={guardarLlocs}
          enSortir={tancarSessio}
          enTornar={tornar}
        />
      );
    }
    if (pantalla === "falta") {
      return (
        <Falta
          resposta={pendent!.resposta}
          llocs={llocs}
          avis={avis}
          enCompletar={completar}
          enUsarUbicacio={usarUbicacio}
          enCanviarFrase={() => {
            setAvis(null);
            anar("inici", true);
          }}
          enObrirCompte={obrirCompte}
        />
      );
    }
    if (pantalla === "tornada") {
      return (
        <Tornada
          resposta={resposta!}
          passos={passos}
          enArribar={() => {
            guardarRuta(aparcament ? { ...desada!, oberta: null } : null);
            anar(aparcament ? "aparcar" : "inici", true);
          }}
          enObrirMaps={obrirMaps("ruta")}
          enVeureRuta={() => anar("ruta", true)}
          enEditarFrase={editarFrase}
          enAltraRuta={() => {
            guardarRuta(null);
            setFrase("");
            anar("inici", true);
          }}
          enObrirCompte={obrirCompte}
        />
      );
    }
    if (!enMapa) {
      return (
        <Inici
          {...dadesFrase}
          avis={avis}
          recents={recents}
          installacio={installacio}
          enAvisar={setAvis}
          enAnarA={anarA}
          enEsborrarRecents={() => {
            setRecents([]);
            desar("recents", null);
          }}
          enObrirCompte={obrirCompte}
          enMarca={() => setEntrada(true)}
        />
      );
    }
    return (
      <main className="sobre-mapa">
        {ampla ? (
          <>
            <Capcalera enObrirCompte={obrirCompte} />
            <TargetaFrase {...dadesFrase} />
          </>
        ) : null}
        <div className="botons-mapa">
          <button type="button" onClick={tornar}>Volver</button>
          {pantalla === "ruta" && (
            <button type="button" onClick={compartir}>{copiat ? "Copiado" : "Compartir"}</button>
          )}
        </div>
        <div className="full" ref={full}>
          {pantalla === "aparcar" ? (
            <Aparcar
              aparcament={aparcament!}
              desti={resposta!.entes?.desti ?? null}
              estadaMin={resposta!.entes?.estada_min ?? 60}
              avisos={resposta!.avisos.filter((a) => AVISOS_APARCAR.includes(a.codi))}
              enllacos={enllacosDe("aparcament")}
              enObrirMaps={obrirMaps("aparcament")}
            />
          ) : (
            <Ruta
              ruta={resposta!.ruta!}
              passos={passos}
              actiu={actiu}
              avisos={resposta!.avisos.filter((a) => a.codi !== "enllac_partit" && !AVISOS_APARCAR.includes(a.codi))}
              enllacos={enllacosDe("ruta")}
              ambAparcament={aparcament !== null}
              enTriar={setActiu}
              enObrirMaps={obrirMaps("ruta")}
              enAparcar={() => anar("aparcar")}
            />
          )}
        </div>
      </main>
    );
  }

  return (
    <div className="app" data-mapa={enMapa}>
      {(enMapa || ampla) && (
        <Suspense fallback={<div className="llenc" />}>
          <Mapa
            key={nit ? "nit" : "dia"}
            nit={nit}
            {...vista}
            marge={{ top: 88, bottom: ampla ? 72 : altFull + 40 }}
            enTocar={setActiu}
          />
          {ampla && <Credits />}
        </Suspense>
      )}
      {contingut()}
      {entrada && !carregant && pantalla === "inici" && (
        <Entrada
          enAcabar={() => {
            setEntrada(false);
            desar("entrada", avui());
          }}
        />
      )}
    </div>
  );
}
