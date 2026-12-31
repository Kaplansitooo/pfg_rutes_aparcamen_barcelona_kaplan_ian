import { type GeoJSONSource, LngLatBounds, Map as MapaGL, Marker, setWorkerUrl } from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import urlTreballador from "maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url";
import { useEffect, useRef, useState } from "react";
import { estil } from "../mapa-estil";
import type { Punt } from "../tipus";

setWorkerUrl(urlTreballador);

const BARCELONA: Punt = [2.1686, 41.3925];

export type Marca = { text: string; nom: string; punt: Punt; color: string; tipus: "pas" | "zona" | "desti" };
export type Linia = { punts: Punt[]; color: string; tipus: "ruta" | "circuit" | "zona"; tenue?: boolean };

type Props = {
  nit: boolean;
  marques: Marca[];
  linies: Linia[];
  enfocar: Punt[];
  marge: { top: number; bottom: number };
  enTocar?: (index: number) => void;
};

export default function Mapa({ nit, marques, linies, enfocar, marge, enTocar }: Props) {
  const caixa = useRef<HTMLDivElement>(null);
  const mapa = useRef<MapaGL | null>(null);
  const primer = useRef(true);
  const tocar = useRef(enTocar);
  const [llest, setLlest] = useState(false);
  const [falla, setFalla] = useState(false);
  tocar.current = enTocar;

  useEffect(() => {
    let nou: MapaGL;
    try {
      nou = new MapaGL({
        container: caixa.current!,
        style: estil(nit),
        center: BARCELONA,
        zoom: 12.4,
        minZoom: 9,
        maxZoom: 18,
        attributionControl: false,
        dragRotate: false,
        pitchWithRotate: false,
      });
    } catch {
      setFalla(true);
      return;
    }
    nou.touchZoomRotate.disableRotation();
    mapa.current = nou;
    primer.current = true;
    nou.once("style.load", () => {
      const buida = { type: "FeatureCollection" as const, features: [] };
      const color = ["get", "color"] as never;
      const rodo = { "line-cap": "round" as const, "line-join": "round" as const };
      const nomes = (tipus: string) => ["==", ["get", "tipus"], tipus] as never;
      nou.addSource("linies", { type: "geojson", data: buida });
      nou.addLayer({
        id: "vora",
        type: "line",
        source: "linies",
        filter: nomes("ruta"),
        layout: rodo,
        paint: { "line-color": nit ? "#081c17" : "#ffffff", "line-width": 11, "line-opacity": ["get", "opacitat"] as never },
      });
      nou.addLayer({
        id: "ruta",
        type: "line",
        source: "linies",
        filter: nomes("ruta"),
        layout: rodo,
        paint: { "line-color": color, "line-width": 6.5, "line-opacity": ["get", "opacitat"] as never },
      });
      nou.addLayer({
        id: "zones",
        type: "line",
        source: "linies",
        filter: nomes("zona"),
        layout: rodo,
        paint: { "line-color": color, "line-width": 8 },
      });
      nou.addLayer({
        id: "circuit",
        type: "line",
        source: "linies",
        filter: nomes("circuit"),
        layout: rodo,
        paint: { "line-color": color, "line-width": 4.5, "line-dasharray": [0.1, 2] },
      });
      setLlest(true);
    });
    return () => {
      nou.remove();
      mapa.current = null;
      setLlest(false);
    };
  }, [nit]);

  const clauLinies = JSON.stringify(linies);
  useEffect(() => {
    if (!llest) return;
    mapa.current?.getSource<GeoJSONSource>("linies")?.setData({
      type: "FeatureCollection",
      features: linies.map((linia) => ({
        type: "Feature",
        properties: { color: linia.color, tipus: linia.tipus, opacitat: linia.tenue ? 0.3 : 1 },
        geometry: { type: "LineString", coordinates: linia.punts },
      })),
    });
  }, [clauLinies, llest]);

  const clauMarques = JSON.stringify(marques);
  useEffect(() => {
    if (!llest || !mapa.current) return;
    const posades = marques.map((marca, index) => {
      const element = document.createElement(marca.tipus === "pas" ? "button" : "div");
      element.className = `marca-mapa ${marca.tipus}`;
      element.style.setProperty("--color", marca.color);
      element.setAttribute("aria-label", marca.nom);
      element.textContent = marca.text;
      if (marca.tipus === "pas") element.addEventListener("click", () => tocar.current?.(index));
      return new Marker({ element }).setLngLat(marca.punt).addTo(mapa.current!);
    });
    return () => posades.forEach((marca) => marca.remove());
  }, [clauMarques, llest]);

  const clauVista = JSON.stringify([enfocar, marge]);
  useEffect(() => {
    if (!llest || !mapa.current || enfocar.length === 0) return;
    const limits = enfocar.reduce((l, punt) => l.extend(punt), new LngLatBounds(enfocar[0], enfocar[0]));
    const quiet = primer.current || matchMedia("(prefers-reduced-motion: reduce)").matches;
    const alt = caixa.current!.clientHeight;
    mapa.current.fitBounds(limits, {
      padding: { left: 48, right: 48, top: marge.top, bottom: Math.min(marge.bottom, alt - marge.top - 80) },
      maxZoom: 16.2,
      duration: quiet ? 0 : 700,
    });
    primer.current = false;
  }, [clauVista, llest]);

  return (
    <div className="llenc">
      <div ref={caixa} className="llenc-mapa" role="region" aria-label="Mapa de la ruta" />
      {falla && <p className="llenc-falla">Este navegador no puede mostrar el mapa. La lista de pasos funciona igual.</p>}
    </div>
  );
}
