from dataclasses import dataclass
from urllib.parse import quote, urlencode

from app.models.avis import Avis, enllac_partit

URL_BASE = "https://www.google.com/maps/dir/"
MAX_WAYPOINTS_MOBIL = 3
MAX_WAYPOINTS_ESCRIPTORI = 9
MAX_CARACTERS_URL = 2048
MODE_CAP = "cap"
MODE_JUNT = "junt"
MODE_SEPARAT = "separat"
MODES = (MODE_CAP, MODE_JUNT, MODE_SEPARAT)
TIPUS_RUTA = "ruta"
TIPUS_APARCAMENT = "aparcament"


@dataclass(frozen=True)
class EnllacMaps:
    tipus: str
    etiqueta: str
    url: str
    punts: int


@dataclass(frozen=True)
class ResultatEnllacos:
    enllacos: tuple[EnllacMaps, ...]
    avisos: tuple[Avis, ...] = ()


def _coordenades(punt) -> str:
    return f"{punt.latitud:.6f},{punt.longitud:.6f}"


def _url(punts: list, navegar: bool) -> str:
    origen, desti, intermedis = punts[0], punts[-1], punts[1:-1]
    parametres = {"api": "1"}
    if origen is not None:
        parametres["origin"] = _coordenades(origen)
    parametres["destination"] = _coordenades(desti)
    if intermedis:
        parametres["waypoints"] = "|".join(_coordenades(p) for p in intermedis)
    parametres["travelmode"] = "driving"
    if navegar:
        parametres["dir_action"] = "navigate"
    return URL_BASE + "?" + urlencode(parametres, quote_via=quote, safe="")


def _trams(punts: list, max_waypoints: int) -> list[list]:
    pas = max_waypoints + 1
    trams = []
    inici = 0
    while inici < len(punts) - 1:
        final = min(inici + pas, len(punts) - 1)
        trams.append(punts[inici : final + 1])
        inici = final
    return trams


def _enllacos_de_sequencia(
    punts: list, tipus: str, etiqueta: str, max_waypoints: int, navegar: bool
) -> list[EnllacMaps]:
    trams = _trams(punts, max_waypoints)
    enllacos = []
    for numero, tram in enumerate(trams, start=1):
        text = etiqueta if len(trams) == 1 else f"{etiqueta} (tramo {numero} de {len(trams)})"
        enllacos.append(EnllacMaps(tipus, text, _url(tram, navegar), len(tram)))
    return enllacos


def _sequencies(origen, parades: list, desti, circuit: list, reserva, mode: str) -> list[tuple]:
    fi_circuit = ([reserva] if reserva is not None else [])
    if mode == MODE_CAP or (not circuit and reserva is None):
        return [([origen, *parades, desti], TIPUS_RUTA, "Ruta hasta el destino")]
    if not circuit:
        return [([origen, *parades, reserva], TIPUS_RUTA, "Ruta hasta el parking de reserva")]
    if mode == MODE_JUNT:
        return [
            (
                [origen, *parades, *circuit, *fi_circuit],
                TIPUS_RUTA,
                "Ruta con circuito de aparcamiento",
            )
        ]
    primera = ([origen, *parades, circuit[0]], TIPUS_RUTA, "Ruta hasta la zona de aparcamiento")
    resta = [*circuit[1:], *fi_circuit]
    if not resta:
        return [primera]
    return [primera, ([circuit[0], *resta], TIPUS_APARCAMENT, "Ruta de aparcamiento")]

def enllacos_ruta(
    origen,
    parades: list,
    desti,
    circuit: list,
    reserva,
    mode: str = MODE_CAP,
    max_waypoints: int = MAX_WAYPOINTS_MOBIL,
    navegar: bool = True,
) -> ResultatEnllacos:
    if mode not in MODES:
        raise ValueError(f"Mode d'aparcament desconegut: {mode}")
    grups = [
        _enllacos_de_sequencia(punts, tipus, etiqueta, max_waypoints, navegar)
        for punts, tipus, etiqueta in _sequencies(origen, parades, desti, circuit, reserva, mode)
    ]
    enllacos = tuple(enllac for grup in grups for enllac in grup)
    partit = any(len(grup) > 1 for grup in grups)
    return ResultatEnllacos(enllacos, (enllac_partit(len(enllacos)),) if partit else ())