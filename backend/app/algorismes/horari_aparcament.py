import re

from app.models.aparcament import Interval

DIES_CATALA = {
    "dilluns": 1,
    "dimarts": 2,
    "dimecres": 3,
    "dijous": 4,
    "divendres": 5,
    "dissabte": 6,
    "dissabtes": 6,
    "diumenge": 7,
    "diumenges": 7,
}
PATRO = re.compile(
    r"^de (\w+) a (\w+)(?: excepte festius)? de (\d{1,2}):(\d{2}) h a (\d{1,2}):(\d{2}) h$"
)
MINUTS_DIA = 1440


def _dies(inici: int, fi: int) -> list[int]:
    dies = [inici]
    while dies[-1] != fi:
        dies.append(dies[-1] % 7 + 1)
    return dies


def intervals_24h() -> tuple[Interval, ...]:
    return tuple(Interval(dia, 0, MINUTS_DIA) for dia in range(1, 8))


def llegir_horari_municipal(obert_24h: bool, text: str | None) -> tuple[Interval, ...] | None:
    if obert_24h:
        return intervals_24h()
    if not text:
        return None
    coincidencia = PATRO.match(text.strip().lower())
    if coincidencia is None:
        return None
    primer, ultim, h1, m1, h2, m2 = coincidencia.groups()
    if primer not in DIES_CATALA or ultim not in DIES_CATALA:
        return None
    inici = int(h1) * 60 + int(m1)
    fi = int(h2) * 60 + int(m2)
    if fi <= inici or fi > MINUTS_DIA or int(m1) > 59 or int(m2) > 59:
        return None
    return tuple(
        Interval(dia, inici, fi)
        for dia in _dies(DIES_CATALA[primer], DIES_CATALA[ultim])
    )
