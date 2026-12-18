from dataclasses import dataclass

@dataclass(frozen=True)
class Punt:
    latitud: float
    longitud: float