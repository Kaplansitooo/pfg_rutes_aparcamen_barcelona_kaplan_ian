import { useEffect, useRef, useState } from "react";

type Reconeixedor = {
  lang: string;
  interimResults: boolean;
  onresult: ((esdeveniment: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void) | null;
  onerror: ((esdeveniment: { error: string }) => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
  abort: () => void;
};

const finestra = window as unknown as Record<string, (new () => Reconeixedor) | undefined>;
const Classe = finestra.SpeechRecognition ?? finestra.webkitSpeechRecognition;

export const potDictar = Classe !== undefined;

export function useDictat(enAcabar: (text: string) => void, enFallar: (text: string) => void) {
  const [text, setText] = useState<string | null>(null);
  const actual = useRef<Reconeixedor | null>(null);

  useEffect(() => () => actual.current?.abort(), []);

  function comencar() {
    if (!Classe) return;
    const reconeixedor = new Classe();
    let sentit = "";
    actual.current = reconeixedor;
    reconeixedor.lang = "es-ES";
    reconeixedor.interimResults = true;
    reconeixedor.onresult = ({ results }) => {
      sentit = Array.from(results, (resultat) => resultat[0].transcript).join(" ").replace(/\s+/g, " ").trim();
      setText(sentit);
    };
    reconeixedor.onerror = ({ error }) => {
      if (error === "aborted") return;
      enFallar(
        error === "not-allowed" || error === "service-not-allowed"
          ? "No tenemos permiso para usar el micrófono."
          : "No te hemos oído bien. Prueba otra vez o escríbelo.",
      );
    };
    reconeixedor.onend = () => {
      if (actual.current !== reconeixedor) return;
      actual.current = null;
      setText(null);
      if (sentit) enAcabar(sentit);
    };
    setText("");
    reconeixedor.start();
  }

  function cancelar() {
    const reconeixedor = actual.current;
    actual.current = null;
    setText(null);
    reconeixedor?.abort();
  }

  return { text, comencar, acabar: () => actual.current?.stop(), cancelar };
}
