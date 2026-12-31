import json
import logging
import os
import urllib.request
from collections.abc import Callable, Mapping, Sequence

from app.algorismes.distancia_temps import distancia_recta_km
from app.models.ruta_guia import FONT_GOOGLE, FONT_ORS, FONT_RECTA, RutaGuia, Tracat


TEMPS_LIMIT_S = 3.0
DISTANCIA_MINIMA_GUIA_KM = 0.3
URL_ORS = "https://api.heigit.org/openrouteservice/v2/directions/driving-car/geojson"
URL_GOOGLE = "https://routes.googleapis.com/directions/v2:computeRoutes"
VARIABLE_ORS = "ORS_API_KEY"
VARIABLE_GOOGLE = "GOOGLE_ROUTES_API_KEY"

Punt = tuple[float, float]
Enviar = Callable[[str, dict, dict, float], dict]
Proveidor = Callable[[Punt, Punt], RutaGuia]
Dibuixar = Callable[[Sequence[Punt]], Tracat]
registre = logging.getLogger(__name__)


class ErrorProveidor(Exception):
    pass


class _PuntGeo:
    def __init__(self, punt: Punt):
        self.latitud, self.longitud = punt[0], punt[1]


def enviar_json(url: str, cos: dict, capcaleres: dict, temps_limit: float) -> dict:
    peticio = urllib.request.Request(
        url,
        data=json.dumps(cos).encode("utf-8"),
        headers={"Content-Type": "application/json", **capcaleres},
        method="POST",
    )
    with urllib.request.urlopen(peticio, timeout=temps_limit) as resposta:
        return json.loads(resposta.read().decode("utf-8"))


def decodificar_polilinia(text: str) -> tuple[Punt, ...]:
    punts = []
    index = 0
    latitud = 0
    longitud = 0
    while index < len(text):
        for eix in (0, 1):
            resultat = 0
            desplacament = 0
            while True:
                valor = ord(text[index]) - 63
                index += 1
                resultat |= (valor & 0x1F) << desplacament
                desplacament += 5
                if valor < 0x20:
                    break
            canvi = ~(resultat >> 1) if resultat & 1 else resultat >> 1
            if eix == 0:
                latitud += canvi
            else:
                longitud += canvi
        punts.append((latitud / 1e5, longitud / 1e5))
    return tuple(punts)


def _punts_ors(resposta: Mapping) -> tuple[Punt, ...]:
    try:
        coordenades = resposta["features"][0]["geometry"]["coordinates"]
        return tuple((float(lat), float(lon)) for lon, lat in coordenades)
    except (KeyError, IndexError, TypeError, ValueError) as error:
        raise ErrorProveidor("Resposta d'ORS no vàlida.") from error


def _punts_google(resposta: Mapping) -> tuple[Punt, ...]:
    try:
        text = resposta["routes"][0]["polyline"]["encodedPolyline"]
        return decodificar_polilinia(text)
    except (KeyError, IndexError, TypeError, ValueError) as error:
        raise ErrorProveidor("Resposta de Google no vàlida.") from error


def _validar_punts(punts: Sequence[Punt]) -> tuple[Punt, ...]:
    if len(punts) < 2:
        raise ErrorProveidor("La ruta guia té menys de dos punts.")
    return tuple(punts)


def proveidor_ors(clau: str, temps_limit: float = TEMPS_LIMIT_S, enviar: Enviar = enviar_json) -> Proveidor:
    def obtenir(origen: Punt, desti: Punt) -> RutaGuia:
        cos = {"coordinates": [[origen[1], origen[0]], [desti[1], desti[0]]]}
        resposta = enviar(URL_ORS, cos, {"Authorization": clau}, temps_limit)
        return RutaGuia(_validar_punts(_punts_ors(resposta)), FONT_ORS)

    return obtenir


