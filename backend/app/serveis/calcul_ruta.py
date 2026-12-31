from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime

from app.algorismes.enllacos_maps import MODE_CAP, MODE_SEPARAT, EnllacMaps, enllacos_ruta
from app.algorismes.planificacio_parades import Punt
from app.models import avis as avisos_models
from app.models.avis import Avis
from app.models.circuit import CircuitAparcament
from app.models.peticio import PeticioRuta, ResultatInterpretacio
from app.models.ruta_guia import Tracat
from app.serveis.circuit import ObtenirCandidats as ObtenirCandidatsAparcament
from app.serveis.circuit import ObtenirReserves, planificar_circuit
from app.serveis.interpret import LocalitzarLloc, interpretar
from app.serveis.planificador import (
    LATITUD_BCN,
    LONGITUD_BCN,
    ObtenirCandidats,
    ResultatPlanificacio,
    planificar_parades,
)
from app.serveis.proveidors_llm import ProveidorLlm
from app.serveis.ruta_guia import Dibuixar, Proveidor, obtenir_tracat

ESTAT_OK = "ok"
ESTAT_FALTA = "falta_informacio"
ESTAT_SENSE_RUTA = "sense_ruta"
ESTAT_NO_DISPONIBLE = "no_disponible"


@dataclass(frozen=True)
class Dependencies:
    proveidors_llm: Sequence[tuple[str, ProveidorLlm]]
    localitzar_lloc: LocalitzarLloc
    proveidors_guia: Sequence[tuple[str, Proveidor]]
    candidats_parades: ObtenirCandidats
    candidats_aparcament: ObtenirCandidatsAparcament
    reserves: ObtenirReserves
    dibuixar: Dibuixar | None = None


@dataclass(frozen=True)
class ResultatRuta:
    estat: str
    interpretacio: ResultatInterpretacio
    falta: tuple[str, ...] = ()
    avisos: tuple[Avis, ...] = ()
    planificacio: ResultatPlanificacio | None = None
    circuit: CircuitAparcament | None = None
    enllacos: tuple[EnllacMaps, ...] = ()
    tracat: Tracat | None = None
    tracat_circuit: Tracat | None = None


def _dins_barcelona(punt: Punt) -> bool:
    return (
        LATITUD_BCN[0] <= punt.latitud <= LATITUD_BCN[1]
        and LONGITUD_BCN[0] <= punt.longitud <= LONGITUD_BCN[1]
    )


def _punt_de_sortida(
    interpretacio: ResultatInterpretacio, ubicacio: Punt | None
) -> tuple[Punt | None, Avis | None]:
    if interpretacio.origen is not None:
        return Punt(interpretacio.origen.latitud, interpretacio.origen.longitud), None
    if interpretacio.peticio.origen is not None:
        return None, None
    if ubicacio is None:
        return None, avisos_models.FALTA_ORIGEN
    if not _dins_barcelona(ubicacio):
        return None, avisos_models.ORIGEN_FORA
    return ubicacio, None

def _tracat(punts: Sequence, dependencies: Dependencies) -> Tracat | None:
    return obtenir_tracat([(punt.latitud, punt.longitud) for punt in punts], dependencies.dibuixar)


def _planificar(
    peticio: PeticioRuta, origen: Punt, desti: Punt, ara: datetime, dependencies: Dependencies
) -> ResultatPlanificacio:
    return planificar_parades(
        origen,
        desti,
        peticio.sortida,
        [parada.categoria for parada in peticio.parades],
        dependencies.candidats_parades,
        proveidors=dependencies.proveidors_guia,
        restriccions_ordre=peticio.restriccions_ordre,
        combustible=peticio.combustible,
        durades=[parada.durada_min for parada in peticio.parades],
        arribada=peticio.arribada,
        ara=ara,
        noms=[parada.nom for parada in peticio.parades],
    )


def calcular_ruta(
    frase: str,
    ubicacio: Punt | None,
    ara: datetime,
    dependencies: Dependencies,
    amb_aparcament: bool = True,
) -> ResultatRuta:
    interpretacio = interpretar(frase, ara, dependencies.proveidors_llm, dependencies.localitzar_lloc)
    avisos = list(interpretacio.avisos)
    falta = list(interpretacio.falta)
    peticio = interpretacio.peticio
    if peticio is None:
        estat = ESTAT_FALTA if falta else ESTAT_NO_DISPONIBLE
        return ResultatRuta(estat, interpretacio, tuple(falta), tuple(avisos))

    origen, avis_origen = _punt_de_sortida(interpretacio, ubicacio)
    if avis_origen is not None:
        falta.append("origen")
        avisos.append(avis_origen)
    if falta:
        return ResultatRuta(ESTAT_FALTA, interpretacio, tuple(falta), tuple(avisos))

    desti = Punt(interpretacio.desti.latitud, interpretacio.desti.longitud)
    planificacio = _planificar(peticio, origen, desti, ara, dependencies)
    avisos.extend(planificacio.avisos)
    pla = planificacio.pla
    if pla is None:
        return ResultatRuta(ESTAT_SENSE_RUTA, interpretacio, (), tuple(avisos), planificacio)

    llocs = [parada.establiment for parada in pla.parades]
    vol_aparcament = amb_aparcament if peticio.amb_aparcament is None else peticio.amb_aparcament
    circuit = None
    if vol_aparcament:
        circuit = planificar_circuit(
            desti,
            llocs[-1] if llocs else origen,
            pla.arribada_desti,
            dependencies.candidats_aparcament,
            dependencies.reserves,
            peticio.estada_min,
            amb_reserva=peticio.amb_reserva is not False,
        )
        avisos.extend(circuit.avisos)

    resultat_enllacos = enllacos_ruta(
        origen if peticio.origen is not None else None,
        llocs,
        desti,
        list(circuit.parades) if circuit else [],
        circuit.reserva if circuit else None,
        MODE_SEPARAT if circuit else MODE_CAP,
        navegar=False
    )
    avisos.extend(resultat_enllacos.avisos)
    return ResultatRuta(
        ESTAT_OK,
        interpretacio,
        (),
        tuple(dict.fromkeys(avisos)),
        planificacio,
        circuit,
        resultat_enllacos.enllacos,
        _tracat([origen, *llocs, desti], dependencies),
        _tracat(circuit.parades, dependencies) if circuit else None,
    )
