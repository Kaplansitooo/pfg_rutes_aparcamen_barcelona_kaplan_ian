import os
import sys
import time

from sqlalchemy import create_engine

from app.algorismes.interpretacio import ESQUEMA
from app.repositoris.repositori_llocs import cercar_osm_des_de_connexio
from app.serveis.geocodificador import cercador_ors_des_de_entorn, localitzar
from app.serveis.interpret import ara_a_barcelona, interpretar
from app.serveis.proveidors_llm import proveidors_llm_des_de_entorn

PAUSA_S = 15
FRASES = [
    "Quiero llegar mañana a las 9 a Plaza España, pasando por una gasolinera y una farmacia. Estaré 2 horas.",
    "Voy de calle Mallorca 401 al Camp Nou y antes quiero parar en un Mercadona 15 minutos",
    "Salgo el martes a las 18:30 hacia la Sagrada Familia, primero gasolinera diésel y luego un café, sin parking",
    "Llévame a Paseo de Gracia 43 pasando por Aragó 200",
    "Quiero poner gasolina",
    "Llevame desde carrer llorer hasta paseo de gracia pasando por una farmacia y un mercadona",
    "Tengo que sacar dinero, después comprar pan y acabar en el Tibidabo",
]


def main() -> None:
    adreca = os.environ.get("DATABASE_URL")
    if not adreca:
        sys.exit("Falta la variable DATABASE_URL (export a la terminal).")
    if adreca.startswith("postgresql://"):
        adreca = "postgresql+psycopg2://" + adreca[len("postgresql://"):]
    proveidors = proveidors_llm_des_de_entorn(ESQUEMA)
    if len(sys.argv) > 1:
        proveidors = [(nom, proveidor) for nom, proveidor in proveidors if nom == sys.argv[1]]
    if not proveidors:
        sys.exit("Cap LLM disponible: falta GROQ_API_KEY, OPENROUTER_API_KEY o GEMINI_API_KEY.")
    ara = ara_a_barcelona()
    cercar_ors = cercador_ors_des_de_entorn()
    print(f"Ara: {ara}  LLM disponibles: {[nom for nom, _ in proveidors]}  ORS: {cercar_ors is not None}")

    with create_engine(adreca).connect() as connexio:
        cercar_osm = cercar_osm_des_de_connexio(connexio)
        for index, frase in enumerate(FRASES):
            if index:
                time.sleep(PAUSA_S)
            inici = time.perf_counter()
            resultat = interpretar(
                frase, ara, proveidors, lambda text: localitzar(text, cercar_osm, cercar_ors)
            )
            print(f"\n> {frase}")
            print(f"  LLM: {resultat.proveidor} ({time.perf_counter() - inici:.1f} s) intents={list(resultat.intents)}")
            peticio = resultat.peticio
            if peticio is not None:
                for camp, lloc in (("origen", resultat.origen), ("destí", resultat.desti)):
                    detall = f"{lloc.nom} ({lloc.latitud:.5f}, {lloc.longitud:.5f}) font={lloc.font}" if lloc else None
                    print(f"  {camp}: {detall}")
                print(f"  parades: {[(p.categoria, p.nom, p.durada_min) for p in peticio.parades]}")
                print(f"  ordre: {peticio.restriccions_ordre}")
                print(f"  arribada: {peticio.arribada}  sortida: {peticio.sortida}  estada: {peticio.estada_min} min")
                print(
                    f"  combustible: {peticio.combustible}  aparcament: {peticio.amb_aparcament}"
                    f"  reserva: {peticio.amb_reserva}"
                )
            print(f"  falta: {list(resultat.falta)}")
            for avis in resultat.avisos:
                print(f"  AVIS [{avis.codi}]: {avis.text}")


if __name__ == "__main__":
    main()
