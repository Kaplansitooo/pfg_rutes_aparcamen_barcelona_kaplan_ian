from dataclasses import dataclass
from datetime import datetime

from app.models.avis import Avis
from app.models.localitzacio import LlocTrobat

COMBUSTIBLE_DEFECTE = "95"
ESTADA_DEFECTE_MIN = 60


@dataclass(frozen=True)
class LlocDemanat:
    nom_oficial: str
    text_original: str


@dataclass(frozen=True)
class ParadaDemanada:
    categoria: str
    nom: str | None = None
    durada_min: int | None = None


@dataclass(frozen=True)
class PeticioRuta:
    origen: LlocDemanat | None = None
    desti: LlocDemanat | None = None
    parades: tuple[ParadaDemanada, ...] = ()
    restriccions_ordre: tuple[tuple[int, int], ...] = ()
    arribada: datetime | None = None
    sortida: datetime | None = None
    estada_min: int = ESTADA_DEFECTE_MIN
    combustible: str = COMBUSTIBLE_DEFECTE
    amb_aparcament: bool | None = None
    amb_reserva: bool | None = None
    avisos: tuple[Avis, ...] = ()


@dataclass(frozen=True)
class ResultatInterpretacio:
    peticio: PeticioRuta | None
    origen: LlocTrobat | None = None
    desti: LlocTrobat | None = None
    falta: tuple[str, ...] = ()
    avisos: tuple[Avis, ...] = ()
    proveidor: str | None = None
    intents: tuple[str, ...] = ()
