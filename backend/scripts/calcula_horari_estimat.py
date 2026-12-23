import os
import sys
from collections import defaultdict

from sqlalchemy import create_engine, text

from app.algorismes.horari_osm import llegir_horari_osm
from app.algorismes.horari_tipic import triar_horari_categoria
from app.models.horari_defecte import HORARI_DEFECTE


def main() -> None:
    adreca = os.environ.get("DATABASE_URL")
    if not adreca:
        sys.exit("Falta la variable DATABASE_URL (export a la terminal).")
    if adreca.startswith("postgresql://"):
        adreca = "postgresql+psycopg2://" + adreca[len("postgresql://"):]
    motor = create_engine(adreca)

    with motor.connect() as connexio:
        files_horaris = connexio.execute(
            text("SELECT categoria, horari_osm FROM app.v_establiments WHERE horari_osm IS NOT NULL")
        ).all()
        categories = connexio.execute(
            text("SELECT id_categoria, nom FROM app.categoria_parada")
        ).all()

    horaris_per_categoria = defaultdict(list)
    sense_interpretar = 0
    for categoria, horari_osm in files_horaris:
        intervals = llegir_horari_osm(horari_osm)
        if intervals is None:
            sense_interpretar += 1
        else:
            horaris_per_categoria[categoria].append(intervals)

    desconegudes = [nom for _, nom in categories if nom not in HORARI_DEFECTE]
    if desconegudes:
        sys.exit(f"Categories sense horari de respatller: {desconegudes}")

    files_a_inserir = []
    resum = []
    for id_categoria, nom in categories:
        intervals, font, mostres = triar_horari_categoria(nom, horaris_per_categoria[nom])
        resum.append((nom, font, mostres, len(intervals)))
        for interval in intervals:
            files_a_inserir.append(
                {
                    "id_categoria": id_categoria,
                    "dia": interval.dia,
                    "inici": interval.inici,
                    "fi": interval.fi,
                    "mostres": mostres,
                    "font": font,
                }
            )

    with motor.begin() as connexio:
        connexio.execute(text("DELETE FROM app.horari_estimat"))
        connexio.execute(
            text(
                "INSERT INTO app.horari_estimat (id_categoria, dia, inici, fi, mostres, font) "
                "VALUES (:id_categoria, :dia, :inici, :fi, :mostres, :font)"
            ),
            files_a_inserir,
        )

    print(f"Horaris d'OSM llegits: {len(files_horaris)} (no interpretats: {sense_interpretar})")
    for nom, font, mostres, trams in sorted(resum):
        print(f"{nom:20} font={font:10} mostres={mostres:5} intervals={trams}")
    print(f"Files inserides a app.horari_estimat: {len(files_a_inserir)}")


if __name__ == "__main__":
    main()
