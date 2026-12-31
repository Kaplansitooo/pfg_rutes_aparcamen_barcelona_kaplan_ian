from dataclasses import dataclass

from app.models.aparcament import EstatAparcament, Interval, ZonaAparcament
from app.models.avis import Avis


@dataclass(frozen=True)
class CandidatAparcament:
    identificador: str
    tipus: str
    latitud: float
    longitud: float
    places: int
    distancia_desti_m: float
    sospitos: bool
    zona: ZonaAparcament
    adreca: str | None = None
    linia: dict | None = None


@dataclass(frozen=True)
class ParkingReserva:
    identificador: str
    nom: str | None
    font: str
    latitud: float
    longitud: float
    distancia_desti_m: float
    horari: tuple[Interval, ...] | None
    gratuit: bool | None
    places: int | None = None


@dataclass(frozen=True)
class ParadaCircuit:
    identificador: str
    tipus: str
    latitud: float
    longitud: float
    places: int
    estat: EstatAparcament
    cost_euros: float | None
    minuts_a_peu: float
    avisos: tuple[Avis, ...] = ()
    adreca: str | None = None
    linia: dict | None = None


@dataclass(frozen=True)
class ReservaTriada:
    identificador: str
    nom: str | None
    latitud: float
    longitud: float
    minuts_a_peu: float
    gratuit: bool | None
    avisos: tuple[Avis, ...] = ()


@dataclass(frozen=True)
class CircuitAparcament:
    parades: tuple[ParadaCircuit, ...]
    reserva: ReservaTriada | None
    radi_a_peu_min: int
    limit_circuit_min: int
    durada_circuit_min: float
    capacitat_places: int
    avisos: tuple[Avis, ...] = ()
