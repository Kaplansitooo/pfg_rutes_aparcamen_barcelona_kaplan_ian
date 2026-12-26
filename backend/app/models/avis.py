from dataclasses import dataclass


@dataclass(frozen=True)
class Avis:
    codi: str
    text: str
    categoria: str | None = None


HORARI_APROXIMAT = Avis("horari_aproximat", "Horario aproximado.")
HORARI_APROXIMAT_TANCAT = Avis("horari_aproximat_tancat", "Horario aproximado: puede estar cerrado.")
HORARI_NO_CONFIRMAT = Avis("horari_no_confirmat", "Horario no confirmado.")
PREU_DESCONEGUT = Avis("preu_desconegut", "No tenemos el precio de este combustible en esta gasolinera.")
GUIA_RECTA = Avis("guia_recta", "No se ha podido obtener la ruta guía; se ha usado la línea recta.")
TOT_TANCAT = Avis(
    "tot_tancat", "Ningún establecimiento está abierto a la hora prevista: cambia la hora o la parada."
)


def parada_no_trobada(categoria: str) -> Avis:
    return Avis(
        "parada_no_trobada",
        f"No se ha encontrado ninguna parada de tipo «{categoria}» cerca de la ruta.",
        categoria,
    )


def sortida_passada(arribada_real: str) -> Avis:
    return Avis(
        "sortida_passada",
        f"No da tiempo a llegar a la hora pedida: saliendo ahora llegarás a las {arribada_real}.",
    )


def arribada_aproximada(arribada_real: str) -> Avis:
    return Avis("arribada_aproximada", f"La llegada estimada es a las {arribada_real}.")