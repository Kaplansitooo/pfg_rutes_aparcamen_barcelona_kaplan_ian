from collections.abc import Mapping
from math import asin, cos, radians, sin, sqrt

from sqlalchemy import text
from sqlalchemy.engine import Connection

from app.algorismes.horari_aparcament import llegir_horari_municipal
from app.algorismes.horari_osm import llegir_horari_osm
from app.models.aparcament import zona_des_de_fila
from app.models.circuit import CandidatAparcament, ParkingReserva

RADI_RESERVA_M = 1000
DISTANCIA_DUPLICAT_M = 50
TIPUS_CIRCUIT = ("VM", "AZL", "DUM")
TIPUS_PARKING_OSM = ("underground", "multi-storey", "surface")
ACCES_OSM_PUBLIC = ("yes", "public", "permissive")

CONSULTA_TRAMS = text(
    """
    WITH desti_punt AS (
        SELECT ST_Transform(ST_SetSRID(ST_MakePoint(:longitud, :latitud), 4326), 25831) AS geometria
    )
    SELECT
        t.id_tram,
        t.tipus,
        t.places,
        t.suspitos,
        t.adreca,
        ST_AsGeoJSON(ST_Transform(ST_Multi(t.geometry), 4326), 5)::json AS linia,
        ST_Distance(t.geometry, desti_punt.geometria) AS distancia_m,
        ST_Y(ST_Transform(ST_ClosestPoint(t.geometry, desti_punt.geometria), 4326)) AS latitud,
        ST_X(ST_Transform(ST_ClosestPoint(t.geometry, desti_punt.geometria), 4326)) AS longitud,
        h.id_horari,
        h.inclus_festius,
        h.parquing_sols_dins_horari,
        h.especial,
        COALESCE(i.intervals, '[]'::json) AS intervals,
        f.tipus_fraccio,
        f.temps_maxim::float AS temps_maxim,
        f.import_fraccio::float AS import_fraccio,
        f.import_maxim::float AS import_maxim
    FROM opendata.trams t CROSS JOIN desti_punt
    LEFT JOIN opendata.horaris h ON h.id_horari = t.horari
    LEFT JOIN LATERAL (
        SELECT json_agg(json_build_object('dia', hi.dia, 'inici', hi.inici, 'fi', hi.fi)) AS intervals
        FROM opendata.horaris_intervals hi
        WHERE hi.id_horari = h.id_horari
    ) i ON true
    LEFT JOIN opendata.tarifes f ON f.id_tarifa = t.tarifa
    WHERE t.tipus = ANY(:tipus)
      AND ST_DWithin(t.geometry, desti_punt.geometria, :radi)
    """
)

CONSULTA_PARKINGS_MUNICIPALS = text(
    """
    WITH desti_punt AS (
        SELECT ST_Transform(ST_SetSRID(ST_MakePoint(:longitud, :latitud), 4326), 25831) AS geometria
    )
    SELECT a.id, a.nom, a.latitud, a.longitud, a.obert_24h, a.horari_text,
           ST_Distance(a.geometry, desti_punt.geometria) AS distancia_m
    FROM opendata.aparcaments a, desti_punt
    WHERE ST_DWithin(a.geometry, desti_punt.geometria, :radi)
    """
)

CONSULTA_PARKINGS_OSM = text(
    """
    WITH desti_punt AS (
        SELECT ST_Transform(ST_SetSRID(ST_MakePoint(:longitud, :latitud), 4326), 25831) AS geometria
    )
    SELECT p.osm_id, p.name, p.fee, p.opening_hours, p.capacity_num,
           ST_Y(ST_Transform(ST_PointOnSurface(p.way), 4326)) AS latitud,
           ST_X(ST_Transform(ST_PointOnSurface(p.way), 4326)) AS longitud,
           ST_Distance(p.way, desti_punt.geometria) AS distancia_m
    FROM clean.parking_lots p, desti_punt
    WHERE p.parking = ANY(:tipus)
      AND (p.access IS NULL OR p.access = ANY(:acces))
      AND ST_DWithin(p.way, desti_punt.geometria, :radi)
    """
)

