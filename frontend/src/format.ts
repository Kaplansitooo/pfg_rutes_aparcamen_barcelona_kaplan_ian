const CATEGORIES: Record<string, string> = {
  banc: "Banco",
  bar: "Bar",
  biblioteca: "Biblioteca",
  botiga_alimentacio: "Tienda de alimentación",
  botiga_roba: "Tienda de ropa",
  cafe: "Cafetería",
  caixer: "Cajero",
  cinema: "Cine",
  clinica: "Clínica",
  correus: "Correos",
  dentista: "Dentista",
  escola: "Escuela",
  farmacia: "Farmacia",
  forn: "Panadería",
  fruiteria: "Frutería",
  gasolinera: "Gasolinera",
  hostal: "Hostal",
  hotel: "Hotel",
  llar_infants: "Guardería",
  menjar_rapid: "Comida rápida",
  mercat: "Mercado",
  metge: "Médico",
  museu: "Museo",
  perruqueria: "Peluquería",
  rentat_cotxes: "Lavado de coches",
  restaurant: "Restaurante",
  supermercat: "Supermercado",
  taller_cotxes: "Taller",
  teatre: "Teatro",
  universitat: "Universidad",
};

const ZONES: Record<string, { nom: string; color: string }> = {
  AZL: { nom: "Azul", color: "#1f5fe0" },
  VM: { nom: "Verde", color: "#0f7a4a" },
  DUM: { nom: "Carga y descarga", color: "#a34b00" },
};

const VIES: Record<string, string> = {
  AV: "Av.",
  BDA: "Baixada",
  CAMI: "Camí",
  CSTA: "Costa",
  CTRA: "Ctra.",
  GV: "Gran Via",
  JARD: "Jardins",
  JRDI: "Jardí",
  PAS: "Pas",
  PG: "Pg.",
  PL: "Pl.",
  PLA: "Pla",
  PLTA: "Placeta",
  PTGE: "Ptge.",
  RBLA: "Rambla",
  RDA: "Rda.",
  RIER: "Riera",
  TRAV: "Trav.",
  VIA: "Via",
};
const MINUSCULES = /^(de|del|dels|d|la|les|el|els|i|a)$/;
const CODI_INICIAL = /^\d+\.-\s*/;
const NOTA = /\s*\(.*?\)/g;
const DAVANT = /^(fte|front|frente)\b/i;

export const majuscula = (text: string) => text.charAt(0).toUpperCase() + text.slice(1);

export const nomCategoria = (categoria: string) =>
  CATEGORIES[categoria] ?? majuscula(categoria.replaceAll("_", " "));

export const obert = (categoria: string) => (/^Tienda|^Comida|a$|dad$/.test(nomCategoria(categoria)) ? "abierta" : "abierto");

export const zona = (tipus: string) => ZONES[tipus] ?? { nom: "Zona regulada", color: "#48605a" };

const nomPropi = (text: string) =>
  text
    .toLowerCase()
    .split(/\s+/)
    .map((paraula, index) => {
      if (index > 0 && MINUSCULES.test(paraula)) return paraula;
      if (/^[dl]['’]/.test(paraula)) return (index > 0 ? paraula.slice(0, 2) : majuscula(paraula.slice(0, 2))) + majuscula(paraula.slice(2));
      return majuscula(paraula);
    })
    .join(" ");

export function adrecaZona(adreca: string): string {
  const parts = adreca.replace(CODI_INICIAL, "").replace(NOTA, "").split(",").map((part) => part.trim());
  const via = VIES[parts.length > 1 ? parts[parts.length - 1].toUpperCase() : ""];
  const mig = parts.slice(1, -1);
  const numero = mig.map((part) => part.replace(DAVANT, "").trim()).find((part) => /^\d/.test(part));
  const davant = mig.some((part) => DAVANT.test(part));
  const cruilla = mig.length > 1 && !davant && /^\D+$/.test(mig[0]) ? mig[0] : null;
  const carrer = `${via ? `${via} ` : ""}${nomPropi(cruilla ?? parts[0])}`;
  const text = numero ? carrer + (davant ? `, frente al ${numero}` : ` ${numero}`) : carrer;
  return cruilla ? `${text}, esquina ${nomPropi(parts[0])}` : text;
}

export const hora = (moment: string) => moment.slice(11, 16).replace(/^0/, "");

const data = (moment: string) => {
  const [any, mes, dia, hores, minuts] = moment.split(/[-T:]/).map(Number);
  return new Date(any, mes - 1, dia, hores, minuts);
};

export const minutsEntre = (inici: string, fi: string) =>
  Math.round((data(fi).getTime() - data(inici).getTime()) / 60_000);

export const hores = (moment: string) => (data(moment).getTime() - Date.now()) / 3_600_000;

const mitjanit = (d: Date) => new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime();

const diesFins = (d: Date) => Math.round((mitjanit(d) - mitjanit(new Date())) / 86_400_000);

export function dia(moment: string): string {
  const d = data(moment);
  const dies = diesFins(d);
  if (dies === 0) return "hoy";
  if (dies === 1) return "mañana";
  return "el " + d.toLocaleDateString("es-ES", { weekday: "long", day: "numeric", month: "long" }).replace(",", "");
}

export const quanSurt = (moment: string) =>
  Math.abs(hores(moment)) < 0.05 ? "Sal ahora" : `Sal ${dia(moment)} a las ${hora(moment)}`;

export const mapsFins = ({ latitud, longitud }: { latitud: number; longitud: number }, mode: "driving" | "walking") =>
  `https://www.google.com/maps/dir/?api=1&destination=${latitud},${longitud}&travelmode=${mode}`;

export function durada(minuts: number): string {
  if (minuts < 60) return `${minuts} min`;
  const resta = minuts % 60;
  const enHores = Math.floor(minuts / 60);
  const text = enHores === 1 ? "1 hora" : `${enHores} horas`;
  return resta === 0 ? text : `${text} y ${resta} min`;
}

export const euros = (valor: number, decimals = 2) =>
  valor.toLocaleString("es-ES", { minimumFractionDigits: decimals, maximumFractionDigits: decimals });

export function llista(elements: string[]): string {
  if (elements.length < 2) return elements.join("");
  return `${elements.slice(0, -1).join(", ")} y ${elements[elements.length - 1]}`;
}

export function quanFa(moment: number): string {
  const d = new Date(moment);
  const dies = -diesFins(d);
  if (dies <= 0) return "Hoy";
  if (dies === 1) return "Ayer";
  if (dies < 7) return majuscula(d.toLocaleDateString("es-ES", { weekday: "long" }));
  return d.toLocaleDateString("es-ES", { day: "numeric", month: "short" });
}

export function distancia(a: { latitud: number; longitud: number }, b: { latitud: number; longitud: number }): number {
  const rad = Math.PI / 180;
  const h =
    Math.sin(((b.latitud - a.latitud) * rad) / 2) ** 2 +
    Math.cos(a.latitud * rad) * Math.cos(b.latitud * rad) * Math.sin(((b.longitud - a.longitud) * rad) / 2) ** 2;
  return 2 * 6_371_000 * Math.asin(Math.sqrt(h));
}

export const textDistancia = (metres: number) =>
  metres < 950 ? `${Math.max(1, Math.round(metres / 50)) * 50} metros` : `${euros(metres / 1000, 1)} km`;
