from dataclasses import dataclass
from enum import Enum


class EstatAparcament(Enum):
    GRATUIT = "gratuit"
    PAGAMENT = "pagament"
    NO_DISPONIBLE = "no_disponible"
    DESCONEGUT = "desconegut"


@dataclass(frozen=True)
class Interval:
    dia: int
    inici: int
    fi: int


@dataclass(frozen=True)
class Horari:
    intervals: tuple[Interval, ...]
    inclou_festius: bool
    nomes_dins_horari: bool
    especial: bool


@dataclass(frozen=True)
class Tarifa:
    import_hora: float
    temps_maxim_hores: float
    import_maxim: float


@dataclass(frozen=True)
class ZonaAparcament:
    tipus: str
    horari: Horari | None
    tarifa: Tarifa | None


@dataclass(frozen=True)
class ResultatAparcament:
    estat: EstatAparcament
    cost_euros: float | None
    motiu: str
    comprovar_senyal: bool
    avis: str | None = None


def zona_des_de_fila(fila: dict) -> ZonaAparcament:
    horari = None
    if fila["id_horari"] is not None and fila["intervals"]:
        intervals = tuple(Interval(i["dia"], i["inici"], i["fi"]) for i in fila["intervals"])
        horari = Horari(
            intervals,
            bool(fila["inclus_festius"]),
            bool(fila["parquing_sols_dins_horari"]),
            bool(fila["especial"]),
        )
    tarifa = None
    if fila["tipus_fraccio"] == 1:
        tarifa = Tarifa(fila["import_fraccio"], fila["temps_maxim"], fila["import_maxim"])
    return ZonaAparcament(fila["tipus"], horari, tarifa)