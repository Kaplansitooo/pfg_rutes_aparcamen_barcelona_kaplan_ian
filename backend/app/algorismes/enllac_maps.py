from urllib.parse import urlencode

from app.models.geografia import Punt

URL_BASE = "https://www.google.com/maps/dir/?"
MAXIM_INTERMEDIES = 3 #limit movil
MAXIM_INTERMEDIES_TOTAL = 7 #limit total (tambe pc)
MAXIM_CARACTERS = 2048


def _text_punt(punt: Punt) -> str:
    return f"{punt.latitud},{punt.longitud}"


def construir_enllac(punts: list[Punt]) -> str:
    if len(punts) < 2:
        raise ValueError("Cal tenir almenys dos punts per construir un enllaç.")
    intermedies = punts[1:-1]
    if len(intermedies) > MAXIM_INTERMEDIES:
        raise ValueError(f"Un enllaç admet com a màxim {MAXIM_INTERMEDIES} punts intermedis.")
    parametres = {
        "api": 1,
        "origin": _text_punt(punts[0]),
        "destination": _text_punt(punts[-1]),
        "travelmode": "driving",
    }
    if intermedies:
        parametres["waypoints"] = "|".join(_text_punt(p) for p in intermedies)
    enllac = URL_BASE + urlencode(parametres)
    if len(enllac) > MAXIM_CARACTERS:
        raise ValueError(f"L'enllaç generat supera els {MAXIM_CARACTERS} caràcters.")
    return enllac


def dividir_en_trams(punts: list[Punt], durades_min: list[int]) -> list[list[Punt]]:
    if len(punts) < 2:
        raise ValueError("Cal tenir almenys dos punts per dividir en trams.")
    n = len(punts) - 2
    if len(durades_min) != n:
        raise ValueError("Cal una durada per cada parada intermèdia.")
    if n > MAXIM_INTERMEDIES_TOTAL:
        raise ValueError(f"No es poden tenir més de {MAXIM_INTERMEDIES_TOTAL} punts intermedis.")
    if n <= MAXIM_INTERMEDIES:
        return [punts]
    posicions_valides = range(max(n - MAXIM_INTERMEDIES, 2), min(MAXIM_INTERMEDIES + 1, n - 1) + 1)
    posicio = max(posicions_valides, key=lambda k: durades_min[k - 1])
    return [punts[: posicio + 1], punts[posicio:]]


def generar_enllacos(punts: list[Punt], durades_min: list[int]) -> list[str]:
    return [construir_enllac(tram) for tram in dividir_en_trams(punts, durades_min)]