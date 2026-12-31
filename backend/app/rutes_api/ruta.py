import logging
from collections import Counter
from collections.abc import Callable, Sequence
from datetime import date, datetime

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.engine import Connection
from sqlalchemy.exc import SQLAlchemyError

from app.algorismes.interpretacio import ESQUEMA
from app.algorismes.planificacio_parades import CAMP_PREU, Punt
from app.connexio import ErrorConfiguracio, obtenir_motor
from app.models.avis import Avis
from app.models.circuit import CircuitAparcament
from app.models.localitzacio import LlocTrobat
from app.models.ruta_guia import Tracat
from app.repositoris.repositori_aparcaments import candidats_al_voltant, reserves_al_voltant
from app.repositoris.repositori_llocs import cercar_osm_des_de_connexio
from app.repositoris.repositori_registre import registrar_crides, sumar_crides
from app.rutes_api.comptes import Testimoni
from app.rutes_api.llocs import llocs_de_l_usuari, localitzador_amb_llocs, proveidor_amb_llocs
from app.serveis.calcul_ruta import Dependencies, ResultatRuta, calcular_ruta
from app.serveis.geocodificador import cercador_ors_des_de_entorn, localitzar
from app.serveis.interpret import MAX_CARACTERS_FRASE, ara_a_barcelona
from app.serveis.planificador import candidats_des_de_connexio
from app.serveis.proveidors_llm import proveidors_llm_des_de_entorn
from app.serveis.ruta_guia import dibuixant_des_de_entorn, proveidors_des_de_entorn

LIMIT_PETICIONS_DIA = 200
SERVEI_PETICIONS = "peticions_ruta"

registre = logging.getLogger(__name__)
router = APIRouter()


class PeticioEntrada(BaseModel):
    frase: str = Field(max_length=MAX_CARACTERS_FRASE)
    latitud: float | None = Field(default=None, ge=-90, le=90)
    longitud: float | None = Field(default=None, ge=-180, le=180)
    amb_aparcament: bool = True

#crida i compta les crides
def _comptat(servei: str, funcio: Callable, comptador: Counter) -> Callable:
    def cridar(*arguments):
        comptador[servei] += 1
        return funcio(*arguments)

    return cridar

#registre de la trucada
def _comptats(prefix: str, proveidors: Sequence[tuple[str, Callable]], comptador: Counter) -> list:
    return [(nom, _comptat(f"{prefix}_{nom}", funcio, comptador)) for nom, funcio in proveidors]

#prepara crida
def _dependencies(connexio: Connection, comptador: Counter, llocs: list[LlocTrobat]) -> Dependencies:
    cercar_osm = cercar_osm_des_de_connexio(connexio)
    cercar_ors = cercador_ors_des_de_entorn()
    if cercar_ors is not None:
        cercar_ors = _comptat("geocodificador_ors", cercar_ors, comptador)
    dibuixar = dibuixant_des_de_entorn()
    if dibuixar is not None:
        dibuixar = _comptat("tracat_ors", dibuixar, comptador)
    proveidors_llm = _comptats("llm", proveidors_llm_des_de_entorn(ESQUEMA), comptador)
    return Dependencies(
        proveidors_llm=[(nom, proveidor_amb_llocs(funcio, llocs)) for nom, funcio in proveidors_llm],
        localitzar_lloc=localitzador_amb_llocs(lambda text: localitzar(text, cercar_osm, cercar_ors), llocs),
        proveidors_guia=_comptats("ruta", proveidors_des_de_entorn(), comptador),
        candidats_parades=candidats_des_de_connexio(connexio),
        candidats_aparcament=lambda lat, lon, radi: candidats_al_voltant(connexio, lat, lon, radi),
        reserves=lambda lat, lon: reserves_al_voltant(connexio, lat, lon),
        dibuixar=dibuixar,
    )


def _hora(moment: datetime | None) -> str | None:
    return moment.isoformat(timespec="minutes") if moment is not None else None


def _avisos_json(avisos: Sequence[Avis]) -> list[dict]:
    return [{"codi": a.codi, "text": a.text, "categoria": a.categoria} for a in avisos]


def _lloc_json(lloc: LlocTrobat | None) -> dict | None:
    return {"nom": lloc.nom, "latitud": lloc.latitud, "longitud": lloc.longitud} if lloc else None

def _tracat_json(tracat: Tracat | None) -> dict | None:
    if tracat is None:
        return None
    return {
        "punts": [[round(longitud, 5), round(latitud, 5)] for latitud, longitud in tracat.punts],
        "talls": list(tracat.talls),
        "font": tracat.font,
    }


