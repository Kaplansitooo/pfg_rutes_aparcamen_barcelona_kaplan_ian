import type { LlocDesat, Resposta, Sessio, Ubicacio } from "./tipus";

const URL_API = (import.meta.env.VITE_URL_API ?? "http://127.0.0.1:8000").replace(/\/+$/, "");
const ERROR_CONNEXIO = "Sin conexión con el servidor. Prueba otra vez.";
const ERROR_SERVIDOR = "El servidor ha fallado. Prueba otra vez en unos minutos.";
const ERROR_DADES = "Revisa los datos: hay algo que no es válido.";
const TEMPS_LIMIT_MS = 90_000;
const TEMPS_UBICACIO_MS = 8_000;
const TEMPS_INTENT_MS = 30_000;
const PAUSA_MS = 3_000;
const VALIDESA_MS = 600_000;

let espera: Promise<void> | null = null;
let iniciEspera = 0;

export class ErrorApi extends Error {
  readonly estat: number;

  constructor(text: string, estat = 0) {
    super(text);
    this.estat = estat;
  }
}

async function esperarServidor(): Promise<void> {
  const limit = Date.now() + TEMPS_LIMIT_MS;
  while (Date.now() < limit) {
    if (!navigator.onLine) break;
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

async function cridar<T>(metode: string, cami: string, testimoni?: string | null, cos?: object): Promise<T> {
  await despertarServidor();
  let resposta: Response;
  try {
    resposta = await fetch(URL_API + cami, {
      method: metode,
      headers: {
        ...(cos && { "Content-Type": "application/json" }),
        ...(testimoni && { Authorization: `Bearer ${testimoni}` }),
      },
      body: cos && JSON.stringify(cos),
      signal: AbortSignal.timeout(TEMPS_LIMIT_MS),
    });
  } catch {
    throw new ErrorApi(ERROR_CONNEXIO);
  }
  if (resposta.ok) return resposta.status === 204 ? (undefined as T) : resposta.json();
  const detall = (await resposta.json().catch(() => null))?.detail;
  const text = typeof detall === "string" ? detall : resposta.status === 422 ? ERROR_DADES : ERROR_SERVIDOR;
  throw new ErrorApi(text, resposta.status);
}

export const demanarRuta = (
  frase: string,
  ubicacio: Ubicacio | null,
  ambAparcament: boolean,
  testimoni?: string,
) => cridar<Resposta>("POST", "/ruta", testimoni, { frase, ...ubicacio, amb_aparcament: ambAparcament });

export const crearCompte = (correu: string, contrasenya: string) =>
  cridar<Sessio>("POST", "/registre", null, { correu, contrasenya });

export const iniciarSessio = (correu: string, contrasenya: string) =>
  cridar<Sessio>("POST", "/sessio", null, { correu, contrasenya });

export const eliminarCompte = (testimoni: string, contrasenya: string) =>
  cridar<void>("POST", "/compte/eliminar", testimoni, { contrasenya });

export const veureLlocs = (testimoni: string) => cridar<LlocDesat[]>("GET", "/llocs", testimoni);

export const desarLloc = (testimoni: string, nom: string, adreca: string) =>
  cridar<LlocDesat[]>("POST", "/llocs", testimoni, { nom, adreca });

export const eliminarLloc = (testimoni: string, id: number) =>
  cridar<LlocDesat[]>("DELETE", `/llocs/${id}`, testimoni);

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

export async function ubicacioSiHiHaPermis(): Promise<Ubicacio | null> {
  try {
    const permis = await navigator.permissions.query({ name: "geolocation" });
    return permis.state === "granted" ? await obtenirUbicacio() : null;
  } catch {
    return null;
  }
}
