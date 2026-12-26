from dataclasses import dataclass

FONT_ORS = "ors"
FONT_GOOGLE = "google"
FONT_RECTA = "recta"


@dataclass(frozen=True)
class RutaGuia:
    punts: tuple[tuple[float, float], ...]
    font: str
    intents: tuple[str, ...] = ()
