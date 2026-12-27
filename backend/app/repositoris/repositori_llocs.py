from collections.abc import Callable

from sqlalchemy import text
from sqlalchemy.engine import Connection

from app.models.localitzacio import FONT_ADRECA, FONT_CARRER, FONT_LLOC, LlocTrobat

LIMIT_RESULTATS = 50
ORIGEN_SQL = "àáâäèéêëìíîïòóôöùúûüçñÀÁÂÄÈÉÊËÌÍÎÏÒÓÔÖÙÚÛÜÇÑ·'’-."
DESTI_SQL = "aaaaeeeeiiiioooouuuucn" * 2 + " " * 5
assert len(ORIGEN_SQL) == len(DESTI_SQL)


def _normalitzat_sql(columna: str) -> str:
    origen = ORIGEN_SQL.replace("'", "''")
    return f"translate(lower({columna}), '{origen}', '{DESTI_SQL}')"


CONSULTA_ADRECES = text(
    f"""
    SELECT a.street AS nom,
           ST_Y(ST_Transform(a.way, 4326)) AS latitud,
           ST_X(ST_Transform(a.way, 4326)) AS longitud
    FROM clean.addresses a
    WHERE a.street IS NOT NULL
      AND {_normalitzat_sql('a.street')} LIKE ALL (:patrons)
      AND regexp_replace(a.housenumber, '[^0-9].*$', '') = :numero
    ORDER BY length(a.street)
    LIMIT {LIMIT_RESULTATS}
    """
)

CONSULTA_LLOCS = text(
    f"""
    SELECT p.name AS nom,
           ST_Y(ST_Transform(p.way, 4326)) AS latitud,
           ST_X(ST_Transform(p.way, 4326)) AS longitud
    FROM clean.places p
    WHERE p.name IS NOT NULL
      AND {_normalitzat_sql('p.name')} LIKE ALL (:patrons)
    ORDER BY length(p.name)
    LIMIT {LIMIT_RESULTATS}
    """
)

CONSULTA_CARRERS = text(
    f"""
    SELECT s.name AS nom,
           ST_Y(ST_Transform(ST_ClosestPoint(ST_Collect(s.way), ST_Centroid(ST_Collect(s.way))), 4326)) AS latitud,
           ST_X(ST_Transform(ST_ClosestPoint(ST_Collect(s.way), ST_Centroid(ST_Collect(s.way))), 4326)) AS longitud
    FROM clean.streets s
    WHERE s.name IS NOT NULL
      AND {_normalitzat_sql('s.name')} LIKE ALL (:patrons)
    GROUP BY s.name
    ORDER BY length(s.name)
    LIMIT {LIMIT_RESULTATS}
    """
)

CercarOsm = Callable[[tuple[str, ...], str | None], list[LlocTrobat]]


def patrons(tokens: tuple[str, ...]) -> list[str]:
    return [f"%{token}%" for token in tokens]


def _llocs_des_de_files(files, font: str) -> list[LlocTrobat]:
    return [
        LlocTrobat(str(f["nom"]), float(f["latitud"]), float(f["longitud"]), font)
        for f in files
    ]


def cercar_osm_des_de_connexio(connexio: Connection) -> CercarOsm:
    def cercar(tokens: tuple[str, ...], numero: str | None) -> list[LlocTrobat]:
        if not tokens:
            return []
        parametres = {"patrons": patrons(tokens)}
        trobats: list[LlocTrobat] = []
        if numero is not None:
            files = connexio.execute(CONSULTA_ADRECES, {**parametres, "numero": numero}).mappings().all()
            if files:
                return _llocs_des_de_files(files, FONT_ADRECA)
        files = connexio.execute(CONSULTA_LLOCS, parametres).mappings().all()
        trobats += _llocs_des_de_files(files, FONT_LLOC)
        if numero is None:
            files = connexio.execute(CONSULTA_CARRERS, parametres).mappings().all()
            trobats += _llocs_des_de_files(files, FONT_CARRER)
        return trobats

    return cercar