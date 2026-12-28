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


def parada_no_trobada(categoria: str, nom: str | None = None) -> Avis:
    if nom:
        text = f"No hemos encontrado ningún «{nom}» cerca de la ruta."
    else:
        text = f"No se ha encontrado ninguna parada de tipo «{categoria}» cerca de la ruta."
    return Avis("parada_no_trobada", text, categoria)


def sortida_passada(arribada_real: str) -> Avis:
    return Avis(
        "sortida_passada",
        f"No da tiempo a llegar a la hora pedida: saliendo ahora llegarás a las {arribada_real}.",
    )


def arribada_aproximada(arribada_real: str) -> Avis:
    return Avis("arribada_aproximada", f"La llegada estimada es a las {arribada_real}.")


TRAM_SOSPITOS = Avis("tram_sospitos", "Datos dudosos en este tramo: comprueba la señal.")
COMPROVAR_SENYAL = Avis("comprovar_senyal", "Comprueba la señal de la zona antes de aparcar.")
SENSE_APARCAMENT = Avis(
    "sense_aparcament", "No hemos encontrado zonas de aparcamiento viables cerca del destino a esa hora."
)
POQUES_OPCIONS = Avis(
    "poques_opcions", "Hay pocas plazas en la zona a esa hora: puede costar encontrar sitio."
)
SENSE_RESERVA = Avis("sense_reserva", "No hay ningún parking de reserva cerca del destino.")
TARIFA_DESCONEGUDA = Avis("tarifa_desconeguda", "Parking de pago: no tenemos la tarifa.")
RESERVA_HORARI_NO_CONFIRMAT = Avis(
    "reserva_horari_no_confirmat", "No tenemos el horario de este parking: comprueba que esté abierto."
)


def radi_ampliat(minuts: int) -> Avis:
    return Avis("radi_ampliat", f"Hemos ampliado la búsqueda a {minuts} minutos a pie del destino.")


def temps_ampliat(minuts: int) -> Avis:
    return Avis("temps_ampliat", f"Hemos ampliado el circuito de búsqueda a {minuts} minutos.")


def canvi_estat(text: str) -> Avis:
    return Avis("canvi_estat", text)


def avis_tarifa(text: str) -> Avis:
    return Avis("avis_tarifa", text)


def enllac_partit(total: int) -> Avis:
    return Avis(
        "enllac_partit",
        f"La ruta se ha dividido en {total} enlaces porque Google Maps limita las paradas por enlace.",
    )

def lloc_interpretat(nom: str) -> Avis:
    return Avis("lloc_interpretat", f"Hemos entendido el lugar como «{nom}»: comprueba que es el que querías.")


def lloc_dubtos(nom: str) -> Avis:
    return Avis(
        "lloc_dubtos",
        f"No estamos seguros del lugar: hemos usado «{nom}», que es la coincidencia más parecida.",
    )

FALTA_DESTI = Avis("falta_desti", "No hemos entendido el destino: escribe a dónde quieres ir.")
HORA_PASSADA = Avis("hora_passada", "La hora que pides ya ha pasado: calculamos la ruta saliendo ahora.")
INTERPRET_NO_DISPONIBLE = Avis(
    "interpret_no_disponible", "Ahora mismo no podemos leer tu petición: inténtalo de nuevo en unos minutos."
)


def parada_no_admesa(text: str) -> Avis:
    return Avis(
        "parada_no_admesa",
        f"Todavía no podemos añadir «{text}» como parada: de momento solo tipos de establecimiento.",
    )


def massa_parades(maxim: int) -> Avis:
    return Avis("massa_parades", f"Solo podemos incluir {maxim} paradas: hemos dejado fuera las últimas.")


def lloc_no_trobat(text: str) -> Avis:
    return Avis(
        "lloc_no_trobat", f"No encontramos «{text}» en Barcelona: prueba con la calle y el número."
    )

FALTA_ORIGEN = Avis(
    "falta_origen", "No sabemos desde dónde sales: activa la ubicación o escribe el punto de salida."
)
ORIGEN_FORA = Avis(
    "origen_fora", "Tu ubicación está fuera de Barcelona: escribe un punto de salida dentro de la ciudad."
)