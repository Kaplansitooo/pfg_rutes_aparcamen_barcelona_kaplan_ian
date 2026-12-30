import re
import threading
import time
from collections.abc import Callable
from typing import Protocol

from app.repositoris.repositori_usuaris import Usuari
from app.serveis.seguretat import contrasenya_correcta, resumir_contrasenya

MIN_CONTRASENYA = 15
MAX_CONTRASENYA = 128
MAX_CORREU = 254
PATRO_CORREU = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
MAX_INTENTS = 5
FINESTRA_INTENTS_S = 15 * 60


class ErrorCompte(Exception):
    def __init__(self, estat_http: int, text: str):
        super().__init__(text)
        self.estat_http = estat_http
        self.text = text


CORREU_NO_VALID = (422, "Escribe un correo válido.")
CONTRASENYA_CURTA = (422, f"La contraseña debe tener al menos {MIN_CONTRASENYA} caracteres.")
CORREU_REPETIT = (409, "Ya hay una cuenta con ese correo. Inicia sesión.")
ACCES_INCORRECTE = (401, "El correo o la contraseña no son correctos.")
MASSA_INTENTS = (429, "Demasiados intentos. Vuelve a probar dentro de 15 minutos.")
SESSIO_CADUCADA = (401, "Tu sesión ha caducado. Vuelve a iniciar sesión.")
CONTRASENYA_INCORRECTA = (403, "La contraseña no es correcta.")
MASSA_REGISTRES = (429, "Hoy no se pueden crear más cuentas. Vuelve a probar mañana.")


class Usuaris(Protocol):
    def cercar_per_correu(self, correu: str) -> Usuari | None: ...
    def cercar_per_id(self, id_usuari: str) -> Usuari | None: ...
    def crear(self, correu: str, hash_contrasenya: str) -> Usuari | None: ...
    def eliminar(self, id_usuari: str) -> None: ...


class LimitIntents:
    def __init__(
        self,
        maxim: int = MAX_INTENTS,
        finestra_s: float = FINESTRA_INTENTS_S,
        rellotge: Callable[[], float] = time.monotonic,
    ):
        self._maxim, self._finestra_s, self._rellotge = maxim, finestra_s, rellotge
        self._errors: dict[str, list[float]] = {}
        self._torn = threading.Lock()

    def _netejar(self) -> None:
        limit = self._rellotge() - self._finestra_s
        recents = {clau: [m for m in moments if m > limit] for clau, moments in self._errors.items()}
        self._errors = {clau: moments for clau, moments in recents.items() if moments}

    def bloquejat(self, clau: str) -> bool:
        with self._torn:
            self._netejar()
            return len(self._errors.get(clau, [])) >= self._maxim

    def anotar_error(self, clau: str) -> None:
        with self._torn:
            self._errors.setdefault(clau, []).append(self._rellotge())

    def oblidar(self, clau: str) -> None:
        with self._torn:
            self._errors.pop(clau, None)


def normalitzar_correu(correu: str) -> str:
    return correu.strip().lower()


def registrar(usuaris: Usuaris, correu: str, contrasenya: str) -> Usuari:
    net = normalitzar_correu(correu)
    if len(net) > MAX_CORREU or PATRO_CORREU.fullmatch(net) is None:
        raise ErrorCompte(*CORREU_NO_VALID)
    if len(contrasenya) < MIN_CONTRASENYA:
        raise ErrorCompte(*CONTRASENYA_CURTA)
    if usuaris.cercar_per_correu(net) is not None:
        raise ErrorCompte(*CORREU_REPETIT)
    usuari = usuaris.crear(net, resumir_contrasenya(contrasenya))
    if usuari is None:
        raise ErrorCompte(*CORREU_REPETIT)
    return usuari


def iniciar_sessio(usuaris: Usuaris, limit: LimitIntents, correu: str, contrasenya: str) -> Usuari:
    net = normalitzar_correu(correu)
    if limit.bloquejat(net):
        raise ErrorCompte(*MASSA_INTENTS)
    usuari = usuaris.cercar_per_correu(net)
    if not contrasenya_correcta(contrasenya, usuari.hash_contrasenya if usuari else None):
        limit.anotar_error(net)
        raise ErrorCompte(*ACCES_INCORRECTE)
    limit.oblidar(net)
    return usuari


def usuari_de_la_sessio(usuaris: Usuaris, id_usuari: str | None) -> Usuari:
    usuari = usuaris.cercar_per_id(id_usuari) if id_usuari else None
    if usuari is None:
        raise ErrorCompte(*SESSIO_CADUCADA)
    return usuari


def eliminar_compte(usuaris: Usuaris, limit: LimitIntents, usuari: Usuari, contrasenya: str) -> None:
    if limit.bloquejat(usuari.correu):
        raise ErrorCompte(*MASSA_INTENTS)
    if not contrasenya_correcta(contrasenya, usuari.hash_contrasenya):
        limit.anotar_error(usuari.correu)
        raise ErrorCompte(*CONTRASENYA_INCORRECTA)
    usuaris.eliminar(usuari.id_usuari)
