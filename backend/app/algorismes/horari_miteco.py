import re

from app.algorismes.horari_osm import MINUTS_DIA, _construir, _llegir_trams
from app.models.aparcament import Interval

DIES = {"L": 1, "M": 2, "X": 3, "J": 4, "V": 5, "S": 6, "D": 7}
PATRO_REGLA = re.compile(r"^([LMXJVSD](?:-[LMXJVSD])?(?:,[LMXJVSD](?:-[LMXJVSD])?)*)\s*:\s*(.+)$")


def _llegir_dies(text: str) -> set[int]:
    dies = set()
    for element in text.split(","):
        if "-" in element:
            inici, _, fi = element.partition("-")
            actual = DIES[inici]
            dies.add(actual)
            while actual != DIES[fi]:
                actual = actual % 7 + 1
                dies.add(actual)
        else:
            dies.add(DIES[element])
    return dies


def llegir_horari_miteco(text: str | None) -> tuple[Interval, ...] | None:
    if text is None:
        return None
    per_dia: dict[int, list[tuple[int, int]]] = {}
    for regla in text.strip().upper().split(";"):
        regla = regla.strip()
        if not regla:
            continue
        coincidencia = PATRO_REGLA.match(regla)
        if not coincidencia:
            return None
        dies = _llegir_dies(coincidencia.group(1))
        resta = coincidencia.group(2).strip()
        if resta == "24H":
            trams = [(0, MINUTS_DIA)]
        else:
            trams = _llegir_trams(re.sub(r"\s+Y\s+", ",", resta))
            if trams is None:
                return None
        for dia in dies:
            per_dia[dia] = trams
    return _construir(per_dia)