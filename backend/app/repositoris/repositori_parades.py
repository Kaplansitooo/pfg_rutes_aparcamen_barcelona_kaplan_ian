from collections.abc import Mapping

from sqlalchemy import text
from sqlalchemy.engine import Connection

from app.algorismes.horari_miteco import llegir_horari_miteco
from app.algorismes.horari_osm import llegir_horari_osm
from app.models.aparcament import Interval
from app.models.parada import Establiment, FontHorari, Gasolinera, HorariEstabliment
from app.models.ruta_guia import FONT_RECTA, RutaGuia

MARGE_CORREDOR_M = 800

CONSULTA_ESTABLIMENTS = text(
    """
    WITH ruta AS (
        SELECT ST_Transform(ST_GeomFromText(:linia, 4326), 25831) AS geometria
    )
    SELECT e.identificador, e.nom, e.categoria, e.horari_osm, e.latitud, e.longitud,
           ST_Distance(e.way, ruta.geometria) AS distancia_ruta_m
    FROM app.v_establiments e, ruta
    WHERE e.categoria = :categoria
      AND ST_DWithin(e.way, ruta.geometria, :marge)
    """
)

CONSULTA_GASOLINERES = text(
    """
    WITH ruta AS (
        SELECT ST_Transform(ST_GeomFromText(:linia, 4326), 25831) AS geometria
    )
    SELECT g.identificador, g.nom, g.horari_miteco, g.preu_95, g.preu_98, g.preu_gasoil,
           g.latitud, g.longitud,
           ST_Distance(g.geometry, ruta.geometria) AS distancia_ruta_m
    FROM app.v_gasolineres g, ruta
    WHERE ST_DWithin(g.geometry, ruta.geometria, :marge)
    """
)

CONSULTA_HORARI_TIPIC = text(
    """
    SELECT c.nom AS categoria, h.dia, h.inici, h.fi
    FROM app.horari_estimat h
    JOIN app.categoria_parada c ON c.id_categoria = h.id_categoria
    ORDER BY c.nom, h.dia, h.inici
    """
)


def _decimal_a_float(valor) -> float | None:
    return None if valor is None else float(valor)


def _horari_aproximat(
    categoria: str, horari_tipic: Mapping[str, tuple[Interval, ...]]
) -> HorariEstabliment | None:
    intervals = horari_tipic.get(categoria)
    if not intervals:
        return None
    return HorariEstabliment(intervals, FontHorari.APROXIMAT)


def _distancia_ruta(fila: Mapping, amb_distancia_ruta: bool) -> float | None:
    if not amb_distancia_ruta:
        return None
    return _decimal_a_float(fila.get("distancia_ruta_m"))


def establiment_des_de_fila(
    fila: Mapping,
    horari_tipic: Mapping[str, tuple[Interval, ...]],
    amb_distancia_ruta: bool = True,
) -> Establiment:
    intervals = llegir_horari_osm(fila["horari_osm"])
    if intervals is not None:
        horari = HorariEstabliment(intervals, FontHorari.REAL)
    else:
        horari = _horari_aproximat(fila["categoria"], horari_tipic)
    return Establiment(
        identificador=str(fila["identificador"]),
        nom=fila["nom"],
        categoria=fila["categoria"],
        latitud=float(fila["latitud"]),
        longitud=float(fila["longitud"]),
        horari=horari,
        distancia_ruta_m=_distancia_ruta(fila, amb_distancia_ruta),
    )


def gasolinera_des_de_fila(
    fila: Mapping,
    horari_tipic: Mapping[str, tuple[Interval, ...]],
    amb_distancia_ruta: bool = True,
) -> Gasolinera:
    intervals = llegir_horari_miteco(fila["horari_miteco"])
    if intervals is not None:
        horari = HorariEstabliment(intervals, FontHorari.REAL)
    else:
        horari = _horari_aproximat("gasolinera", horari_tipic)
    return Gasolinera(
        identificador=str(fila["identificador"]),
        nom=fila["nom"],
        latitud=float(fila["latitud"]),
        longitud=float(fila["longitud"]),
        horari=horari,
        preu_95=_decimal_a_float(fila["preu_95"]),
        preu_98=_decimal_a_float(fila["preu_98"]),
        preu_gasoil=_decimal_a_float(fila["preu_gasoil"]),
        distancia_ruta_m=_distancia_ruta(fila, amb_distancia_ruta),
    )


def carregar_horari_tipic(connexio: Connection) -> dict[str, tuple[Interval, ...]]:
    per_categoria: dict[str, list[Interval]] = {}
    for fila in connexio.execute(CONSULTA_HORARI_TIPIC).mappings():
        per_categoria.setdefault(fila["categoria"], []).append(
            Interval(fila["dia"], fila["inici"], fila["fi"])
        )
    return {categoria: tuple(intervals) for categoria, intervals in per_categoria.items()}


def linia_wkt(ruta: RutaGuia) -> str:
    parelles = ", ".join(f"{lon} {lat}" for lat, lon in ruta.punts)
    return f"LINESTRING({parelles})"


def _parametres_corredor(ruta: RutaGuia, marge_m: float) -> dict:
    return {"linia": linia_wkt(ruta), "marge": marge_m}


def establiments_al_corredor(
    connexio: Connection,
    categoria: str,
    ruta: RutaGuia,
    horari_tipic: Mapping[str, tuple[Interval, ...]],
    marge_m: float = MARGE_CORREDOR_M,
) -> list[Establiment]:
    parametres = _parametres_corredor(ruta, marge_m)
    parametres["categoria"] = categoria
    files = connexio.execute(CONSULTA_ESTABLIMENTS, parametres).mappings().all()
    amb_distancia = ruta.font != FONT_RECTA
    return [establiment_des_de_fila(fila, horari_tipic, amb_distancia) for fila in files]


def gasolineres_al_corredor(
    connexio: Connection,
    ruta: RutaGuia,
    horari_tipic: Mapping[str, tuple[Interval, ...]],
    marge_m: float = MARGE_CORREDOR_M,
) -> list[Gasolinera]:
    files = connexio.execute(CONSULTA_GASOLINERES, _parametres_corredor(ruta, marge_m)).mappings().all()
    amb_distancia = ruta.font != FONT_RECTA
    return [gasolinera_des_de_fila(fila, horari_tipic, amb_distancia) for fila in files]
