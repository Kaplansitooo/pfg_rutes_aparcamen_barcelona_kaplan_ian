from datetime import date, datetime, time, timedelta

from app.algorismes.calendari import es_festiu
from app.models.aparcament import (
    EstatAparcament,
    Horari,
    ResultatAparcament,
    ZonaAparcament,
)

DIUMENGE = 7

TIPUS_NO_DISPONIBLES = {
    "BUS": "Zona reservada a autobusos.",
    "VR": "Zona exclusiva per a residents.",
}


def _dia_regulat(dia: date, horari: Horari) -> int | None:
    if es_festiu(dia):
        return DIUMENGE if horari.inclou_festius else None
    return dia.isoweekday()


def _minuts_dins_horari(horari: Horari, arribada: datetime, durada_min: int) -> int:
    fi_estada = arribada + timedelta(minutes=durada_min)
    total = 0
    dia = arribada.date()
    while datetime.combine(dia, time.min) < fi_estada:
        inici_dia = datetime.combine(dia, time.min)
        clau = _dia_regulat(dia, horari)
        for interval in horari.intervals:
            if interval.dia == clau:
                inici = max(arribada, inici_dia + timedelta(minutes=interval.inici))
                fi = min(fi_estada, inici_dia + timedelta(minutes=interval.fi))
                if fi > inici:
                    total += int((fi - inici).total_seconds() // 60)
        dia += timedelta(days=1)
    return total


def _avaluar_dum(horari: Horari, dins: int) -> ResultatAparcament:
    if horari.nomes_dins_horari:
        return ResultatAparcament(
            EstatAparcament.NO_DISPONIBLE,
            None,
            "Zona de càrrega i descàrrega on només es pot aparcar dins de l'horari de reserva.",
            False,
        )
    if dins > 0:
        return ResultatAparcament(
            EstatAparcament.NO_DISPONIBLE,
            None,
            "L'estada coincideix amb l'horari de reserva de càrrega i descàrrega.",
            False,
        )
    return ResultatAparcament(
        EstatAparcament.GRATUIT,
        0.0,
        "Fora de l'horari de reserva de càrrega i descàrrega.",
        True,
    )


def _avaluar_pagament(zona: ZonaAparcament, dins: int, durada_min: int) -> ResultatAparcament:
    horari = zona.horari
    if horari.nomes_dins_horari and dins < durada_min:
        return ResultatAparcament(
            EstatAparcament.NO_DISPONIBLE,
            None,
            "Només es pot aparcar dins de l'horari de la zona.",
            False,
        )
    if dins == 0:
        return ResultatAparcament(
            EstatAparcament.GRATUIT,
            0.0,
            "Fora de l'horari de regulació.",
            False,
        )
    if zona.tarifa is None:
        return ResultatAparcament(
            EstatAparcament.DESCONEGUT,
            None,
            "No hi ha tarifa disponible per a aquesta zona.",
            False,
        )
    tarifa = zona.tarifa
    maxim_min = tarifa.temps_maxim_hores * 60
    if maxim_min > 0 and dins > maxim_min:
        trams_complets = int(dins // maxim_min)
        resta = dins - trams_complets * maxim_min
        cost_tram = min(tarifa.import_hora * maxim_min / 60, tarifa.import_maxim)
        cost = trams_complets * cost_tram
        if resta > 0:
            cost += min(tarifa.import_hora * resta / 60, tarifa.import_maxim)
        avis = (
            f"L'estada supera el temps màxim de {tarifa.temps_maxim_hores:g} h per tiquet: "
            f"cal canviar el cotxe de lloc i tornar a pagar cada {tarifa.temps_maxim_hores:g} h."
        )
        return ResultatAparcament(
            EstatAparcament.PAGAMENT,
            round(cost, 2),
            "Estada dins de l'horari de pagament amb canvis de lloc.",
            False,
            avis,
        )
    cost = min(tarifa.import_hora * dins / 60, tarifa.import_maxim)
    return ResultatAparcament(
        EstatAparcament.PAGAMENT,
        round(cost, 2),
        "Estada dins de l'horari de pagament.",
        False,
    )


def avaluar_aparcament(zona: ZonaAparcament, arribada: datetime, durada_min: int) -> ResultatAparcament:
    if durada_min <= 0:
        raise ValueError("La durada de l'estada ha de ser positiva.")
    if zona.tipus in TIPUS_NO_DISPONIBLES:
        return ResultatAparcament(
            EstatAparcament.NO_DISPONIBLE,
            None,
            TIPUS_NO_DISPONIBLES[zona.tipus],
            False,
        )
    if zona.tipus not in ("VM", "AZL", "DUM"):
        return ResultatAparcament(
            EstatAparcament.DESCONEGUT,
            None,
            "Tipus de zona desconegut.",
            False,
        )
    if zona.horari is None or zona.horari.especial:
        return ResultatAparcament(
            EstatAparcament.DESCONEGUT,
            None,
            "L'horari d'aquesta zona no està disponible o depèn d'esdeveniments.",
            False,
        )
    dins = _minuts_dins_horari(zona.horari, arribada, durada_min)
    if zona.tipus == "DUM":
        return _avaluar_dum(zona.horari, dins)
    return _avaluar_pagament(zona, dins, durada_min)