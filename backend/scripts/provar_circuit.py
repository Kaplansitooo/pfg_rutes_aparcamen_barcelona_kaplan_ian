import os
import sys
from datetime import datetime

from sqlalchemy import create_engine

from app.algorismes.planificacio_parades import Punt
from app.repositoris.repositori_aparcaments import candidats_al_voltant, reserves_al_voltant
from app.serveis.circuit import planificar_circuit

ENTRADA = Punt(41.3870, 2.1701)
DESTI = Punt(41.4036, 2.1744)
ARRIBADA = datetime(2026, 12, 28, 10, 0)
DURADA_MIN = 60


def main() -> None:
    adreca = os.environ.get("DATABASE_URL")
    if not adreca:
        sys.exit("Falta la variable DATABASE_URL (export a la terminal).")
    if adreca.startswith("postgresql://"):
        adreca = "postgresql+psycopg2://" + adreca[len("postgresql://"):]
    motor = create_engine(adreca)

    with motor.connect() as connexio:
        circuit = planificar_circuit(
            DESTI,
            ENTRADA,
            ARRIBADA,
            lambda lat, lon, radi: candidats_al_voltant(connexio, lat, lon, radi),
            lambda lat, lon: reserves_al_voltant(connexio, lat, lon),
            DURADA_MIN,
        )
    #printatje i comprovacio de traca de execucio en la prova
    print(
        f"Radi {circuit.radi_a_peu_min} min a peu, limit {circuit.limit_circuit_min} min, "
        f"circuit {circuit.durada_circuit_min} min, capacitat {circuit.capacitat_places} places"
    )
    for numero, parada in enumerate(circuit.parades, start=1):
        print(
            f"{numero}. tram {parada.identificador} {parada.tipus} {parada.estat.value} "
            f"cost={parada.cost_euros} places={parada.places} a_peu={parada.minuts_a_peu:.1f} min "
            f"({parada.latitud:.5f}, {parada.longitud:.5f})"
        )
        for avis in parada.avisos:
            print(f"     avis {avis.codi}: {avis.text}")
    if circuit.reserva:
        r = circuit.reserva
        print(f"Reserva: {r.identificador} {r.nom} a_peu={r.minuts_a_peu:.1f} min gratuit={r.gratuit}")
        for avis in r.avisos:
            print(f"     avis {avis.codi}: {avis.text}")
    for avis in circuit.avisos:
        print(f"Avis {avis.codi}: {avis.text}")


if __name__ == "__main__":
    main()
