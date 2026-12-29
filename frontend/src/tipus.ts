export type Avis = { codi: string; text: string; categoria: string | null };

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

export type ParadaRuta = Lloc & {
  categoria: string;
  nom: string | null;
  arribada: string;
  durada_min: number;
  preu_litre: number | null;
  avisos: Avis[];
};

export type Ruta = {
  sortida: string;
  arribada_desti: string;
  temps_total_min: number;
  parades: ParadaRuta[];
};

export type LlocAparcament = {
  identificador: string;
  tipus: string;
  latitud: number;
  longitud: number;
  places: number | null;
  estat: "gratuit" | "pagament" | "desconegut";
  cost_euros: number | null;
  minuts_a_peu: number;
  avisos: Avis[];
};

export type Reserva = Lloc & {
  minuts_a_peu: number;
  gratuit: boolean | null;
  avisos: Avis[];
};

export type Aparcament = {
  durada_circuit_min: number;
  capacitat_places: number;
  parades: LlocAparcament[];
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
