import re

from app.models.aparcament import Interval

DIES = {"Mo": 1, "Tu": 2, "We": 3, "Th": 4, "Fr": 5, "Sa": 6, "Su": 7}
MINUTS_DIA = 1440
PATRO_TRAM = re.compile(r"^(\d{1,2}):(\d{2})-(\d{1,2}):(\d{2})$")


def _minuts(hores: str, minuts: str) -> int | None:
    h, m = int(hores), int(minuts)
    if m > 59 or h > 24 or (h == 24 and m != 0):
        return None
    return h * 60 + m


def _llegir_dies(text: str) -> set[int] | None:
    dies = set()
    for element in text.split(","):
        if element == "PH":
            continue
        if "-" in element:
            inici, _, fi = element.partition("-")
            if inici not in DIES or fi not in DIES:
                return None
            actual = DIES[inici]
            dies.add(actual)
            while actual != DIES[fi]:
                actual = actual % 7 + 1
                dies.add(actual)
        elif element in DIES:
            dies.add(DIES[element])
        else:
            return None
    return dies


def _llegir_trams(text: str) -> list[tuple[int, int]] | None:
    trams = []
    for element in text.split(","):
        coincidencia = PATRO_TRAM.match(element)
        if not coincidencia:
            return None
        inici = _minuts(coincidencia.group(1), coincidencia.group(2))
        fi = _minuts(coincidencia.group(3), coincidencia.group(4))
        if inici is None or fi is None or inici >= MINUTS_DIA or inici == fi:
            return None
        if fi == 0:
            fi = MINUTS_DIA
        elif fi < inici:
            fi += MINUTS_DIA
        trams.append((inici, fi))
    return trams


def _fusionar(trams: list[tuple[int, int]]) -> list[tuple[int, int]]:
    resultat: list[tuple[int, int]] = []
    for inici, fi in sorted(trams):
        if resultat and inici <= resultat[-1][1]:
            resultat[-1] = (resultat[-1][0], max(resultat[-1][1], fi))
        else:
            resultat.append((inici, fi))
    return resultat


def _construir(per_dia: dict[int, list[tuple[int, int]]]) -> tuple[Interval, ...] | None:
    acumulat: dict[int, list[tuple[int, int]]] = {dia: [] for dia in range(1, 8)}
    for dia, trams in per_dia.items():
        for inici, fi in trams:
            acumulat[dia].append((inici, min(fi, MINUTS_DIA)))
            if fi > MINUTS_DIA:
                acumulat[dia % 7 + 1].append((0, fi - MINUTS_DIA))
    intervals = []
    for dia in range(1, 8):
        for inici, fi in _fusionar(acumulat[dia]):
            intervals.append(Interval(dia, inici, fi))
    return tuple(intervals) if intervals else None


def llegir_horari_osm(text: str | None) -> tuple[Interval, ...] | None:
    if text is None:
        return None
    net = re.sub(r"\s*,\s*", ",", text.strip())
    if net == "24/7":
        return tuple(Interval(dia, 0, MINUTS_DIA) for dia in range(1, 8))
    per_dia: dict[int, list[tuple[int, int]]] = {}
    for regla in net.split(";"):
        regla = regla.strip()
        if not regla:
            continue
        if regla[0].isdigit():
            text_dies, resta = "Mo-Su", regla
        else:
            text_dies, separador, resta = regla.partition(" ")
            if not separador:
                return None
        dies = _llegir_dies(text_dies)
        if dies is None:
            return None
        resta = resta.strip()
        if resta.lower() in ("off", "closed"):
            trams: list[tuple[int, int]] | None = []
        else:
            trams = _llegir_trams(resta)
            if trams is None:
                return None
        for dia in dies:
            per_dia[dia] = trams
    return _construir(per_dia)