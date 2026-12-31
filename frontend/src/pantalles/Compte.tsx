import { type FormEvent, useRef, useState } from "react";
import { crearCompte, desarLloc, eliminarCompte, eliminarLloc, ErrorApi, iniciarSessio } from "../api";
import { AvisPetit } from "../components/Comuns";
import { majuscula } from "../format";
import type { LlocDesat, Sessio } from "../tipus";

const MIN_CONTRASENYA = 15;
const MAX_CONTRASENYA = 128;

function useAccio(enCaducar: () => void) {
  const [ocupat, setOcupat] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function fer(accio: () => Promise<void>, ambSessio = true) {
    setOcupat(true);
    setError(null);
    try {
      await accio();
    } catch (motiu) {
      if (ambSessio && motiu instanceof ErrorApi && motiu.estat === 401) enCaducar();
      setError(motiu instanceof ErrorApi ? motiu.message : "Algo ha fallado. Prueba otra vez.");
    } finally {
      setOcupat(false);
    }
  }

  return { ocupat, error, fer };
}

type PropsContrasenya = { id: string; valor: string; nova?: boolean; enCanviar: (valor: string) => void };

function CampContrasenya({ id, valor, nova = false, enCanviar }: PropsContrasenya) {
  const [visible, setVisible] = useState(false);
  return (
    <div className="camp">
      <label htmlFor={id}>Contraseña</label>
      <div className="amb-boto">
        <input
          id={id}
          type={visible ? "text" : "password"}
          value={valor}
          required
          minLength={nova ? MIN_CONTRASENYA : undefined}
          maxLength={MAX_CONTRASENYA}
          autoComplete={nova ? "new-password" : "current-password"}
          autoCapitalize="none"
          onChange={(e) => enCanviar(e.target.value)}
        />
        <button type="button" className="enllac" onClick={() => setVisible(!visible)}>{visible ? "Ocultar" : "Ver"}</button>
      </div>
      {nova && <p>{MIN_CONTRASENYA} caracteres o más. Una frase corta sirve. Apúntala: no podemos recuperarla.</p>}
    </div>
  );
}

function Acces({ enEntrar, enTornar }: { enEntrar: (sessio: Sessio) => void; enTornar: () => void }) {
  const [nova, setNova] = useState(true);
  const [correu, setCorreu] = useState("");
  const [contrasenya, setContrasenya] = useState("");
  const { ocupat, error, fer } = useAccio(() => undefined);

  function enviar(esdeveniment: FormEvent) {
    esdeveniment.preventDefault();
    fer(async () => enEntrar(await (nova ? crearCompte : iniciarSessio)(correu.trim(), contrasenya)), false);
  }

  return (
    <form className="cos-compte" onSubmit={enviar}>
      <div className="pestanyes">
        <button type="button" aria-pressed={nova} onClick={() => setNova(true)}>Crear cuenta</button>
        <button type="button" aria-pressed={!nova} onClick={() => setNova(false)}>Ya tengo una</button>
      </div>
      <div className="camp">
        <label htmlFor="correu">Correo</label>
        <input
          id="correu"
          type="email"
          value={correu}
          required
          maxLength={254}
          autoComplete="username"
          autoCapitalize="none"
          onChange={(e) => setCorreu(e.target.value)}
        />
      </div>
      <CampContrasenya key={String(nova)} id="contrasenya" valor={contrasenya} nova={nova} enCanviar={setContrasenya} />
      {error && <AvisPetit text={error} />}
      <div className="final-compte">
        <button type="submit" className="accio" disabled={ocupat}>
          {ocupat ? "Un momento…" : nova ? "Crear cuenta" : "Entrar"}
        </button>
        <button type="button" className="enllac central" onClick={enTornar}>Seguir sin cuenta</button>
      </div>
    </form>
  );
}

type PropsLlocs = {
  sessio: Sessio;
  llocs: LlocDesat[];
  nomInicial: string;
  enCanviarLlocs: (llocs: LlocDesat[]) => void;
  enSortir: () => void;
};

