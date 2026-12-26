from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from app.models.aparcament import Interval
from app.models.avis import Avis


class FontHorari(Enum):
    REAL = "real"
    APROXIMAT = "aproximat"


@dataclass(frozen=True)
class HorariEstabliment:
    intervals: tuple[Interval, ...]
    font: FontHorari


@dataclass(frozen=True)
class Establiment:
    identificador: str
    nom: str | None
    categoria: str
    latitud: float
    longitud: float
    horari: HorariEstabliment | None
    distancia_ruta_m: float | None = None


@dataclass(frozen=True)
class Gasolinera:
    identificador: str
    nom: str | None
    latitud: float
    longitud: float
    horari: HorariEstabliment | None
    preu_95: float | None
    preu_98: float | None
    preu_gasoil: float | None
    distancia_ruta_m: float | None = None


@dataclass(frozen=True)
class Parada:
    categoria: str
    establiment: Establiment | Gasolinera
    arribada: datetime
    durada_min: int
    avisos: tuple[Avis, ...]
    alternatives: tuple[Establiment | Gasolinera, ...] = ()
