import { type FormEvent, useState } from "react";
import { AvisPetit, Capcalera } from "../components/Comuns";
import { dia, hora, llista, majuscula, nomCategoria } from "../format";
import type { Entes, LlocDesat, Resposta } from "../tipus";

function entes(dades: Entes | null, falta: "origen" | "desti"): string | null {
  if (!dades) return null;
  const moment = dades.arribada ?? dades.sortida;
  const parts = [
    moment && `${dades.arribada ? "llegar" : "salir"} ${dia(moment)} a las ${hora(moment)}`,
    falta === "origen" && dades.desti && `ir a ${dades.desti.nom}`,
    falta === "desti" && dades.origen && `salir de ${dades.origen.nom}`,
    dades.parades.length > 0 &&
      `parar en ${llista(dades.parades.map((parada) => parada.nom ?? nomCategoria(parada.categoria).toLowerCase()))}`,
  ].filter((part): part is string => Boolean(part));
  return parts.length > 0 ? `Hemos entendido el resto: ${llista(parts)}.` : null;
}

type Props = {
  resposta: Resposta;
  llocs: LlocDesat[];
  avis: string | null;
  enCompletar: (afegit: string) => void;
  enUsarUbicacio: () => void;
  enCanviarFrase: () => void;
  enObrirCompte: () => void;
};

export function Falta({ resposta, llocs, avis, enCompletar, enUsarUbicacio, enCanviarFrase, enObrirCompte }: Props) {
  const [text, setText] = useState("");
  const falta = resposta.falta.includes("desti") ? "desti" : "origen";
  const codis = resposta.avisos.map((a) => a.codi);
  const noTrobat = resposta.avisos.find((a) => a.codi === "lloc_no_trobat" || a.codi === "origen_fora");
  const potUbicacio = falta === "origen" && codis.includes("falta_origen");
  const resum = entes(resposta.entes, falta);
  const completar = (lloc: string) => enCompletar(falta === "desti" ? `El destino es ${lloc}` : `Salgo de ${lloc}`);

  function enviar(esdeveniment: FormEvent) {
    esdeveniment.preventDefault();
    if (text.trim()) completar(text.trim());
  }

  return (
    <main className="pantalla fons">
      <Capcalera enObrirCompte={enObrirCompte} />
      <h1 tabIndex={-1} data-titol>
        {falta === "desti" ? "¿A dónde vas?" : potUbicacio ? "¿Salimos desde tu ubicación?" : "¿Desde dónde sales?"}
      </h1>
      <div className="baix">
        {(avis ?? noTrobat) && <AvisPetit text={avis ?? noTrobat!.text} />}
        <form className="targeta" onSubmit={enviar}>
          {resum && <p className="suau">{resum}</p>}
          {potUbicacio && (
            <button type="button" className="accio" onClick={enUsarUbicacio}>Sí, usar mi ubicación</button>
          )}
          <div className="camp">
            <label htmlFor="lloc">
              {potUbicacio ? "O escribe desde dónde sales" : "Escribe una calle o un lugar"}
            </label>
            <input id="lloc" value={text} maxLength={120} autoComplete="off" onChange={(e) => setText(e.target.value)} />
          </div>
          <button type="submit" className="segona" disabled={text.trim() === ""}>
            {falta === "desti" ? "Ir aquí" : "Salir de aquí"}
          </button>
          {llocs.length > 0 && (
            <div className="xips suaus">
              {llocs.slice(0, 3).map((lloc) => (
                <button type="button" key={lloc.id_lloc} onClick={() => completar(lloc.nom)}>{majuscula(lloc.nom)}</button>
              ))}
            </div>
          )}
        </form>
        <button type="button" className="enllac central" onClick={enCanviarFrase}>Cambiar la frase</button>
      </div>
    </main>
  );
}
