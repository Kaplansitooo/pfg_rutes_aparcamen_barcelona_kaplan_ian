import logging
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field, SecretStr
from sqlalchemy.engine import Connection
from sqlalchemy.exc import SQLAlchemyError

from app.connexio import ErrorConfiguracio, obtenir_motor
from app.repositoris.repositori_registre import sumar_crides
from app.repositoris.repositori_usuaris import RepositoriUsuaris, Usuari
from app.serveis.comptes import (
    MASSA_REGISTRES,
    MAX_CONTRASENYA,
    MAX_CORREU,
    ErrorCompte,
    LimitIntents,
    eliminar_compte,
    iniciar_sessio,
    registrar,
    usuari_de_la_sessio,
)
from app.serveis.interpret import ara_a_barcelona
from app.serveis.seguretat import clau_des_de_entorn, crear_testimoni, llegir_testimoni

LIMIT_REGISTRES_DIA = 100
SERVEI_REGISTRES = "registres_compte"

registre = logging.getLogger(__name__)
router = APIRouter()
limit_intents = LimitIntents()
Testimoni = Annotated[HTTPAuthorizationCredentials | None, Depends(HTTPBearer(auto_error=False))]


class Credencials(BaseModel):
    correu: str = Field(max_length=MAX_CORREU)
    contrasenya: SecretStr = Field(max_length=MAX_CONTRASENYA)


class Confirmacio(BaseModel):
    contrasenya: SecretStr = Field(max_length=MAX_CONTRASENYA)


@contextmanager
def transaccio() -> Iterator[Connection]:
    try:
        with obtenir_motor().begin() as connexio:
            yield connexio
    except ErrorCompte as error:
        raise HTTPException(error.estat_http, error.text) from None
    except (SQLAlchemyError, ErrorConfiguracio) as error:
        registre.error("Error en els comptes: %s", type(error).__name__)
        raise HTTPException(503, "El servicio no está disponible ahora mismo. Inténtalo en unos minutos.") from None


def usuari_autenticat(connexio: Connection, testimoni: HTTPAuthorizationCredentials | None) -> Usuari:
    clau = clau_des_de_entorn()
    id_usuari = llegir_testimoni(testimoni.credentials, clau) if testimoni else None
    return usuari_de_la_sessio(RepositoriUsuaris(connexio), id_usuari)


def _sessio_json(usuari: Usuari, clau: str) -> dict:
    return {"testimoni": crear_testimoni(usuari.id_usuari, clau), "correu": usuari.correu}


@router.post("/registre", status_code=201)
def crear_compte(entrada: Credencials) -> dict:
    with transaccio() as connexio:
        clau = clau_des_de_entorn()
        usuari = registrar(RepositoriUsuaris(connexio), entrada.correu, entrada.contrasenya.get_secret_value())
        if sumar_crides(connexio, ara_a_barcelona().date(), SERVEI_REGISTRES) > LIMIT_REGISTRES_DIA:
            raise ErrorCompte(*MASSA_REGISTRES)
        return _sessio_json(usuari, clau)


@router.post("/sessio")
def entrar(entrada: Credencials) -> dict:
    with transaccio() as connexio:
        clau = clau_des_de_entorn()
        usuari = iniciar_sessio(
            RepositoriUsuaris(connexio), limit_intents, entrada.correu, entrada.contrasenya.get_secret_value()
        )
        return _sessio_json(usuari, clau)


@router.get("/compte")
def veure_compte(testimoni: Testimoni) -> dict:
    with transaccio() as connexio:
        return {"correu": usuari_autenticat(connexio, testimoni).correu}


@router.post("/compte/eliminar", status_code=204)
def esborrar_compte(entrada: Confirmacio, testimoni: Testimoni) -> None:
    with transaccio() as connexio:
        usuari = usuari_autenticat(connexio, testimoni)
        eliminar_compte(
            RepositoriUsuaris(connexio), limit_intents, usuari, entrada.contrasenya.get_secret_value()
        )
