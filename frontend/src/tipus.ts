export type Avis = { codi: string; text: string; categoria: string | null };

export type Punt = [number, number];

export type Tracat = { punts: Punt[]; talls: number[]; font: string };

export type Lloc = { nom: string; latitud: number; longitud: number };

export type Entes = {
  origen: Lloc | null;
  desti: Lloc | null;
  parades: { categoria: string; nom: string | null; durada_min: number | null }[];
  arribada: string | null;
  sortida: string | null;
  estada_min: number;
  combustible: string;
};

export type ParadaRuta = {
  categoria: string;
  nom: string | null;
  latitud: number;
  longitud: number;
  arribada: string;
  durada_min: number;
  preu_litre: number | null;
  avisos: Avis[];
};

export type Ruta = {
  sortida: string;
  arribada_desti: string;
  temps_total_min: number;
  tracat?: Tracat | null;
  parades: ParadaRuta[];
};

export type ZonaAparcament = {
  identificador: string;
  tipus: string;
  adreca?: string | null;
  linia?: { type: "MultiLineString"; coordinates: Punt[][] } | null;
  latitud: number;
  longitud: number;
  places: number | null;
  estat: "gratuit" | "pagament" | "desconegut";
  cost_euros: number | null;
  minuts_a_peu: number;
  avisos: Avis[];
};

export type Reserva = {
  nom: string | null;
  latitud: number;
  longitud: number;
  minuts_a_peu: number;
  gratuit: boolean | null;
  avisos: Avis[];
};

export type Aparcament = {
  durada_circuit_min: number;
  capacitat_places: number;
  tracat?: Tracat | null;
  parades: ZonaAparcament[];
  reserva: Reserva | null;
};

export type Enllac = { tipus: "ruta" | "aparcament"; etiqueta: string; url: string };

export type Resposta = {
  estat: "ok" | "falta_informacio" | "sense_ruta" | "no_disponible";
  falta: string[];
  avisos: Avis[];
  entes: Entes | null;
  ruta: Ruta | null;
  aparcament: Aparcament | null;
  enllacos: Enllac[];
};

export type Ubicacio = { latitud: number; longitud: number };

export type Sessio = { testimoni: string; correu: string };

export type LlocDesat = { id_lloc: number; nom: string; adreca: string; latitud: number; longitud: number };

export type Recent = { frase: string; quan: number };

export type RutaDesada = {
  frase: string;
  resposta: Resposta;
  ubicacio: Ubicacio | null;
  oberta: "ruta" | "aparcament" | null;
};
