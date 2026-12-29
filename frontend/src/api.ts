import type { Resposta, Ubicacio } from "./tipus";

const URL_API = (import.meta.env.VITE_URL_API ?? "http://127.0.0.1:8000").replace(/\/+$/, "");
const ERROR_CONNEXIO =
  "No hemos podido conectar con el servidor. Comprueba tu conexión y vuelve a intentarlo.";
const TEMPS_LIMIT_MS = 90_000;
const TEMPS_UBICACIO_MS = 8_000;
const TEMPS_INTENT_MS = 30_000;
const PAUSA_MS = 3_000;
const VALIDESA_MS = 600_000;

let espera: Promise<void> | null = null;
let iniciEspera = 0;

export class ErrorApi extends Error {}

async function esperarServidor(): Promise<void> {
  const limit = Date.now() + TEMPS_LIMIT_MS;
  while (Date.now() < limit) {
    try {
      const resposta = await fetch(`${URL_API}/salut`, { signal: AbortSignal.timeout(TEMPS_INTENT_MS) });
      if (resposta.ok && (await resposta.json()).estat === "ok") {
        fetch(`${URL_API}/salut/bd`).catch(() => undefined);
        return;
      }
    } catch {
      await new Promise((resoldre) => setTimeout(resoldre, PAUSA_MS));
    }
  }
  throw new ErrorApi(ERROR_CONNEXIO);
}

export function despertarServidor(): Promise<void> {
  if (espera === null || Date.now() - iniciEspera > VALIDESA_MS) {
    iniciEspera = Date.now();
    espera = esperarServidor();
    espera.catch(() => (espera = null));
  }
  return espera;
}

export function obtenirUbicacio(): Promise<Ubicacio | null> {
  if (!("geolocation" in navigator)) return Promise.resolve(null);
  return new Promise((resoldre) => {
    navigator.geolocation.getCurrentPosition(
      ({ coords }) => resoldre({ latitud: coords.latitude, longitud: coords.longitude }),
      () => resoldre(null),
      { enableHighAccuracy: true, timeout: TEMPS_UBICACIO_MS, maximumAge: 60_000 },
    );
  });
}

export async function demanarRuta(
  frase: string,
  ubicacio: Ubicacio | null,
  ambAparcament: boolean,
): Promise<Resposta> {
  await despertarServidor();
  let resposta: Response;
  try {
    resposta = await fetch(`${URL_API}/ruta`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ frase, ...ubicacio, amb_aparcament: ambAparcament }),
      signal: AbortSignal.timeout(TEMPS_LIMIT_MS),
    });
  } catch {
    throw new ErrorApi(ERROR_CONNEXIO);
  }
  if (!resposta.ok) {
    const cos = await resposta.json().catch(() => null);
    throw new ErrorApi(
      typeof cos?.detail === "string" ? cos.detail : "El servidor ha fallado. Vuelve a intentarlo en unos minutos.",
    );
  }
  return resposta.json();
}
