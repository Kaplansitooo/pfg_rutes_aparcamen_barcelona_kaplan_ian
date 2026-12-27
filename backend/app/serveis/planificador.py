from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from app.algorismes.filtre_nom import filtrar_per_nom

from sqlalchemy.engine import Connection

from app.algorismes.planificacio_parades import (
    CAMP_PREU,
    CATEGORIA_GASOLINERA,
    MARGE_DESVIAMENT_GASOLINERA_MIN,
    MAX_PARADES,
    planificar_nucli,
    preparar_candidats,
)
from app.models import avis as avisos_models
from app.models.avis import Avis
from app.models.pla import PasTraca, PlaRuta
from app.models.ruta_guia import FONT_RECTA, RutaGuia
from app.repositoris.repositori_parades import (
    carregar_horari_tipic,
    establiments_al_corredor,
    gasolineres_al_corredor,
)
from app.serveis.ruta_guia import Proveidor, obtenir_ruta_guia

MARGES_CORREDOR_M = (800, 1500, 3000)
MAX_PUNTS_TRACA = 300
LATITUD_BCN = (41.32, 41.47)
LONGITUD_BCN = (2.05, 2.23)
MAX_PASSADES_ARRIBADA = 3
TOLERANCIA_ARRIBADA_MIN = 1.0

Punt = tuple[float, float]
ObtenirCandidats = Callable[[str, RutaGuia, float], list]
ObtenirRuta = Callable[[Punt, Punt, Sequence[tuple[str, Proveidor]]], RutaGuia]


@dataclass(frozen=True)
class ResultatPlanificacio:
    pla: PlaRuta | None
    avisos: tuple[Avis, ...]
    no_trobades: tuple[str, ...]
    font_guia: str
    sortida: datetime | None = None



#obtenir els candidats per al algorisme depenent de la categoria
def candidats_des_de_connexio(connexio: Connection) -> ObtenirCandidats:
    horari_tipic = carregar_horari_tipic(connexio)

    def obtenir(categoria: str, ruta: RutaGuia, marge_m: float) -> list:
        if categoria == CATEGORIA_GASOLINERA:
            return gasolineres_al_corredor(connexio, ruta, horari_tipic, marge_m)
        return establiments_al_corredor(connexio, categoria, ruta, horari_tipic, marge_m)

    return obtenir



#comprovar els punts estan dins de barcelona
def _dins_barcelona(punt: Punt) -> bool:
    return LATITUD_BCN[0] <= punt[0] <= LATITUD_BCN[1] and LONGITUD_BCN[0] <= punt[1] <= LONGITUD_BCN[1]



#comprovar tots els possibles errors de la ruta de ubicacio, temps, hora, parades, combustible i ordre de parades
def _validar(
    categories: Sequence[str],
    restriccions: Sequence[tuple[int, int]],
    combustible: str,
    origen: Punt,
    desti: Punt,
    sortida: datetime | None,
    arribada: datetime | None,
    ara: datetime | None,
) -> None:
    if not _dins_barcelona(origen) or not _dins_barcelona(desti):
        raise ValueError("L'origen i el destí han de ser dins de Barcelona.")
    if sortida is None and arribada is None and ara is None:
        raise ValueError("Cal una hora de sortida, una d'arribada o l'hora actual.")
    if arribada is not None and ara is None:
        raise ValueError("Per calcular la sortida cal l'hora actual.")
    if len(categories) > MAX_PARADES:
        raise ValueError("Massa parades.")
    if combustible not in CAMP_PREU:
        raise ValueError("Combustible desconegut.")
    for abans, despres in restriccions:
        fora = not (0 <= abans < len(categories)) or not (0 <= despres < len(categories))
        if abans == despres or fora:
            raise ValueError("Restricció d'ordre no vàlida.")




