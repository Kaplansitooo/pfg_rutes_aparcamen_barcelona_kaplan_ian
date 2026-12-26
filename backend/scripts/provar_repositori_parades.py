import os
import sys

from sqlalchemy import create_engine

from app.serveis.ruta_guia import ruta_recta
from app.repositoris.repositori_parades import (
    carregar_horari_tipic,
    establiments_al_corredor,
    gasolineres_al_corredor,
)

PLACA_CATALUNYA = (41.3870, 2.1701)
SAGRADA_FAMILIA = (41.4036, 2.1744)
CATEGORIES = ["farmacia", "supermercat", "restaurant", "cafe"]


def main() -> None:
    adreca = os.environ.get("DATABASE_URL")
    if not adreca:
        sys.exit("Falta la variable DATABASE_URL (export a la terminal).")
    if adreca.startswith("postgresql://"):
        adreca = "postgresql+psycopg2://" + adreca[len("postgresql://"):]
    motor = create_engine(adreca)
    ruta = ruta_recta(PLACA_CATALUNYA, SAGRADA_FAMILIA)

    with motor.connect() as connexio:
        horari_tipic = carregar_horari_tipic(connexio)
        print(f"Categories amb horari tipic: {len(horari_tipic)}")

        for categoria in CATEGORIES:#recoleccio de dades de execucio per printar
            establiments = establiments_al_corredor(
                connexio, categoria, ruta, horari_tipic
            )
            amb_horari_real = sum(
                1 for e in establiments if e.horari and e.horari.font.value == "real"
            )
            sense_horari = sum(1 for e in establiments if e.horari is None)
            print(
                f"{categoria:12} candidats={len(establiments):4} "
                f"horari_real={amb_horari_real:4} sense_horari={sense_horari}"
            )
            if establiments:
                primer = establiments[0]
                print(f"   exemple: {primer.identificador} {primer.nom} ({primer.latitud:.4f}, {primer.longitud:.4f})")

        gasolineres = gasolineres_al_corredor(
            connexio, ruta, horari_tipic
        )
        print(f"gasolineres al corredor: {len(gasolineres)}")
        for gasolinera in gasolineres[:3]:
            print(
                f"   {gasolinera.identificador} {gasolinera.nom} "
                f"95={gasolinera.preu_95} gasoil={gasolinera.preu_gasoil} "
                f"horari={gasolinera.horari.font.value if gasolinera.horari else None}"
            )


if __name__ == "__main__":
    main()
