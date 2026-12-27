import os
import sys
from datetime import datetime

from sqlalchemy import create_engine

from app.serveis.planificador import candidats_des_de_connexio, planificar_parades
from app.serveis.ruta_guia import proveidors_des_de_entorn

PLACA_CATALUNYA = (41.3870, 2.1701)
SAGRADA_FAMILIA = (41.4036, 2.1744)
CATEGORIES = ["farmacia", "gasolinera", "supermercat"]
NOMS = [None, None, "Mercadona"]
SORTIDA = datetime(2026, 12, 28, 10, 0)


def main() -> None:
    adreca = os.environ.get("DATABASE_URL")
    if not adreca:
        sys.exit("Falta la variable DATABASE_URL (export a la terminal).")
    if adreca.startswith("postgresql://"):
        adreca = "postgresql+psycopg2://" + adreca[len("postgresql://"):]
    motor = create_engine(adreca)
    proveidors = proveidors_des_de_entorn()
    print(f"Proveidors de ruta guia configurats: {[nom for nom, _ in proveidors] or 'cap (linia recta)'}")

    with motor.connect() as connexio:
        resultat = planificar_parades(
            PLACA_CATALUNYA,
            SAGRADA_FAMILIA,
            SORTIDA,
            CATEGORIES,
            candidats_des_de_connexio(connexio),
            proveidors=proveidors,
            noms=NOMS,
        )

    print(f"Font de la ruta guia: {resultat.font_guia}")
    for avis in resultat.avisos:
        print(f"AVIS [{avis.codi}]: {avis.text}")
    if resultat.pla is None:
        print("No hi ha pla.")
        return
    pla = resultat.pla
    print(f"Intents de ruta guia fallits: {pla.traca[0].dades['intents_fallits']}")
    for parada in pla.parades:
        lloc = parada.establiment
        print(
            f"{parada.arribada:%H:%M} {parada.categoria:12} {lloc.nom} "
            f"({lloc.latitud:.4f}, {lloc.longitud:.4f}) +{parada.durada_min} min {[a.codi for a in parada.avisos]} alternatives: {[a.nom for a in parada.alternatives]}"
        )
    print(f"Arribada al desti: {pla.arribada_desti:%H:%M}  temps total: {pla.temps_total_min:.1f} min")
    print(f"Mode de seleccio usat: {pla.seleccio_usada}")
    print(f"Passos de la traca: {[pas.pas for pas in pla.traca]}")


if __name__ == "__main__":
    main()
