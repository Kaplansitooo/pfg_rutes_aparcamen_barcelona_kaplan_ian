import { durada, euros, hora, minutsEntre, nomCategoria, obert } from "./format";
import type { Avis, Punt, RutaDesada, Tracat } from "./tipus";

const COLORS = ["#0f5443", "#44733f"];

export type Pas = {
  titol: string;
  hora: string;
  resum: string;
  detall: string;
  avis: string | null;
  punt: Punt | null;
  color: string;
};

const barrejar = (t: number) =>
  "#" +
  [1, 3, 5]
    .map((i) => {
      const [inici, fi] = COLORS.map((color) => parseInt(color.slice(i, i + 2), 16));
      return Math.round(inici + (fi - inici) * t).toString(16).padStart(2, "0");
    })
    .join("");

export const color = (index: number, total: number) => barrejar(total < 2 ? 0 : index / (total - 1));

function sortidaDe(nom: string | undefined): string {
  if (!nom) return "Sal de aquí";
  if (nom === "casa") return "Sal de casa";
  if (nom === "trabajo") return "Sal del trabajo";
  return `Sal de ${nom}`;
}

const important = (avisos: Avis[]) =>
  avisos
    .filter((avis) => avis.codi !== "horari_aproximat")
    .map((avis) => avis.text)
    .join(" ") || null;

export function passosDe({ resposta, ubicacio }: RutaDesada): Pas[] {
  const { ruta, entes, aparcament } = resposta;
  if (!ruta || !entes) return [];
  const total = ruta.parades.length + 2;
  const arribades = [...ruta.parades.map((parada) => parada.arribada), ruta.arribada_desti];
  const sortida = entes.origen ?? ubicacio;
  const zones = aparcament?.parades ?? [];
  const lluny = Math.max(0, ...zones.map((lloc) => lloc.minuts_a_peu));
  const cotxe = (des: string, espera: number, seguent: number) =>
    durada(Math.max(1, minutsEntre(des, arribades[seguent]) - espera));
  const primera = ruta.parades[0];
  const desti = entes.desti?.nom ?? "Tu destino";

  const passos: Omit<Pas, "color">[] = [
    {
      titol: sortidaDe(entes.origen?.nom),
      hora: hora(ruta.sortida),
      resum: `${cotxe(ruta.sortida, 0, 0)} en coche`,
      detall: `Conduce ${cotxe(ruta.sortida, 0, 0)}. Siguiente: ${primera ? (primera.nom ?? nomCategoria(primera.categoria)) : desti}.`,
      avis: null,
      punt: sortida ? [sortida.longitud, sortida.latitud] : (ruta.tracat?.punts[0] ?? null),
    },
    ...ruta.parades.map((parada, index) => {
      const categoria = nomCategoria(parada.categoria);
      const avis = important(parada.avisos);
      const aproximat = parada.avisos.some((a) => a.codi === "horari_aproximat");
      const horari = aproximat ? ", horario aproximado" : avis ? "" : `, ${obert(parada.categoria)}`;
      const preu = parada.preu_litre !== null ? `, ${euros(parada.preu_litre, 3)} €/l` : "";
      return {
        titol: parada.nom ?? categoria,
        hora: hora(parada.arribada),
        resum: `Parada de ${durada(parada.durada_min)}${preu}${horari}`,
        detall: `${parada.nom && parada.nom !== categoria ? `${categoria}. ` : ""}Tienes ${durada(parada.durada_min)}${preu}. Después, ${cotxe(parada.arribada, parada.durada_min, index + 1)} en coche.${
          aproximat ? " Horario aproximado." : ""
        }`,
        avis,
        punt: [parada.longitud, parada.latitud] as Punt,
      };
    }),
    {
      titol: zones.length > 0 ? "Aparca y llega" : "Llegas",
      hora: hora(ruta.arribada_desti),
      resum:
        zones.length > 0
          ? `${zones.length === 1 ? "1 zona" : `${zones.length} zonas`} a ${lluny} min a pie o menos`
          : desti,
      detall:
        zones.length > 0
          ? `${desti}. Te guiamos por ${zones.length === 1 ? "una zona cercana" : `${zones.length} zonas cercanas`}.`
          : `${desti}. En total, ${durada(ruta.temps_total_min)}.`,
      avis: null,
      punt: entes.desti ? [entes.desti.longitud, entes.desti.latitud] : null,
    },
  ];
  return passos.map((pas, index) => ({ ...pas, color: color(index, total) }));
}

export function tramsDe(tracat: Tracat | null | undefined, punts: (Punt | null)[]): Punt[][] {
  if (tracat && tracat.talls.length === punts.length) {
    return tracat.talls.slice(1).map((tall, index) => tracat.punts.slice(tracat.talls[index], tall + 1));
  }
  return punts.slice(1).flatMap((punt, index) => {
    const anterior = punts[index];
    return punt && anterior ? [[anterior, punt]] : [];
  });
}