def proveidor_google(clau: str, temps_limit: float = TEMPS_LIMIT_S, enviar: Enviar = enviar_json) -> Proveidor:
    def obtenir(origen: Punt, desti: Punt) -> RutaGuia:
        cos = {
            "origin": {"location": {"latLng": {"latitude": origen[0], "longitude": origen[1]}}},
            "destination": {"location": {"latLng": {"latitude": desti[0], "longitude": desti[1]}}},
            "travelMode": "DRIVE",
            "routingPreference": "TRAFFIC_UNAWARE",
        }
        capcaleres = {
            "X-Goog-Api-Key": clau,
            "X-Goog-FieldMask": "routes.polyline.encodedPolyline",
        }
        resposta = enviar(URL_GOOGLE, cos, capcaleres, temps_limit)
        return RutaGuia(_validar_punts(_punts_google(resposta)), FONT_GOOGLE)

    return obtenir


def proveidors_des_de_entorn(entorn: Mapping[str, str] | None = None) -> list[tuple[str, Proveidor]]:
    entorn = os.environ if entorn is None else entorn
    proveidors = []
    if entorn.get(VARIABLE_ORS):
        proveidors.append((FONT_ORS, proveidor_ors(entorn[VARIABLE_ORS])))
    if entorn.get(VARIABLE_GOOGLE):
        proveidors.append((FONT_GOOGLE, proveidor_google(entorn[VARIABLE_GOOGLE])))
    return proveidors


def _descriure_error(error: Exception) -> str:
    nom = type(error).__name__
    codi = getattr(error, "code", None)
    if isinstance(codi, int):
        return f"{nom} {codi}"
    motiu = getattr(error, "reason", None)
    if isinstance(motiu, Exception):
        return f"{nom} ({type(motiu).__name__})"
    return nom


def ruta_recta(origen: Punt, desti: Punt, intents: tuple[str, ...] = ()) -> RutaGuia:
    return RutaGuia((tuple(origen), tuple(desti)), FONT_RECTA, intents)


def obtenir_ruta_guia(origen: Punt, desti: Punt, proveidors: Sequence[tuple[str, Proveidor]]) -> RutaGuia:
    if distancia_recta_km(_PuntGeo(origen), _PuntGeo(desti)) < DISTANCIA_MINIMA_GUIA_KM:
        return ruta_recta(origen, desti)
    intents = []
    for nom, proveidor in proveidors:
        try:
            return proveidor(origen, desti)
        except Exception as error:
            intents.append(f"{nom}: {_descriure_error(error)}")
    return ruta_recta(origen, desti, tuple(intents))



def dibuixant_ors(clau: str, temps_limit: float = TEMPS_LIMIT_S, enviar: Enviar = enviar_json) -> Dibuixar:
    def dibuixar(parades: Sequence[Punt]) -> Tracat:
        cos = {"coordinates": [[longitud, latitud] for latitud, longitud in parades]}
        resposta = enviar(URL_ORS, cos, {"Authorization": clau}, temps_limit)
        punts = _validar_punts(_punts_ors(resposta))
        talls = tuple(resposta["features"][0]["properties"]["way_points"])
        if len(talls) != len(parades):
            raise ErrorProveidor("El traçat d'ORS no passa per totes les parades.")
        return Tracat(punts, talls, FONT_ORS)

    return dibuixar


def dibuixant_des_de_entorn(entorn: Mapping[str, str] | None = None) -> Dibuixar | None:
    entorn = os.environ if entorn is None else entorn
    return dibuixant_ors(entorn[VARIABLE_ORS]) if entorn.get(VARIABLE_ORS) else None


def obtenir_tracat(parades: Sequence[Punt], dibuixar: Dibuixar | None) -> Tracat | None:
    if len(parades) < 2:
        return None
    if dibuixar is not None:
        try:
            return dibuixar(parades)
        except Exception as error:
            registre.warning("No s'ha pogut dibuixar el traçat: %s", _descriure_error(error))
    return Tracat(tuple(parades), tuple(range(len(parades))), FONT_RECTA)
