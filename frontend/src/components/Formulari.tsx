import type { FormEvent, RefObject } from "react";

const MAX_CARACTERS = 500;
const EXEMPLES = [
  "Mañana a las 10 en Plaza España, pasando por una farmacia y un Mercadona",
  "Voy al Camp Nou y antes quiero poner gasolina",
  "Esta noche a las 21:30 en Arc de Triomf, me quedo dos horas",
];

type Props = {
  frase: string;
  ambAparcament: boolean;
  carregant: boolean;
  camp: RefObject<HTMLTextAreaElement | null>;
  enCanviarFrase: (frase: string) => void;
  enCanviarAparcament: (actiu: boolean) => void;
  enEnviar: () => void;
};

export function Formulari(props: Props) {
  const { frase, ambAparcament, carregant, camp, enCanviarFrase, enCanviarAparcament, enEnviar } = props;

  function enviar(esdeveniment: FormEvent) {
    esdeveniment.preventDefault();
    enEnviar();
  }

  function triarExemple(exemple: string) {
    enCanviarFrase(exemple);
    camp.current?.focus();
  }

  return (
    <form className="formulari" onSubmit={enviar}>
      <label className="pregunta" htmlFor="frase">
        ¿A dónde vas y qué necesitas por el camino?
      </label>
      <textarea
        id="frase"
        ref={camp}
        value={frase}
        maxLength={MAX_CARACTERS}
        rows={3}
        required
        placeholder="Quiero llegar a las 10 a…"
        aria-describedby="ajuda-frase"
        onChange={(esdeveniment) => enCanviarFrase(esdeveniment.target.value)}
      />
      <p id="ajuda-frase" className="ajuda">
        Si no dices desde dónde sales, usamos tu ubicación.
      </p>
      <label className="interruptor">
        <input
          type="checkbox"
          checked={ambAparcament}
          onChange={(esdeveniment) => enCanviarAparcament(esdeveniment.target.checked)}
        />
        <span>Buscar dónde aparcar</span>
      </label>
      <button type="submit" className="accio" disabled={carregant || frase.trim() === ""}>
        {carregant ? "Creando la ruta…" : "Crear ruta"}
      </button>
      {frase === "" && (
        <div className="exemples">
          <p>Prueba con un ejemplo:</p>
          <ul>
            {EXEMPLES.map((exemple) => (
              <li key={exemple}>
                <button type="button" onClick={() => triarExemple(exemple)}>
                  {exemple}
                </button>
              </li>
            ))}
          </ul>
        </div>
      )}
      <p className="ajuda">
        No escribas datos personales, como la dirección de tu casa. Un servicio de inteligencia artificial lee la
        frase para entenderla.
      </p>
    </form>
  );
}
