import os

import psycopg2
from psycopg2.extras import RealDictCursor

from app.models.aparcament import ZonaAparcament, zona_des_de_fila

CONSULTA_ZONES = """
SELECT
    t.id_tram,
    t.tipus,
    h.id_horari,
    h.inclus_festius,
    h.parquing_sols_dins_horari,
    h.especial,
    COALESCE(i.intervals, '[]'::json) AS intervals,
    f.tipus_fraccio,
    f.temps_maxim::float AS temps_maxim,
    f.import_fraccio::float AS import_fraccio,
    f.import_maxim::float AS import_maxim
FROM opendata.trams t
LEFT JOIN opendata.horaris h ON h.id_horari = t.horari
LEFT JOIN LATERAL (
    SELECT json_agg(json_build_object('dia', hi.dia, 'inici', hi.inici, 'fi', hi.fi)) AS intervals
    FROM opendata.horaris_intervals hi
    WHERE hi.id_horari = h.id_horari
) i ON true
LEFT JOIN opendata.tarifes f ON f.id_tarifa = t.tarifa
WHERE t.id_tram = ANY(%s)
"""


def obrir_connexio():
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError("Falta la variable d'entorn DATABASE_URL")
    return psycopg2.connect(url)


def obtenir_zones(ids_tram: list[int]) -> dict[int, ZonaAparcament]:
    if not ids_tram:
        return {}
    connexio = obrir_connexio()
    try:
        with connexio.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(CONSULTA_ZONES, (ids_tram,))
            files = cursor.fetchall()
    finally:
        connexio.close()
    return {fila["id_tram"]: zona_des_de_fila(fila) for fila in files}