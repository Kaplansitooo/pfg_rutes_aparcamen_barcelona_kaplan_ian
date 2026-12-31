from datetime import datetime, timedelta
from typing import NamedTuple

from app.algorismes.cost_aparcament import avaluar_aparcament
from app.algorismes.distancia_temps import temps_minuts
from app.algorismes.obertura import esta_obert
from app.models import avis as avisos_models
from app.models.aparcament import EstatAparcament
from app.models.avis import Avis
from app.models.circuit import (
    CandidatAparcament,
    CircuitAparcament,
    ParadaCircuit,
    ParkingReserva,
    ReservaTriada,
)

VELOCITAT_PEU_M_MIN = 5000 / 60
FACTOR_PEU = 1.3
ETAPES = ((5, 10), (10, 10), (10, 15)) #temps a peu i temps de ruta
UMBRAL_PLACES = 36
AVANC_GRATIS_MIN = 2.0
MAX_PARADES_CIRCUIT = 6
MARGE_SIMILAR_MIN = 2.0
GRUP_PER_ESTAT = {
    EstatAparcament.GRATUIT: 0,
    EstatAparcament.PAGAMENT: 1,
    EstatAparcament.DESCONEGUT: 2,
}


class Avaluat(NamedTuple):
    candidat: CandidatAparcament
    estat: EstatAparcament
    cost_euros: float | None
    minuts_a_peu: float
    avisos: tuple[Avis, ...]


def minuts_a_peu(distancia_m: float) -> float:
    return distancia_m * FACTOR_PEU / VELOCITAT_PEU_M_MIN


def radi_metres(minuts: int) -> float:
    return minuts * VELOCITAT_PEU_M_MIN / FACTOR_PEU

#avalua candidats i assigna els avisos pertinents
def _avaluar(candidat: CandidatAparcament, arribada: datetime, durada_min: int) -> Avaluat | None:
    final = avaluar_aparcament(candidat.zona, arribada, durada_min)
    if final.estat == EstatAparcament.NO_DISPONIBLE:
        return None
    inici = avaluar_aparcament(candidat.zona, arribada, 1)
    avisos = []
    if inici.estat not in (final.estat, EstatAparcament.NO_DISPONIBLE):
        avisos.append(
            avisos_models.canvi_estat("Durante tu estancia la zona cambia de estado: revisa el coste.")
        )
    if final.avis:
        avisos.append(avisos_models.avis_tarifa(final.avis))
    if final.comprovar_senyal:
        avisos.append(avisos_models.COMPROVAR_SENYAL)
    if candidat.sospitos:
        avisos.append(avisos_models.TRAM_SOSPITOS)
    return Avaluat(
        candidat,
        final.estat,
        final.cost_euros,
        minuts_a_peu(candidat.distancia_desti_m),
        tuple(avisos),
    )


def _clau_preferencia(avaluat: Avaluat, visitats: frozenset[str]) -> tuple:
    return (
        GRUP_PER_ESTAT[avaluat.estat],
        avaluat.candidat.identificador in visitats,
        avaluat.candidat.sospitos,
        avaluat.cost_euros or 0.0,
        avaluat.candidat.distancia_desti_m,
        avaluat.candidat.identificador,
    )


def _ordenar(entrada, avaluats: list[Avaluat]) -> list[Avaluat]:
    pendents = list(avaluats)
    posicio = entrada
    ordre = []
    while pendents:
        seguent = min(
            pendents,
            key=lambda a: (#ordenacio amb ponderacio
                temps_minuts(posicio, a.candidat)
                - (AVANC_GRATIS_MIN if a.estat == EstatAparcament.GRATUIT else 0.0),
                a.candidat.identificador,
            ),
        )
        pendents.remove(seguent)
        ordre.append(seguent)
        posicio = seguent.candidat
    return ordre


def _durada_circuit(ordre: list[Avaluat]) -> float:
    return sum(temps_minuts(a.candidat, b.candidat) for a, b in zip(ordre, ordre[1:]))

