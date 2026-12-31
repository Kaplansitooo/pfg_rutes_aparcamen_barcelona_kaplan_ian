import { useCallback, useEffect, useState } from "react";

const PANTALLES = ["inici", "falta", "ruta", "aparcar", "tornada", "compte"] as const;
export type Pantalla = (typeof PANTALLES)[number];

const actual = (): Pantalla => PANTALLES.find((nom) => nom === location.hash.slice(1)) ?? "inici";
const adreca = (pantalla: Pantalla) => (pantalla === "inici" ? location.pathname : `#${pantalla}`);

export function useNavegacio(enMoure: () => void) {
  const [pantalla, setPantalla] = useState(actual);

  useEffect(() => {
    const moure = () => {
      enMoure();
      setPantalla(actual());
    };
    window.addEventListener("popstate", moure);
    return () => window.removeEventListener("popstate", moure);
  }, [enMoure]);

  const anar = useCallback((nova: Pantalla, substituir = false) => {
    if (nova === actual()) return setPantalla(nova);
    if (substituir) history.replaceState(history.state, "", adreca(nova));
    else history.pushState({ intern: true }, "", adreca(nova));
    setPantalla(nova);
  }, []);

  const tornar = useCallback(() => {
    if (history.state?.intern) history.back();
    else anar("inici", true);
  }, [anar]);

  return { pantalla, anar, tornar };
}
