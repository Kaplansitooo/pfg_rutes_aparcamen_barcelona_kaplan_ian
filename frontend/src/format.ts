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

const ZONES: Record<string, string> = {
  AZL: "Zona azul",
  VM: "Zona verde",
  DUM: "Carga y descarga",
};

export const nomCategoria = (categoria: string) => CATEGORIES[categoria] ?? categoria.replaceAll("_", " ");

export const nomZona = (tipus: string) => ZONES[tipus] ?? "Zona regulada";

export const hora = (moment: string) => moment.slice(11, 16).replace(/^0/, "");

export function dia(moment: string, avui = new Date()): string {
  const [any, mes, diaMes] = moment.slice(0, 10).split("-").map(Number);
  const data = new Date(any, mes - 1, diaMes);
  const inici = new Date(avui.getFullYear(), avui.getMonth(), avui.getDate());
  const diferencia = Math.round((data.getTime() - inici.getTime()) / 86_400_000);
  if (diferencia === 0) return "Hoy";
  if (diferencia === 1) return "Mañana";
  const text = data.toLocaleDateString("es-ES", { weekday: "long", day: "numeric", month: "long" });
  return text.charAt(0).toUpperCase() + text.slice(1);
}

export function durada(minuts: number): string {
  if (minuts < 60) return `${minuts} min`;
  const hores = Math.floor(minuts / 60);
  const resta = minuts % 60;
  return resta === 0 ? `${hores} h` : `${hores} h ${resta} min`;
}

export const euros = (valor: number, decimals = 2) =>
  valor.toLocaleString("es-ES", { minimumFractionDigits: decimals, maximumFractionDigits: decimals });
