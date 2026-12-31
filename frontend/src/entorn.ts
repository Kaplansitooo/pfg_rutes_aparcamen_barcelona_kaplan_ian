import { useEffect, useState, useSyncExternalStore } from "react";

const HORA_NIT = 20;
const HORA_DIA = 7;
const COLOR_BARRA = { dia: "#b5ddca", nit: "#0e332b", compte: "#0f5443" };

const esNit = () => new Date().getHours() >= HORA_NIT || new Date().getHours() < HORA_DIA;

export function useNit(compte: boolean): boolean {
  const [nit, setNit] = useState(esNit);

  useEffect(() => {
    const mirar = () => setNit(esNit());
    const rellotge = setInterval(mirar, 60_000);
    document.addEventListener("visibilitychange", mirar);
    return () => {
      clearInterval(rellotge);
      document.removeEventListener("visibilitychange", mirar);
    };
  }, []);

  useEffect(() => {
    document.documentElement.dataset.tema = nit ? "nit" : "dia";
    const color = compte ? COLOR_BARRA.compte : nit ? COLOR_BARRA.nit : COLOR_BARRA.dia;
    document.querySelector('meta[name="theme-color"]')?.setAttribute("content", color);
  }, [nit, compte]);

  return nit;
}

const ampla = matchMedia("(min-width: 900px)");

export const useAmpla = () =>
  useSyncExternalStore(
    (avisar) => {
      ampla.addEventListener("change", avisar);
      return () => ampla.removeEventListener("change", avisar);
    },
    () => ampla.matches,
  );

type EsdevenimentInstallar = Event & { prompt: () => Promise<unknown> };

export const jaInstallada = () =>
  matchMedia("(display-mode: standalone)").matches || (navigator as { standalone?: boolean }).standalone === true;

export const esIphone = () =>
  /iPhone|iPad/.test(navigator.userAgent) || (navigator.userAgent.includes("Macintosh") && navigator.maxTouchPoints > 1);

export function useInstallar() {
  const [esdeveniment, setEsdeveniment] = useState<EsdevenimentInstallar | null>(null);

  useEffect(() => {
    const guardar = (e: Event) => {
      e.preventDefault();
      setEsdeveniment(e as EsdevenimentInstallar);
    };
    window.addEventListener("beforeinstallprompt", guardar);
    return () => window.removeEventListener("beforeinstallprompt", guardar);
  }, []);

  return esdeveniment;
}
