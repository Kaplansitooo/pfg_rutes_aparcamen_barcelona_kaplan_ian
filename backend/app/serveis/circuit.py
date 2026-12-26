from collections.abc import Callable
from datetime import datetime

from app.algorismes.circuit_aparcament import (
    ETAPES,
    UMBRAL_PLACES,
    construir_circuit,
    radi_metres,
)
from app.models.circuit import CandidatAparcament, CircuitAparcament, ParkingReserva

DURADA_DEFECTE_MIN = 60

ObtenirCandidats = Callable[[float, float, float], list[CandidatAparcament]]
ObtenirReserves = Callable[[float, float], list[ParkingReserva]]


def planificar_circuit(
    desti,
    entrada,
    arribada: datetime,
    obtenir_candidats: ObtenirCandidats,
    obtenir_reserves: ObtenirReserves,
    durada_min: int = DURADA_DEFECTE_MIN,
    visitats: frozenset[str] = frozenset(),
    etapes: tuple[tuple[int, int], ...] = ETAPES,
    umbral_places: int = UMBRAL_PLACES,
    amb_reserva: bool = True,
) -> CircuitAparcament:
    radi_max_m = radi_metres(max(radi for radi, _ in etapes))
    candidats = obtenir_candidats(desti.latitud, desti.longitud, radi_max_m)
    reserves = obtenir_reserves(desti.latitud, desti.longitud) if amb_reserva else []
    return construir_circuit(
        entrada,
        arribada,
        durada_min,
        candidats,
        reserves,
        visitats,
        etapes,
        umbral_places,
        amb_reserva,
    )