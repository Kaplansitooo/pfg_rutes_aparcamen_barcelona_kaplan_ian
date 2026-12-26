from dataclasses import dataclass, field
from datetime import datetime

from app.models.parada import Parada


@dataclass(frozen=True)
class PasTraca:
    pas: str
    dades: dict = field(default_factory=dict)


@dataclass(frozen=True)
class PlaRuta:
    parades: tuple[Parada, ...]
    arribada_desti: datetime
    temps_total_min: float
    traca: tuple[PasTraca, ...]
    seleccio_usada: str = "voraç"