import os
import sys

from sqlalchemy import create_engine

from app.repositoris.repositori_llocs import cercar_osm_des_de_connexio
from app.serveis.geocodificador import cercador_ors_des_de_entorn, localitzar

TEXTOS = [
    "Carrer de Mallorca 401",
    "calle Mallorca 401",
    "Passeig de Gràcia 43",
    "Plaça Catalunya",
    "Plaza España",
    "Plaça Espanya",
    "calle Diagonal",
    "Farmàcia Sànchez Priego",
    "Sagrada Familia",
    "Camp Nou",
    "Mercadona",
    "xyzzy",
    "estacion de tren de paseo de gracia",
    "Estació de Sants",
    "metro Diagonal",
    "Estació del Nord",
]


def main() -> None:
    adreca = os.environ.get("DATABASE_URL")
    if not adreca:
        sys.exit("Falta la variable DATABASE_URL (export a la terminal).")
    if adreca.startswith("postgresql://"):
        adreca = "postgresql+psycopg2://" + adreca[len("postgresql://"):]
    motor = create_engine(adreca)
    cercar_ors = cercador_ors_des_de_entorn()
    print(f"ORS disponible: {cercar_ors is not None}")

    with motor.connect() as connexio:
        cercar_osm = cercar_osm_des_de_connexio(connexio)
        for text in TEXTOS:
            resultat = localitzar(text, cercar_osm, cercar_ors)
            if resultat.lloc is None:
                print(f"{text!r:32} -> no trobat intents={list(resultat.intents)}")
                continue
            lloc = resultat.lloc
            print(
                f"{text!r:32} -> {lloc.nom!r} ({lloc.latitud:.5f}, {lloc.longitud:.5f}) "
                f"font={lloc.font} punt={lloc.puntuacio:.2f} avisos={[a.codi for a in resultat.avisos]} "
                f"intents={list(resultat.intents)}"
            )


if __name__ == "__main__":
    main()