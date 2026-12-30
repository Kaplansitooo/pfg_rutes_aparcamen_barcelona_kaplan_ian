import os
import threading
from collections.abc import Mapping
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from app.connexio import ErrorConfiguracio

VARIABLE_CLAU = "CLAU_JWT"
MIN_LONGITUD_CLAU = 32
ALGORISME = "HS256"
DURADA_SESSIO = timedelta(days=7)

MEMORIA_KIB = 19456
ITERACIONS = 2
PARALLELISME = 1
MAX_HASH_SIMULTANIS = 4

_generador = PasswordHasher(time_cost=ITERACIONS, memory_cost=MEMORIA_KIB, parallelism=PARALLELISME)
_torn = threading.BoundedSemaphore(MAX_HASH_SIMULTANIS)
HASH_FICTICI = _generador.hash("contrasenya fictícia")


def resumir_contrasenya(contrasenya: str) -> str:
    with _torn:
        return _generador.hash(contrasenya)


def contrasenya_correcta(contrasenya: str, hash_contrasenya: str | None) -> bool:
    with _torn:
        try:
            _generador.verify(hash_contrasenya or HASH_FICTICI, contrasenya)
        except (VerificationError, InvalidHashError):
            return False
    return hash_contrasenya is not None


def clau_des_de_entorn(entorn: Mapping[str, str] | None = None) -> str:
    clau = (entorn if entorn is not None else os.environ).get(VARIABLE_CLAU, "").strip()
    if len(clau) < MIN_LONGITUD_CLAU:
        raise ErrorConfiguracio(f"Falta la variable {VARIABLE_CLAU} o és massa curta.")
    return clau


def crear_testimoni(id_usuari: str, clau: str, ara: datetime | None = None) -> str:
    emes = ara or datetime.now(timezone.utc)
    return jwt.encode({"sub": id_usuari, "iat": emes, "exp": emes + DURADA_SESSIO}, clau, algorithm=ALGORISME)


def llegir_testimoni(testimoni: str, clau: str) -> str | None:
    try:
        dades = jwt.decode(testimoni, clau, algorithms=[ALGORISME], options={"require": ["sub", "exp"]})
    except jwt.InvalidTokenError:
        return None
    return dades["sub"]