def _entes_json(resultat: ResultatRuta) -> dict | None:
    peticio = resultat.interpretacio.peticio
    if peticio is None:
        return None
    return {
        "origen": _lloc_json(resultat.interpretacio.origen),
        "desti": _lloc_json(resultat.interpretacio.desti),
        "parades": [
            {"categoria": p.categoria, "nom": p.nom, "durada_min": p.durada_min} for p in peticio.parades
        ],
        "arribada": _hora(peticio.arribada),
        "sortida": _hora(peticio.sortida),
        "estada_min": peticio.estada_min,
        "combustible": peticio.combustible,
    }


def _ruta_json(resultat: ResultatRuta) -> dict | None:
    if resultat.planificacio is None or resultat.planificacio.pla is None:
        return None
    pla = resultat.planificacio.pla
    camp_preu = CAMP_PREU[resultat.interpretacio.peticio.combustible]
    return {
        "sortida": _hora(resultat.planificacio.sortida),
        "arribada_desti": _hora(pla.arribada_desti),
        "temps_total_min": round(pla.temps_total_min),
        "tracat": _tracat_json(resultat.tracat),
        "parades": [
            {
                "categoria": parada.categoria,
                "nom": parada.establiment.nom,
                "latitud": parada.establiment.latitud,
                "longitud": parada.establiment.longitud,
                "arribada": _hora(parada.arribada),
                "durada_min": parada.durada_min,
                "preu_litre": getattr(parada.establiment, camp_preu, None),
                "avisos": _avisos_json(parada.avisos),
            }
            for parada in pla.parades
        ],
    }


def _aparcament_json(circuit: CircuitAparcament | None, tracat: Tracat | None) -> dict | None:
    if circuit is None:
        return None
    reserva = circuit.reserva
    return {
        "durada_circuit_min": round(circuit.durada_circuit_min),
        "capacitat_places": circuit.capacitat_places,
        "tracat": _tracat_json(tracat),
        "parades": [
            {
                "identificador": parada.identificador,
                "tipus": parada.tipus,
                "adreca": parada.adreca,
                "linia": parada.linia,
                "latitud": parada.latitud,
                "longitud": parada.longitud,
                "places": parada.places,
                "estat": parada.estat.value,
                "cost_euros": parada.cost_euros,
                "minuts_a_peu": round(parada.minuts_a_peu),
                "avisos": _avisos_json(parada.avisos),
            }
            for parada in circuit.parades
        ],
        "reserva": {
            "nom": reserva.nom,
            "latitud": reserva.latitud,
            "longitud": reserva.longitud,
            "minuts_a_peu": round(reserva.minuts_a_peu),
            "gratuit": reserva.gratuit,
            "avisos": _avisos_json(reserva.avisos),
        }
        if reserva
        else None,
    }


def resposta_json(resultat: ResultatRuta) -> dict:
    return {
        "estat": resultat.estat,
        "falta": list(resultat.falta),
        "avisos": _avisos_json(resultat.avisos),
        "entes": _entes_json(resultat),
        "ruta": _ruta_json(resultat),
        "aparcament": _aparcament_json(resultat.circuit, resultat.tracat_circuit),
        "enllacos": [{"tipus": e.tipus, "etiqueta": e.etiqueta, "url": e.url} for e in resultat.enllacos],
    }


def _guardar_registre(avui: date, comptador: Counter) -> None:
    try:
        with obtenir_motor().begin() as connexio:
            registrar_crides(connexio, avui, comptador)
    except SQLAlchemyError as error:
        registre.warning("No s'ha pogut guardar el registre d'API: %s", type(error).__name__)


@router.post("/ruta")
def crear_ruta(entrada: PeticioEntrada, testimoni: Testimoni) -> dict:
    llocs = llocs_de_l_usuari(testimoni)
    ara = ara_a_barcelona()
    comptador: Counter = Counter()
    ubicacio = None
    if entrada.latitud is not None and entrada.longitud is not None:
        ubicacio = Punt(entrada.latitud, entrada.longitud)
    try:
        motor = obtenir_motor()
        with motor.begin() as connexio:
            peticions = sumar_crides(connexio, ara.date(), SERVEI_PETICIONS)
        if peticions > LIMIT_PETICIONS_DIA:
            raise HTTPException(429, "Hemos llegado al límite de rutas de hoy. Vuelve a probar mañana.")
        with motor.connect() as connexio:
            resultat = calcular_ruta(
                entrada.frase, ubicacio, ara, _dependencies(connexio, comptador, llocs), entrada.amb_aparcament
            )
    except (SQLAlchemyError, ErrorConfiguracio) as error:
        registre.error("Error de base de dades: %s", type(error).__name__)
        raise HTTPException(503, "El servicio no está disponible ahora mismo. Inténtalo en unos minutos.") from None
    finally:
        if comptador:
            _guardar_registre(ara.date(), comptador)
    return resposta_json(resultat)
