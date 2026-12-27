import json
import os
import urllib.parse
import urllib.request
from collections.abc import Callable, Mapping
from dataclasses import replace

from app.algorismes.localitzacio import (
    LLINDAR_DUBTOS,
    decidir,
    puntuar,
    separar_numero,
    tipus_via,
    tokens_significatius,
)
from app.models import avis as avisos_models
from app.models.localitzacio import FONT_GEO_ORS, LlocTrobat, ResultatLocalitzacio
from app.repositoris.repositori_llocs import CercarOsm
from app.serveis.planificador import LATITUD_BCN, LONGITUD_BCN

URL_GEOCODE_ORS = "https://api.heigit.org/photon/v1/api"
VARIABLE_ORS = "ORS_API_KEY"
TEMPS_LIMIT_S = 6.0
RESULTATS_ORS = 5
CENTRE_BCN = (41.3874, 2.1686)

EnviarGet = Callable[[str, dict, float], dict]
CercarOrs = Callable[[str], LlocTrobat | None]


class ErrorGeocodificador(Exception):
    pass


def enviar_get(url: str, capcaleres: dict, temps_limit: float) -> dict:
    peticio = urllib.request.Request(url, headers=capcaleres, method="GET")
    with urllib.request.urlopen(peticio, timeout=temps_limit) as resposta:
        return json.loads(resposta.read().decode("utf-8"))


def _dins_barcelona(latitud: float, longitud: float) -> bool:
    return (
        LATITUD_BCN[0] <= latitud <= LATITUD_BCN[1]
        and LONGITUD_BCN[0] <= longitud <= LONGITUD_BCN[1]
    )


def _url_ors(consulta: str) -> str:
    parametres = {
        "q": consulta,
        "limit": str(RESULTATS_ORS),
        "bbox": f"{LONGITUD_BCN[0]},{LATITUD_BCN[0]},{LONGITUD_BCN[1]},{LATITUD_BCN[1]}",
        "lat": str(CENTRE_BCN[0]),
        "lon": str(CENTRE_BCN[1]),
    }
    return URL_GEOCODE_ORS + "?" + urllib.parse.urlencode(parametres)


def _nom_ors(propietats: Mapping) -> str | None:
    if propietats.get("name"):
        return str(propietats["name"])
    if propietats.get("street"):
        return f"{propietats['street']} {propietats.get('housenumber', '')}".strip()
    return None


def lloc_des_de_resposta_ors(resposta: Mapping) -> LlocTrobat | None:
    try:
        for element in resposta["features"]:
            longitud, latitud = element["geometry"]["coordinates"][:2]
            nom = _nom_ors(element["properties"])
            if nom is not None and _dins_barcelona(latitud, longitud):
                return LlocTrobat(nom, float(latitud), float(longitud), FONT_GEO_ORS)
    except (KeyError, TypeError, ValueError) as error:
        raise ErrorGeocodificador("Resposta del geocodificador no vàlida.") from error
    return None


def cercador_ors(clau: str, temps_limit: float = TEMPS_LIMIT_S, enviar: EnviarGet = enviar_get) -> CercarOrs:
    def cercar(consulta: str) -> LlocTrobat | None:
        resposta = enviar(_url_ors(consulta), {"Authorization": clau}, temps_limit)
        return lloc_des_de_resposta_ors(resposta)

    return cercar


def cercador_ors_des_de_entorn(entorn: Mapping[str, str] | None = None) -> CercarOrs | None:
    clau = (entorn if entorn is not None else os.environ).get(VARIABLE_ORS)
    return cercador_ors(clau) if clau else None


def _puntuar_lloc(lloc: LlocTrobat, tokens: tuple[str, ...], tipus: str | None) -> LlocTrobat:
    nom_sense_numero, _ = separar_numero(lloc.nom)
    return replace(lloc, puntuacio=puntuar(tokens, nom_sense_numero, tipus))


def localitzar(text: str, cercar_osm: CercarOsm, cercar_ors: CercarOrs | None = None) -> ResultatLocalitzacio:
    consulta, numero = separar_numero(text)
    tokens = tokens_significatius(consulta)
    tipus = tipus_via(consulta)
    candidats = cercar_osm(tokens, numero) if tokens else []
    millor, segur = decidir([_puntuar_lloc(c, tokens, tipus) for c in candidats])
    if millor is not None and segur:
        avisos = () if millor.puntuacio >= 1.0 else (avisos_models.lloc_interpretat(millor.nom),)
        return ResultatLocalitzacio(millor, avisos)

    intents = []
    if cercar_ors is not None and tokens:
        try:
            lloc_ors = cercar_ors(text)
        except Exception as error:
            lloc_ors = None
            intents.append(f"ors: {type(error).__name__}")
        if lloc_ors is not None:
            lloc_ors = _puntuar_lloc(lloc_ors, tokens, tipus)
            if lloc_ors.puntuacio >= LLINDAR_DUBTOS:
                return ResultatLocalitzacio(
                    lloc_ors, (avisos_models.lloc_interpretat(lloc_ors.nom),), tuple(intents)
                )

    if millor is not None and millor.puntuacio >= LLINDAR_DUBTOS:
        return ResultatLocalitzacio(millor, (avisos_models.lloc_dubtos(millor.nom),), tuple(intents))
    return ResultatLocalitzacio(None, (), tuple(intents))