function Llocs({ sessio, llocs, nomInicial, enCanviarLlocs, enSortir }: PropsLlocs) {
  const [nom, setNom] = useState(majuscula(nomInicial));
  const [adreca, setAdreca] = useState("");
  const [esborrant, setEsborrant] = useState<number | null>(null);
  const [contrasenya, setContrasenya] = useState("");
  const { ocupat, error, fer } = useAccio(enSortir);
  const campAdreca = useRef<HTMLInputElement>(null);
  const dialeg = useRef<HTMLDialogElement>(null);
  const repetit = llocs.some((lloc) => lloc.nom === nom.trim().toLowerCase());

  function desar(esdeveniment: FormEvent) {
    esdeveniment.preventDefault();
    fer(async () => {
      enCanviarLlocs(await desarLloc(sessio.testimoni, nom.trim(), adreca.trim()));
      setNom("");
      setAdreca("");
    });
  }

  function canviar(lloc: LlocDesat) {
    setNom(majuscula(lloc.nom));
    setAdreca(lloc.adreca);
    campAdreca.current?.focus();
  }

  function esborrar(lloc: LlocDesat) {
    if (esborrant !== lloc.id_lloc) return setEsborrant(lloc.id_lloc);
    setEsborrant(null);
    fer(async () => enCanviarLlocs(await eliminarLloc(sessio.testimoni, lloc.id_lloc)));
  }

  function esborrarCompte(esdeveniment: FormEvent) {
    esdeveniment.preventDefault();
    fer(async () => {
      await eliminarCompte(sessio.testimoni, contrasenya);
      dialeg.current?.close();
      enSortir();
    });
  }

  return (
    <div className="cos-compte">
      {llocs.length > 0 && (
        <ul className="llocs">
          {llocs.map((lloc) => (
            <li key={lloc.id_lloc}>
              <span>
                <b>{majuscula(lloc.nom)}</b>
                {lloc.adreca}
              </span>
              <button type="button" className="enllac" onClick={() => canviar(lloc)}>Cambiar</button>
              <button type="button" className="enllac perill" disabled={ocupat} onClick={() => esborrar(lloc)}>
                {esborrant === lloc.id_lloc ? "¿Seguro?" : "Borrar"}
              </button>
            </li>
          ))}
        </ul>
      )}
      <form onSubmit={desar}>
        <h2>{repetit ? "Cambiar un lugar" : "Añadir un lugar"}</h2>
        <div className="camp">
          <label htmlFor="nom">Nombre</label>
          <input id="nom" value={nom} required minLength={3} maxLength={40} placeholder="Casa, trabajo, gimnasio" autoComplete="off" onChange={(e) => setNom(e.target.value)} />
        </div>
        <div className="camp">
          <label htmlFor="adreca">Dirección</label>
          <input id="adreca" ref={campAdreca} value={adreca} required maxLength={150} placeholder="Calle y número" autoComplete="street-address" onChange={(e) => setAdreca(e.target.value)} />
        </div>
        {error && !dialeg.current?.open && <AvisPetit text={error} />}
        <button type="submit" className="accio" disabled={ocupat}>{ocupat ? "Un momento…" : "Guardar lugar"}</button>
      </form>
      <div className="final-compte fila-titol">
        <button type="button" className="enllac" onClick={enSortir}>Cerrar sesión</button>
        <button type="button" className="enllac" onClick={() => dialeg.current?.showModal()}>Borrar cuenta</button>
      </div>
      <dialog ref={dialeg} className="full-dialeg" aria-labelledby="titol-esborrar" onClose={() => setContrasenya("")}>
        <form onSubmit={esborrarCompte}>
          <h2 id="titol-esborrar">Borrar cuenta</h2>
          <p className="suau">Se borran tu correo y tus lugares para siempre.</p>
          <CampContrasenya id="confirmar" valor={contrasenya} enCanviar={setContrasenya} />
          {error && dialeg.current?.open && <AvisPetit text={error} />}
          <button type="submit" className="accio perill" disabled={ocupat}>Borrar para siempre</button>
          <button type="button" className="segona" onClick={() => dialeg.current?.close()}>Cancelar</button>
        </form>
      </dialog>
    </div>
  );
}

type Props = Omit<PropsLlocs, "sessio"> & {
  sessio: Sessio | null;
  enEntrar: (sessio: Sessio) => void;
  enTornar: () => void;
};

export function Compte({ sessio, enEntrar, enTornar, ...llocs }: Props) {
  return (
    <main className="pantalla compte">
      <header>
        <button type="button" className="tornar" onClick={enTornar}>Volver</button>
        <h1 tabIndex={-1} data-titol>{sessio ? "Tus lugares" : "Guarda tus lugares"}</h1>
        <p>{sessio ? sessio.correu : "Con una cuenta puedes escribir «voy a casa». Para todo lo demás no la necesitas."}</p>
      </header>
      {sessio ? <Llocs sessio={sessio} {...llocs} /> : <Acces enEntrar={enEntrar} enTornar={enTornar} />}
    </main>
  );
}
