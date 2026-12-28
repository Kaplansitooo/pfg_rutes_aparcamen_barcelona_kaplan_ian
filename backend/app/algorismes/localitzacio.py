import re
import unicodedata

from app.algorismes.distancia_temps import distancia_recta_km
from app.models.localitzacio import LlocTrobat

LLINDAR_CONFIANCA = 0.7
LLINDAR_DUBTOS = 0.4
MARGE_EMPAT = 0.1
DISTANCIA_MATEIX_LLOC_M = 150.0
PES_ALTRE_TIPUS = 0.5
PES_SENSE_TIPUS = 0.3
ARTICLES = frozenset({"la", "el", "les", "els", "los", "las", "l"})
CLAUS_ESTACIO = frozenset({"estacio", "estacion", "metro", "renfe", "rodalies", "cercanias", "fgc"})
MOTS_ESTACIO = CLAUS_ESTACIO | {"tren", "trens", "trenes", "parada", "barcelona"}
CONNECTORS = ARTICLES | {"de", "del", "d", "a", "en"}
TIPUS_VIA = {
    "carrer": "carrer", "calle": "carrer", "c": "carrer", "carrero": "carrer",
    "avinguda": "avinguda", "avenida": "avinguda", "av": "avinguda", "avda": "avinguda",
    "passeig": "passeig", "paseo": "passeig", "pg": "passeig",
    "placa": "placa", "plaza": "placa", "pl": "placa",
    "ronda": "ronda", "via": "via", "travessera": "travessera",
    "cami": "cami", "camino": "cami",
    "carretera": "carretera", "ctra": "carretera",
}
PARAULES_BUIDES = frozenset(
    {
        "de", "del", "la", "el", "les", "els", "los", "las", "l", "d", "en", "a", "al",
        "carrer", "calle", "c", "carrero", "avinguda", "avenida", "av", "avda",
        "passeig", "paseo", "pg", "placa", "plaza", "pl", "ronda", "via", "travessera",
        "traves", "camino", "cami", "carretera", "ctra",
    }
)
PATRO_NUMERO = re.compile(r"[,\s]+(?:n[ºo°]\.?\s*)?(\d{1,4})\s*[A-Za-z]?\s*$")

#netejar prompt usuari
def normalitzar(text: str) -> str:
    sense_accents = "".join(
        c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)
    )
    netejat = re.sub(r"[^a-z0-9]+", " ", sense_accents.lower())
    return netejat.strip()


def tokens_significatius(text: str) -> tuple[str, ...]:
    return tuple(t for t in normalitzar(text).split() if t not in PARAULES_BUIDES)


def tipus_via(text: str) -> str | None:
    paraules = [p for p in normalitzar(text).split() if p not in ARTICLES]
    return TIPUS_VIA.get(paraules[0]) if paraules else None

def es_estacio(text: str) -> bool:
    return not CLAUS_ESTACIO.isdisjoint(normalitzar(text).split())


def sense_mots_estacio(text: str) -> str:
    paraules = [p for p in normalitzar(text).split() if p not in MOTS_ESTACIO]
    while paraules and paraules[0] in CONNECTORS:
        paraules.pop(0)
    return " ".join(paraules)

def separar_numero(text: str) -> tuple[str, str | None]:
    coincidencia = PATRO_NUMERO.search(text.strip())
    if coincidencia is None:
        return text.strip(), None
    return text.strip()[: coincidencia.start()].strip(), coincidencia.group(1)

#puntuacio de fiabilitat de accuraci de localitzacio (llindar 0.7)
def puntuar(
    tokens_consulta: tuple[str, ...], nom_candidat: str, tipus_consulta: str | None = None
) -> float:
    consulta = set(tokens_consulta)
    candidat = set(tokens_significatius(nom_candidat))
    if not consulta or not candidat:
        return 0.0
    semblanca = len(consulta & candidat) / len(consulta | candidat)
    tipus_candidat = tipus_via(nom_candidat)
    if tipus_consulta is None or tipus_candidat == tipus_consulta:
        return semblanca
    return semblanca * (PES_SENSE_TIPUS if tipus_candidat is None else PES_ALTRE_TIPUS)


def _mateix_lloc(a: LlocTrobat, b: LlocTrobat) -> bool:
    return distancia_recta_km(a, b) * 1000 <= DISTANCIA_MATEIX_LLOC_M


def decidir(candidats: list[LlocTrobat]) -> tuple[LlocTrobat | None, bool]:
    if not candidats:
        return None, False
    ordenats = sorted(candidats, key=lambda c: -c.puntuacio)#millor puntuacio primer
    millor = ordenats[0]
    if millor.puntuacio < LLINDAR_CONFIANCA:
        return millor, False
    rivals = [
        c
        for c in ordenats[1:]
        if millor.puntuacio - c.puntuacio < MARGE_EMPAT and not _mateix_lloc(millor, c)
    ]#llista per comprensio
    return millor, not rivals