#ordena circuit parkings segons entrada a radi de desti
def _circuit_etapa(
    entrada, avaluats: list[Avaluat], radi_min: int, limit_min: int, visitats: frozenset[str]
) -> list[Avaluat]:
    elegibles = sorted(
        (a for a in avaluats if a.minuts_a_peu <= radi_min),
        key=lambda a: _clau_preferencia(a, visitats),
    )
    triats: list[Avaluat] = []
    for avaluat in elegibles:
        if len(triats) >= MAX_PARADES_CIRCUIT:
            break
        prova = _ordenar(entrada, triats + [avaluat])
        if _durada_circuit(prova) <= limit_min:
            triats = prova
    return triats


def _estat_horari(reserva: ParkingReserva, arribada: datetime, durada_min: int) -> str:
    if reserva.horari is None:
        return "desconegut"
    sortida = arribada + timedelta(minutes=durada_min)
    if esta_obert(reserva.horari, arribada) and esta_obert(reserva.horari, sortida):
        return "obert"
    return "tancat"


def triar_reserva(
    reserves: list[ParkingReserva], arribada: datetime, durada_min: int
) -> ReservaTriada | None:
    estats = [(r, _estat_horari(r, arribada, durada_min)) for r in reserves]
    elegibles = [(r, e) for r, e in estats if e == "obert"] or [
        (r, e) for r, e in estats if e == "desconegut"
    ]
    if not elegibles:
        return None
    elegibles.sort(key=lambda parella: parella[0].distancia_desti_m)
    primera = minuts_a_peu(elegibles[0][0].distancia_desti_m)
    similars = [
        (r, e)
        for r, e in elegibles
        if minuts_a_peu(r.distancia_desti_m) - primera < MARGE_SIMILAR_MIN
    ]
    triada, estat = min(
        similars, key=lambda parella: (parella[0].gratuit is not True, parella[0].distancia_desti_m)
    )
    avisos = []
    if estat == "desconegut":
        avisos.append(avisos_models.RESERVA_HORARI_NO_CONFIRMAT)
    if triada.gratuit is not True:
        avisos.append(avisos_models.TARIFA_DESCONEGUDA)
    return ReservaTriada(
        triada.identificador,
        triada.nom,
        triada.latitud,
        triada.longitud,
        minuts_a_peu(triada.distancia_desti_m),
        triada.gratuit,
        tuple(avisos),
    )


def _parada(avaluat: Avaluat) -> ParadaCircuit:
    c = avaluat.candidat
    return ParadaCircuit(
        c.identificador,
        c.tipus,
        c.latitud,
        c.longitud,
        c.places,
        avaluat.estat,
        avaluat.cost_euros,
        avaluat.minuts_a_peu,
        avaluat.avisos,
        c.adreca,
        c.linia,
    )


def construir_circuit(
    entrada,
    arribada: datetime,
    durada_min: int,
    candidats: list[CandidatAparcament],
    reserves: list[ParkingReserva],
    visitats: frozenset[str] = frozenset(),
    etapes: tuple[tuple[int, int], ...] = ETAPES,
    umbral_places: int = UMBRAL_PLACES,
    amb_reserva: bool = True,
) -> CircuitAparcament:
    avaluats = [
        a
        for c in candidats
        for a in [_avaluar(c, arribada, durada_min)]
        if a is not None
    ]
    radi_base, limit_base = etapes[0]
    triats: list[Avaluat] = []
    radi, limit = radi_base, limit_base
    for radi, limit in etapes:
        triats = _circuit_etapa(entrada, avaluats, radi, limit, visitats)
        if sum(a.candidat.places for a in triats) >= umbral_places:
            break
    capacitat = sum(a.candidat.places for a in triats)
    avisos = []
    if any(a.minuts_a_peu > radi_base for a in triats):
        avisos.append(avisos_models.radi_ampliat(radi))
    if _durada_circuit(triats) > limit_base:
        avisos.append(avisos_models.temps_ampliat(limit))
    if not triats:
        avisos.append(avisos_models.SENSE_APARCAMENT)
    elif capacitat < umbral_places:
        avisos.append(avisos_models.POQUES_OPCIONS)
    reserva = triar_reserva(reserves, arribada, durada_min) if amb_reserva else None
    if amb_reserva and reserva is None:
        avisos.append(avisos_models.SENSE_RESERVA)
    return CircuitAparcament(
        tuple(_parada(a) for a in triats),
        reserva,
        radi,
        limit,
        round(_durada_circuit(triats), 2),
        capacitat,
        tuple(avisos),
    )