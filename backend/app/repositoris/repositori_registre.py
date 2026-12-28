from collections.abc import Mapping
from datetime import date

from sqlalchemy import text
from sqlalchemy.engine import Connection

SUMAR_CRIDES = text(
    """
    INSERT INTO app.registre_apis AS r (data, servei, nombre_crides)
    VALUES (:data, :servei, :crides)
    ON CONFLICT (data, servei)
    DO UPDATE SET nombre_crides = r.nombre_crides + EXCLUDED.nombre_crides
    RETURNING r.nombre_crides
    """
)


def sumar_crides(connexio: Connection, data: date, servei: str, crides: int = 1) -> int:
    parametres = {"data": data, "servei": servei, "crides": crides}
    return int(connexio.execute(SUMAR_CRIDES, parametres).scalar_one())


def registrar_crides(connexio: Connection, data: date, comptador: Mapping[str, int]) -> None:
    for servei, crides in sorted(comptador.items()):
        if crides > 0:
            sumar_crides(connexio, data, servei, crides)
