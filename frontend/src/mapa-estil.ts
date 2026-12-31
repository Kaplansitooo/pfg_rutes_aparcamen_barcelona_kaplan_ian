import type { StyleSpecification } from "maplibre-gl";

const SERVIDOR = "https://tiles.openfreemap.org";
const PRINCIPALS = ["motorway", "trunk", "primary"];
const MITJANES = ["secondary", "tertiary"];
const PETITES = ["minor", "service", "busway"];

const DIA = {
  aigua: "#b9d9e2",
  parc: "#b5d8bd",
  gran: "#ffffff",
  mitja: "#ffffff",
  petit: "rgba(255,255,255,.85)",
  text: "#48605a",
  vora: "rgba(255,255,255,.9)",
};
const NIT = {
  aigua: "#0c2a33",
  parc: "#163f2e",
  gran: "#4a6b5c",
  mitja: "#3a5a4c",
  petit: "#2b483c",
  text: "#b4c9c0",
  vora: "rgba(8,28,23,.9)",
};

export function estil(nit: boolean): StyleSpecification {
  const c = nit ? NIT : DIA;
  const carrer = (id: string, classes: string[], color: string, amples: [number, number, number], minzoom: number) => ({
    id,
    type: "line" as const,
    source: "bcn",
    "source-layer": "transportation",
    minzoom,
    filter: ["match", ["get", "class"], classes, true, false] as never,
    layout: { "line-cap": "round" as const, "line-join": "round" as const },
    paint: {
      "line-color": color,
      "line-width": ["interpolate", ["exponential", 1.5], ["zoom"], 11, amples[0], 14, amples[1], 18, amples[2]] as never,
    },
  });
  const noms = (id: string, classes: string[], mida: number, minzoom: number) => ({
    id,
    type: "symbol" as const,
    source: "bcn",
    "source-layer": "transportation_name",
    minzoom,
    filter: ["match", ["get", "class"], classes, true, false] as never,
    layout: {
      "symbol-placement": "line" as const,
      "text-field": ["coalesce", ["get", "name:latin"], ["get", "name"]] as never,
      "text-font": ["Noto Sans Regular"],
      "text-size": mida,
      "symbol-spacing": 320,
    },
    paint: { "text-color": c.text, "text-halo-color": c.vora, "text-halo-width": 1.6 },
  });
  return {
    version: 8,
    glyphs: `${SERVIDOR}/fonts/{fontstack}/{range}.pbf`,
    sources: { bcn: { type: "vector", url: `${SERVIDOR}/planet` } },
    layers: [
      { id: "parcs", type: "fill", source: "bcn", "source-layer": "park", paint: { "fill-color": c.parc, "fill-opacity": 0.55 } },
      {
        id: "verd",
        type: "fill",
        source: "bcn",
        "source-layer": "landcover",
        filter: ["match", ["get", "class"], ["wood", "grass"], true, false],
        paint: { "fill-color": c.parc, "fill-opacity": 0.55 },
      },
      { id: "aigua", type: "fill", source: "bcn", "source-layer": "water", paint: { "fill-color": c.aigua } },
      carrer("petits", PETITES, c.petit, [0.4, 1.6, 14], 12),
      carrer("mitjans", MITJANES, c.mitja, [0.8, 2.8, 20], 10),
      carrer("grans", PRINCIPALS, c.gran, [1.4, 4.2, 26], 8),
      noms("noms-grans", [...PRINCIPALS, ...MITJANES], 12, 13),
      noms("noms-petits", PETITES, 11, 15),
      {
        id: "barris",
        type: "symbol",
        source: "bcn",
        "source-layer": "place",
        minzoom: 11,
        maxzoom: 14.5,
        filter: ["match", ["get", "class"], ["suburb", "quarter"], true, false],
        layout: {
          "text-field": ["coalesce", ["get", "name:latin"], ["get", "name"]],
          "text-font": ["Noto Sans Regular"],
          "text-size": 13,
          "text-max-width": 7,
        },
        paint: { "text-color": c.text, "text-halo-color": c.vora, "text-halo-width": 1.6, "text-opacity": 0.8 },
      },
    ],
  };
}
