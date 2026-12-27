from dataclasses import dataclass

from app.models.avis import Avis

FONT_ADRECA = "osm_adreca"
FONT_LLOC = "osm_lloc"
FONT_CARRER = "osm_carrer"
FONT_GEO_ORS = "ors"


@dataclass(frozen=True)
class LlocTrobat:
    nom: str
    latitud: float
    longitud: float
    font: str
    puntuacio: float = 0.0


@dataclass(frozen=True)
class ResultatLocalitzacio:
    lloc: LlocTrobat | None
    avisos: tuple[Avis, ...] = ()
    intents: tuple[str, ...] = ()