#en cas de tenir mes punts dels dessitjats simplificar la ruta per acotar el nombre de punts
def _simplificar(punts: Sequence[Punt], maxim: int) -> list[Punt]:
    if len(punts) <= maxim:
        return [tuple(p) for p in punts]
    pas = -(-len(punts) // maxim)
    reduits = [tuple(p) for p in punts[::pas]]
    if reduits[-1] != tuple(punts[-1]):
        reduits.append(tuple(punts[-1]))
    return reduits



#PLANIFICADOR PARADES -------------------------------------------
def planificar_parades(
    origen: Punt,
    desti: Punt,
    sortida: datetime | None,
    categories: Sequence[str],
    obtenir_candidats: ObtenirCandidats,
    proveidors: Sequence[tuple[str, Proveidor]] = (),
    restriccions_ordre: Sequence[tuple[int, int]] = (),
    combustible: str = "95",
    ordres: str = "exhaustiu",
    seleccio: str = "auto",
    marge_gasolinera_min: float = MARGE_DESVIAMENT_GASOLINERA_MIN,
    durades: Sequence[int | None] | None = None,
    arribada: datetime | None = None,
    ara: datetime | None = None,
    marges_m: Sequence[float] = MARGES_CORREDOR_M,
    obtenir_ruta: ObtenirRuta = obtenir_ruta_guia,
    noms: Sequence[str | None] | None = None,
) -> ResultatPlanificacio:

    #validar possibles errors
    _validar(categories, restriccions_ordre, combustible, origen, desti, sortida, arribada, ara)

    if noms is None:
        noms = [None] * len(categories)
    if len(noms) != len(categories):
        raise ValueError("Cal un nom (o None) per a cada parada.")
    
    ruta = obtenir_ruta(origen, desti, proveidors)

    memoria: dict[tuple[str, float], list] = {} #parella de establiment i rang trobat amb llista de establiments (farmacia, 800) -> [1,2,3...]
    conservades: list[int] = [] #guarda parades trobades i no descartades
    llistes: list[list] = [] #llista de candidats
    marges_usats: list[float] = [] #marges de passadis en el que es troba cada categoria
    no_trobades: list[int] = [] #índex de les categories sense cap candidat valid

    #busca candidats, amplia el cami si no troba i descarta al final si no en te
    for index, categoria in enumerate(categories):
        trobada = None
        for marge in marges_m:
            clau = (categoria, marge)
            if clau not in memoria:
                memoria[clau] = obtenir_candidats(categoria, ruta, marge)
            llista = filtrar_per_nom(memoria[clau], noms[index])
            if preparar_candidats(categoria, llista, origen, desti, combustible, marge_gasolinera_min):
                trobada = (llista, marge)
                break
        if trobada is None:
            no_trobades.append(index)
        else:
            conservades.append(index)
            llistes.append(trobada[0])
            marges_usats.append(trobada[1])

    nou_index = {vell: nou for nou, vell in enumerate(conservades)}
    restriccions = [
        (nou_index[abans], nou_index[despres])
        for abans, despres in restriccions_ordre
        if abans in nou_index and despres in nou_index
    ]
    categories_nucli = [categories[i] for i in conservades]


    #truca a planificar_nucli del algoritme planificacio_parades que retorna un PlaRuta
    def planejar(moment: datetime) -> PlaRuta | None:
        return planificar_nucli(
            origen,
            desti,
            moment,
            categories_nucli,
            llistes,
            restriccions,
            combustible,
            ordres,
            seleccio,
            marge_gasolinera_min,
            [durades[i] for i in conservades] if durades is not None else None,
        )

    avisos: list[Avis] = []
    intents_sortida: list[dict] = []
    if arribada is None: #control hora arribada
        sortida_final = sortida if sortida is not None else ara
        pla = planejar(sortida_final)
    else:
        sortida_final = arribada
        pla = None
        for passada in range(MAX_PASSADES_ARRIBADA): #cada passada es un tipus de establiment en el que troba el candidat adient
            pla = planejar(sortida_final)
            if pla is None:
                break
            diferencia = (pla.arribada_desti - arribada).total_seconds() / 60
            intents_sortida.append({"sortida": sortida_final.isoformat(), "diferencia_min": round(diferencia, 2)})
            if abs(diferencia) <= TOLERANCIA_ARRIBADA_MIN:
                break
            sortida_final = sortida_final - timedelta(minutes=diferencia)
        if pla is not None and sortida_final < ara:
            sortida_final = ara
            pla = planejar(sortida_final)
            avisos.append(avisos_models.sortida_passada(pla.arribada_desti.strftime("%H:%M")))
        elif pla is not None and abs((pla.arribada_desti - arribada).total_seconds()) > TOLERANCIA_ARRIBADA_MIN * 60:
            avisos.append(avisos_models.arribada_aproximada(pla.arribada_desti.strftime("%H:%M")))

    if ruta.font == FONT_RECTA and ruta.intents:
        avisos.append(avisos_models.GUIA_RECTA)
    for index in no_trobades:
        avisos.append(avisos_models.parada_no_trobada(categories[index], noms[index]))
    if pla is None:
        avisos.append(avisos_models.TOT_TANCAT)
    else:
        traca_previa = (
            PasTraca( #anota totes les dades de la ruta i la propia ruta
                "ruta_guia",
                {
                    "font": ruta.font,
                    "intents_fallits": list(ruta.intents),
                    "punts": _simplificar(ruta.punts, MAX_PUNTS_TRACA),
                },
            ),
            PasTraca( #dades del corredor i de la info dels candidats provats
                "corredor",
                {
                    "marges_m": list(marges_m),
                    "parades": [
                        {
                            "categoria": categories[i],
                            "nom": noms[i],
                            "marge_m": marge,
                            "candidats_carregats": len(llista),
                        }
                        for i, marge, llista in zip(conservades, marges_usats, llistes)
                    ],
                    "no_trobades": [noms[i] or categories[i] for i in no_trobades],
                },
            ), #anota intents de calcul de hora de sortida
            PasTraca("sortida", {"intents": intents_sortida, "sortida": sortida_final.isoformat()}),
        )
        pla = replace(pla, traca=traca_previa + pla.traca)
    
    return ResultatPlanificacio(
        pla, tuple(avisos), tuple(categories[i] for i in no_trobades), ruta.font, sortida_final
    )
#FI PLANIFICADOR PARADES -------------------------------------------
