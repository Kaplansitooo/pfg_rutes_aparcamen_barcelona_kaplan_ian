from collections.abc import Mapping

from sqlalchemy import text
from sqlalchemy.engine import Connection

from app.algorismes.horari_miteco import llegir_horari_miteco
from app.algorismes.horari_osm import llegir_horari_osm
from app.models.aparcament import Interval
from app.models.parada import Establiment, FontHorari, Gasolinera, HorariEstabliment

MARGE_CORREDOR_M = 1500

CONSULTA_ESTABLIMENTS = text(
    """
    SELECT identificador, nom, categoria, horari_osm, latitud, longitud
    FROM app.v_establiments
    WHERE categoria = :categoria
      AND ST_DWithin(
            way,
            ST_Transform(
                ST_SetSRID(
                    ST_MakeLine(
                        ST_MakePoint(:lon_origen, :lat_origen),
                        ST_MakePoint(:lon_desti, :lat_desti)
                    ),
                    4326
                ),
                25831
            ),
            :marge
          )
    """
)

CONSULTA_GASOLINERES = text(
    """
    SELECT identificador, nom, horari_miteco, preu_95, preu_98, preu_gasoil, latitud, longitud
    FROM app.v_gasolineres
    WHERE ST_DWithin(
            geometry,
            ST_Transform(
                ST_SetSRID(
                    ST_MakeLine(
                        ST_MakePoint(:lon_origen, :lat_origen),
                        ST_MakePoint(:lon_desti, :lat_desti)
                    ),
                    4326
                ),
                25831
            ),
            :marge
          )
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


def establiment_des_de_fila(
    fila: Mapping, horari_tipic: Mapping[str, tuple[Interval, ...]]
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
    )


def gasolinera_des_de_fila(
    fila: Mapping, horari_tipic: Mapping[str, tuple[Interval, ...]]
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
    )


def carregar_horari_tipic(connexio: Connection) -> dict[str, tuple[Interval, ...]]:
    per_categoria: dict[str, list[Interval]] = {}
    for fila in connexio.execute(CONSULTA_HORARI_TIPIC).mappings():
        per_categoria.setdefault(fila["categoria"], []).append(
            Interval(fila["dia"], fila["inici"], fila["fi"])
        )
    return {categoria: tuple(intervals) for categoria, intervals in per_categoria.items()}


def _parametres_corredor(
    origen: tuple[float, float], desti: tuple[float, float], marge_m: float
) -> dict:
    return {
        "lat_origen": origen[0],
        "lon_origen": origen[1],
        "lat_desti": desti[0],
        "lon_desti": desti[1],
        "marge": marge_m,
    }


def establiments_al_corredor(
    connexio: Connection,
    categoria: str,
    origen: tuple[float, float],
    desti: tuple[float, float],
    horari_tipic: Mapping[str, tuple[Interval, ...]],
    marge_m: float = MARGE_CORREDOR_M,
) -> list[Establiment]:
    parametres = _parametres_corredor(origen, desti, marge_m)
    parametres["categoria"] = categoria
    files = connexio.execute(CONSULTA_ESTABLIMENTS, parametres).mappings().all()
    return [establiment_des_de_fila(fila, horari_tipic) for fila in files]


def gasolineres_al_corredor(
    connexio: Connection,
    origen: tuple[float, float],
    desti: tuple[float, float],
    horari_tipic: Mapping[str, tuple[Interval, ...]],
    marge_m: float = MARGE_CORREDOR_M,
) -> list[Gasolinera]:
    parametres = _parametres_corredor(origen, desti, marge_m)
    files = connexio.execute(CONSULTA_GASOLINERES, parametres).mappings().all()
    return [gasolinera_des_de_fila(fila, horari_tipic) for fila in files]