#conversio a py objecte de candidat de aparcament
def candidat_des_de_fila(fila: Mapping) -> CandidatAparcament:
    return CandidatAparcament(
        identificador=str(fila["id_tram"]),
        tipus=fila["tipus"],
        latitud=float(fila["latitud"]),
        longitud=float(fila["longitud"]),
        places=int(fila["places"] or 0),
        distancia_desti_m=float(fila["distancia_m"]),
        sospitos=bool(fila["suspitos"]),
        zona=zona_des_de_fila(dict(fila)),
        adreca=fila.get("adreca"),
        linia=fila.get("linia"),
    )

#conversio a py objecte de parking tancat
def reserva_municipal_des_de_fila(fila: Mapping) -> ParkingReserva:
    return ParkingReserva(
        identificador=f"municipal-{fila['id']}",
        nom=fila["nom"],
        font="municipal",
        latitud=float(fila["latitud"]),
        longitud=float(fila["longitud"]),
        distancia_desti_m=float(fila["distancia_m"]),
        horari=llegir_horari_municipal(bool(fila["obert_24h"]), fila["horari_text"]),
        gratuit=None,
    )

#conversio a py objecte de candidat de aparcament gratuit
def _gratuit_osm(fee: str | None) -> bool | None:
    if fee == "no":
        return True
    if fee == "yes":
        return False
    return None

#conversio a py objecte de candidat de aparcament desde dades OSM
def reserva_osm_des_de_fila(fila: Mapping) -> ParkingReserva:
    capacitat = fila["capacity_num"]
    return ParkingReserva(
        identificador=f"osm-{fila['osm_id']}",
        nom=fila["name"],
        font="osm",
        latitud=float(fila["latitud"]),
        longitud=float(fila["longitud"]),
        distancia_desti_m=float(fila["distancia_m"]),
        horari=llegir_horari_osm(fila["opening_hours"]),
        gratuit=_gratuit_osm(fila["fee"]),
        places=None if capacitat is None else int(capacitat),
    )

#retorna la distancia entre dos parkings en metres (harvesine)
def _distancia_m(a: ParkingReserva, b: ParkingReserva) -> float:
    lat_a, lat_b = radians(a.latitud), radians(b.latitud)
    h = (
        sin((lat_b - lat_a) / 2) ** 2
        + cos(lat_a) * cos(lat_b) * sin(radians(b.longitud - a.longitud) / 2) ** 2
    )
    return 2 * 6371000.0 * asin(sqrt(h))

#uneix parkings de OSM i OpenDataBcn prioritzand ODBcn despres de haberles obtingut de la BD
def unir_reserves(
    municipals: list[ParkingReserva], osm: list[ParkingReserva]
) -> list[ParkingReserva]:
    complement = [
        o
        for o in osm
        if all(_distancia_m(o, m) > DISTANCIA_DUPLICAT_M for m in municipals)
    ]
    return municipals + complement

#retorna tots els candidats que pasen els filtres
def candidats_al_voltant(
    connexio: Connection, latitud: float, longitud: float, radi_m: float
) -> list[CandidatAparcament]:
    files = connexio.execute(
        CONSULTA_TRAMS,
        {"latitud": latitud, "longitud": longitud, "radi": radi_m, "tipus": list(TIPUS_CIRCUIT)},
    ).mappings().all()
    return [candidat_des_de_fila(fila) for fila in files]

#uneix les reserves apartir de les querys executades de les dos fonts de dades
def reserves_al_voltant(
    connexio: Connection, latitud: float, longitud: float, radi_m: float = RADI_RESERVA_M
) -> list[ParkingReserva]:
    parametres = {"latitud": latitud, "longitud": longitud, "radi": radi_m}
    municipals = [
        reserva_municipal_des_de_fila(f)
        for f in connexio.execute(CONSULTA_PARKINGS_MUNICIPALS, parametres).mappings().all()
    ]
    parametres_osm = {**parametres, "tipus": list(TIPUS_PARKING_OSM), "acces": list(ACCES_OSM_PUBLIC)}
    osm = [
        reserva_osm_des_de_fila(f)
        for f in connexio.execute(CONSULTA_PARKINGS_OSM, parametres_osm).mappings().all()
    ]
    return unir_reserves(municipals, osm)
