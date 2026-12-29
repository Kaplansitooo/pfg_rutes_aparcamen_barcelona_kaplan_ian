import os
from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

VARIABLE_BD = "DATABASE_URL"
PREFIX_POSTGRES = "postgresql://"
RECICLAR_S = 280


class ErrorConfiguracio(Exception):
    pass


def adreca_sqlalchemy(adreca: str | None) -> str:
    if not adreca:
        raise ErrorConfiguracio(f"Falta la variable {VARIABLE_BD}.")
    if adreca.startswith(PREFIX_POSTGRES):
        return "postgresql+psycopg2://" + adreca[len(PREFIX_POSTGRES):]
    return adreca


@lru_cache(maxsize=1)
def obtenir_motor() -> Engine:
    return create_engine(
        adreca_sqlalchemy(os.environ.get(VARIABLE_BD)), pool_pre_ping=True, pool_recycle=RECICLAR_S
    )

