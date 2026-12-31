import { useEffect, useRef, useState } from "react";

const TEMPS_MS = [450, 1350, 1950, 2950, 3230];
const SORTIDA_MS = 480;
const MIDA_MARCA = 24;
const MIDA_PARAULA = 52;
const ESPERA_LLETRA_MS = 700;

export function Entrada({ enAcabar }: { enAcabar: () => void }) {
  const [fase, setFase] = useState(0);
  const paraula = useRef<HTMLParagraphElement>(null);
  const acabar = useRef(enAcabar);
  acabar.current = enAcabar;

  useEffect(() => {
    let rellotges: ReturnType<typeof setTimeout>[] = [];
    let viu = true;
    const lletra = document.fonts?.load('800 52px "Bricolage Grotesque"') ?? Promise.resolve();
    Promise.race([lletra, new Promise((resoldre) => setTimeout(resoldre, ESPERA_LLETRA_MS))]).finally(() => {
      if (viu) rellotges = TEMPS_MS.map((ms, index) => setTimeout(() => setFase((ara) => Math.max(ara, index + 1)), ms));
    });
    return () => {
      viu = false;
      rellotges.forEach(clearTimeout);
    };
  }, []);

  useEffect(() => {
    if (fase !== 5) return;
    const origen = paraula.current?.getBoundingClientRect();
    const desti = document.querySelector(".marca")?.getBoundingClientRect();
    if (origen && desti && paraula.current) {
      const x = desti.left + desti.width / 2 - (origen.left + origen.width / 2);
      const y = desti.top + desti.height / 2 - (origen.top + origen.height / 2);
      paraula.current.style.transform = `translate(${x}px, ${y}px) scale(${MIDA_MARCA / MIDA_PARAULA})`;
    }
    const rellotge = setTimeout(() => acabar.current(), SORTIDA_MS);
    return () => clearTimeout(rellotge);
  }, [fase]);

  return (
    <div className="entrada" data-fase={fase} onClick={() => setFase(5)}>
      <p ref={paraula} className="paraula" aria-label="VORAM">
        VORA<span className="apostrof">’</span>
        <span className="separat">
          <span className="mapa-lletres">M</span>
          <span className="afegit ap">
            <span className="mapa-lletres">AP</span>
          </span>
        </span>
        <span className="separat">
          <span className="afegit p">
            <span className="senyal">P</span>
          </span>
        </span>
      </p>
      <svg className="traca" aria-hidden="true" viewBox="0 0 320 60">
        <path d="M8 14H92L118 40H214L240 14H312" />
      </svg>
    </div>
  );
}
