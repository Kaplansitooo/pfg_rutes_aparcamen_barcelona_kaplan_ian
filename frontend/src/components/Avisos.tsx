import type { Avis } from "../tipus";

export function Avisos({ avisos }: { avisos: Avis[] }) {
  if (avisos.length === 0) return null;
  return (
    <ul className="avisos">
      {avisos.map((avis) => (
        <li key={avis.codi + avis.text}>{avis.text}</li>
      ))}
    </ul>
  );
}
