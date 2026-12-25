from collections.abc import Callable, Iterator, Sequence
from dataclasses import replace
from datetime import datetime, timedelta
from itertools import permutations, product
from math import factorial, prod
from typing import NamedTuple

from app.algorismes.distancia_temps import (
    FACTOR_CIRCUITOSITAT,
    VELOCITAT_MITJANA_KMH,
    desviacio_minuts,
    temps_minuts,
)
from app.algorismes.obertura import esta_obert, marge_dins_interval
from app.models.avis import (
    HORARI_APROXIMAT,
    HORARI_APROXIMAT_TANCAT,
    HORARI_NO_CONFIRMAT,
    PREU_DESCONEGUT,
    Avis,
)
from app.models.durades import durada_parada
from app.models.parada import Establiment, FontHorari, Gasolinera, Parada
from app.models.pla import PasTraca, PlaRuta

MAX_PARADES = 7
MAX_CANDIDATS = 5
MAX_CANDIDATS_GASOLINERA = 8
MARGE_DESVIAMENT_GASOLINERA_MIN = 3.0
MAX_COMBINACIONS_EXACTES = 200_000
MAX_COMBINACIONS_AUTO = 50_000
MAX_ALTERNATIVES = 2
MAX_ORDRES_A_LA_TRACA = 20
CATEGORIA_GASOLINERA = "gasolinera"
CAMP_PREU = {"95": "preu_95", "98": "preu_98", "gasoil": "preu_gasoil"}
ORDRES_PERMESOS = ("exhaustiu", "voraç")
SELECCIONS_PERMESES = ("voraç", "exhaustiva", "auto")

PENALITZACIO_MINIMA_APROXIMAT_MIN = 1.0
PENALITZACIO_MAXIMA_APROXIMAT_MIN = 5.0
MARGE_SEGUR_MIN = 60
PENALITZACIO_SENSE_HORARI_MIN = 5.0
PENALITZACIO_TANCAT_APROXIMAT_MIN = 20.0

Lloc = Establiment | Gasolinera


class Punt(NamedTuple):
    latitud: float
    longitud: float


Triar = Callable[[Punt, datetime, int, set[str]], tuple[Lloc, datetime, Avis | None, float] | None]


def _punt(lloc: Lloc) -> Punt:
    return Punt(lloc.latitud, lloc.longitud)


def _desviacio(origen: Punt, lloc: Lloc, desti: Punt) -> float:
    if lloc.distancia_ruta_m is None:
        return desviacio_minuts(origen, _punt(lloc), desti)
    km = lloc.distancia_ruta_m / 1000
    return 2 * km * FACTOR_CIRCUITOSITAT / VELOCITAT_MITJANA_KMH * 60


def _fer_temps() -> Callable[[Punt, Punt], float]:
    memoria: dict[tuple[Punt, Punt], float] = {} #candidats amb els seus temps

    def temps(a: Punt, b: Punt) -> float:
        clau = (a, b)
        if clau not in memoria:
            memoria[clau] = temps_minuts(a, b)
        return memoria[clau]

    return temps

#calcula la penalitzacio en minuts d'un candidat segons la certesa de l'horari (None si es descarta)
def _penalitzacio(lloc: Lloc, arribada: datetime) -> tuple[float | None, Avis | None]:
    horari = lloc.horari
    if horari is None:
        return PENALITZACIO_SENSE_HORARI_MIN, HORARI_NO_CONFIRMAT
    if horari.font == FontHorari.REAL:
        return (0.0, None) if esta_obert(horari.intervals, arribada) else (None, None)
    marge = marge_dins_interval(horari.intervals, arribada)
    if marge is None:
        return PENALITZACIO_TANCAT_APROXIMAT_MIN, HORARI_APROXIMAT_TANCAT
    proximitat = max(0.0, 1.0 - marge / MARGE_SEGUR_MIN)
    diferencia = PENALITZACIO_MAXIMA_APROXIMAT_MIN - PENALITZACIO_MINIMA_APROXIMAT_MIN
    return PENALITZACIO_MINIMA_APROXIMAT_MIN + diferencia * proximitat, HORARI_APROXIMAT

#ordena i filtra els candidats per fer la seleccio
def preparar_candidats(
    categoria: str,
    candidats: Sequence[Lloc],
    origen: Punt,
    desti: Punt,
    combustible: str = "95",
    marge_gasolinera_min: float = MARGE_DESVIAMENT_GASOLINERA_MIN,
) -> tuple[Lloc, ...]:
    origen, desti = Punt(*origen), Punt(*desti)
    amb_desviacio = [(_desviacio(origen, c, desti), c) for c in candidats]
    if categoria != CATEGORIA_GASOLINERA:
        amb_desviacio.sort(key=lambda parella: parella[0])
        return tuple(c for _, c in amb_desviacio[:MAX_CANDIDATS])

    camp = CAMP_PREU[combustible]
    amb_desviacio.sort(key=lambda parella: parella[0])
    seleccionades = amb_desviacio[:MAX_CANDIDATS_GASOLINERA]
    if not seleccionades:
        return ()
    minim = seleccionades[0][0]
    elegibles = [(d, g) for d, g in seleccionades if d <= minim + marge_gasolinera_min]
    resta = [(d, g) for d, g in seleccionades if d > minim + marge_gasolinera_min]
    elegibles.sort(
        key=lambda parella: (
            getattr(parella[1], camp) is None,
            getattr(parella[1], camp) or 0.0,
            parella[0],
        )
    )
    return tuple(g for _, g in elegibles + resta)

#versio vorac de tria de candidats
def _triar_voraç(
    llistes: Sequence[Sequence[Lloc]],
    categories: Sequence[str],
    desti: Punt,
    temps: Callable[[Punt, Punt], float],
) -> Triar:
    def triar(posicio: Punt, moment: datetime, index: int, usats: set[str]):
        es_gasolinera = categories[index] == CATEGORIA_GASOLINERA
        millor: tuple[float, Lloc, datetime, Avis | None, float] | None = None #millor candidat: (cost, lloc, arribada, avis, penalitzacio)
        for lloc in llistes[index]:
            if lloc.identificador in usats:
                continue
            punt = _punt(lloc)
            trajecte = temps(posicio, punt)
            arribada = moment + timedelta(minutes=trajecte)
            penalitzacio, avis = _penalitzacio(lloc, arribada)#penalitzacio per incertesa de l'horari a l'hora d'arribada (None si esta tancat)
            if penalitzacio is None:
                continue
            afegit = 0.0 if es_gasolinera else trajecte + temps(punt, desti) - temps(posicio, desti)#calcul cost afegit per parada (gasolinera importa preu)
            cost = afegit + penalitzacio
            if millor is None or cost < millor[0]:
                millor = (cost, lloc, arribada, avis, penalitzacio)
        if millor is None:
            return None
        _, lloc, arribada, avis, penalitzacio = millor
        return lloc, arribada, avis, penalitzacio

    return triar

#versio fixe que comprova els candidats triats no tria com a tal
def _triar_fixat(
    combinacio: dict[int, Lloc], temps: Callable[[Punt, Punt], float], alternativa: Triar
) -> Triar:
    def triar(posicio: Punt, moment: datetime, index: int, usats: set[str]):
        if index not in combinacio:
            return alternativa(posicio, moment, index, usats)#en cas de que no estigui escollida
        lloc = combinacio[index]
        if lloc.identificador in usats:
            return None
        arribada = moment + timedelta(minutes=temps(posicio, _punt(lloc)))
        penalitzacio, avis = _penalitzacio(lloc, arribada)
        if penalitzacio is None:
            return None
        return lloc, arribada, avis, penalitzacio

    return triar

#retorna les parades, els minuts totals, el cost i la arribada al desti apartir de les parades i la funcio triar
def _simular(
    origen: Punt,
    desti: Punt,
    sortida: datetime,
    ordre: Sequence[int],
    categories: Sequence[str],
    triar: Triar,
    temps: Callable[[Punt, Punt], float],
    durades: Sequence[int | None] | None = None,
    camp_preu: str = "preu_95",
) -> tuple[tuple[Parada, ...], datetime, float, float] | None:

    
    posicio = origen
    moment = sortida
    parades = []
    usats: set[str] = set()
    penalitzat = 0.0
    for index in ordre:
        resultat = triar(posicio, moment, index, usats)
        if resultat is None:
            return None
        lloc, arribada, avis, penalitzacio = resultat
        durada = durades[index] if durades and durades[index] is not None else durada_parada(categories[index])
        usats.add(lloc.identificador)
        avisos = [avis] if avis else []
        if categories[index] == CATEGORIA_GASOLINERA and getattr(lloc, camp_preu) is None:
            avisos.append(PREU_DESCONEGUT)
        parades.append(Parada(categories[index], lloc, arribada, durada, tuple(avisos)))
        penalitzat += penalitzacio
        moment = arribada + timedelta(minutes=durada)
        posicio = _punt(lloc)
    arribada_desti = moment + timedelta(minutes=temps(posicio, desti))
    total = (arribada_desti - sortida).total_seconds() / 60
    return tuple(parades), arribada_desti, total, penalitzat

#genera tots els ordres posibles de parades retornant un iterador de ordres
def _ordres_exhaustius(n: int, restriccions: Sequence[tuple[int, int]]) -> Iterator[tuple[int, ...]]:
    for ordre in permutations(range(n)):
        lloc_a_l_ordre = {index: posicio for posicio, index in enumerate(ordre)}
        if all(lloc_a_l_ordre[abans] < lloc_a_l_ordre[despres] for abans, despres in restriccions):
            yield ordre

#construeix un ordre apartir de la millor seguent opcio retornant un iterador amb un ordre
def _ordre_voraç(
    origen: Punt,
    llistes: Sequence[Sequence[Lloc]],
    restriccions: Sequence[tuple[int, int]],
    temps: Callable[[Punt, Punt], float],
) -> Iterator[tuple[int, ...]]:
    pendents = set(range(len(llistes)))
    fets: list[int] = []
    posicio = origen
    while pendents:
        disponibles = [
            i for i in pendents
            if all(abans not in pendents for abans, despres in restriccions if despres == i)
        ]
        if not disponibles:
            return
        proper = {
            i: min(llistes[i], key=lambda c: temps(posicio, _punt(c))) for i in disponibles
        }
        triat = min(disponibles, key=lambda i: (temps(posicio, _punt(proper[i])), i))
        posicio = _punt(proper[triat])
        pendents.remove(triat)
        fets.append(triat)
    yield tuple(fets)

#apartir de les parades seleccionades decideix alternatives per a donar la opcio al usuari
def _alternatives(
    parades: Sequence[Parada],
    ordre: Sequence[int],
    llistes: Sequence[Sequence[Lloc]],
    categories: Sequence[str],
    origen: Punt,
    desti: Punt,
    sortida: datetime,
    combustible: str,
    temps: Callable[[Punt, Punt], float],
) -> tuple[Parada, ...]:
    camp = CAMP_PREU[combustible]
    usats = {p.establiment.identificador for p in parades}
    posicio = origen
    moment = sortida
    resultat = []
    for parada, index in zip(parades, ordre):
        es_gasolinera = categories[index] == CATEGORIA_GASOLINERA
        opcions = []
        for lloc in llistes[index]:
            if lloc.identificador in usats:
                continue
            punt = _punt(lloc)
            trajecte = temps(posicio, punt)
            penalitzacio, _ = _penalitzacio(lloc, moment + timedelta(minutes=trajecte))
            if penalitzacio is None or penalitzacio > PENALITZACIO_MAXIMA_APROXIMAT_MIN:
                continue
            if es_gasolinera:
                preu = getattr(lloc, camp)
                clau = (preu is None, preu or 0.0, trajecte)
            else:
                clau = (trajecte + temps(punt, desti) - temps(posicio, desti), 0.0)
            opcions.append((clau, lloc))
        opcions.sort(key=lambda parella: parella[0])
        alternatives = tuple(lloc for _, lloc in opcions[:MAX_ALTERNATIVES])
        resultat.append(replace(parada, alternatives=alternatives))
        posicio = _punt(parada.establiment)
        moment = parada.arribada + timedelta(minutes=parada.durada_min)
    return tuple(resultat)


def _descriure_lloc(lloc: Lloc) -> dict:
    return {
        "identificador": lloc.identificador,
        "nom": lloc.nom,
        "latitud": lloc.latitud,
        "longitud": lloc.longitud,
    }

#comprova la correctesa de les categories, els candidats, les parades, combustible, durada...
def _validar(categories, candidats, restriccions, combustible, ordres, seleccio, durades=None) -> None:
    if len(categories) != len(candidats):
        raise ValueError("Cal una llista de candidats per cada parada.")
    if len(categories) > MAX_PARADES:
        raise ValueError(f"Com a màxim {MAX_PARADES} parades.")
    if combustible not in CAMP_PREU:
        raise ValueError("Combustible desconegut.")
    if ordres not in ORDRES_PERMESOS or seleccio not in SELECCIONS_PERMESES:
        raise ValueError("Variant d'algorisme desconeguda.")
    for abans, despres in restriccions:
        if abans == despres or not (0 <= abans < len(categories)) or not (0 <= despres < len(categories)):
            raise ValueError("Restricció d'ordre no vàlida.")
    if durades is not None:
        if len(durades) != len(categories):
            raise ValueError("Cal una durada (o None) per cada parada.")
        if any(d is not None and d < 0 for d in durades):
            raise ValueError("Les durades no poden ser negatives.")






#INICI PLANIFICAR NUCLI ------------------------------------------------
def planificar_nucli(
    origen: Punt,
    desti: Punt,
    sortida: datetime,
    categories: Sequence[str],
    candidats: Sequence[Sequence[Lloc]],
    restriccions_ordre: Sequence[tuple[int, int]] = (),
    combustible: str = "95",
    ordres: str = "exhaustiu",
    seleccio: str = "auto",
    marge_gasolinera_min: float = MARGE_DESVIAMENT_GASOLINERA_MIN,
    durades: Sequence[int | None] | None = None,
    limit_auto: int = MAX_COMBINACIONS_AUTO,
) -> PlaRuta | None:
    _validar(categories, candidats, restriccions_ordre, combustible, ordres, seleccio, durades)
    camp = CAMP_PREU[combustible]
    origen, desti = Punt(*origen), Punt(*desti)
    temps = _fer_temps()
    n = len(categories)

    llistes = [
        preparar_candidats(categoria, llista, origen, desti, combustible, marge_gasolinera_min)
        for categoria, llista in zip(categories, candidats)
    ]
    traca = [
        PasTraca(
            "candidats",
            {
                "origen": origen,
                "desti": desti,
                "parades": [
                    {
                        "categoria": categoria,
                        "candidats": [
                            {**_descriure_lloc(c), "desviacio_min": round(_desviacio(origen, c, desti), 2)}
                            for c in llista
                        ],
                    }
                    for categoria, llista in zip(categories, llistes)
                ],
            },
        )
    ]
    if any(not llista for llista in llistes):
        return None

    if n == 0:
        total = temps(origen, desti)
        return PlaRuta((), sortida + timedelta(minutes=total), total, tuple(traca))

    ordres_estimats = factorial(n) if ordres == "exhaustiu" else 1
    combinacions = prod(
        len(llista) for llista, categoria in zip(llistes, categories) if categoria != CATEGORIA_GASOLINERA
    ) * ordres_estimats
    if seleccio == "auto":
        seleccio_usada = "exhaustiva" if combinacions <= limit_auto else "voraç"
    else:
        seleccio_usada = seleccio
    if seleccio_usada == "exhaustiva" and seleccio != "auto" and combinacions > MAX_COMBINACIONS_EXACTES:
        raise ValueError("Massa combinacions per a la versió exacta.")
    traca.append(
        PasTraca(
            "variant",
            {
                "ordres": ordres,
                "seleccio_demanada": seleccio,
                "seleccio_usada": seleccio_usada,
                "combinacions": combinacions,
            },
        )
    )

    if ordres == "exhaustiu":
        candidats_ordre = _ordres_exhaustius(n, restriccions_ordre)
    else:
        candidats_ordre = _ordre_voraç(origen, llistes, restriccions_ordre, temps)

    triar_voraç = _triar_voraç(llistes, categories, desti, temps)
    millor = None
    millor_clau = None
    provats = 0
    factibles: list[tuple[float, float, tuple[int, ...]]] = []

    #bucle principal
    for ordre in candidats_ordre:
        provats += 1
        if seleccio_usada == "voraç":
            resultats = [_simular(origen, desti, sortida, ordre, categories, triar_voraç, temps, durades, camp)]
        else:
            variables = [i for i in ordre if categories[i] != CATEGORIA_GASOLINERA]
            resultats = (
                _simular(origen, desti, sortida, ordre, categories,
                         _triar_fixat(dict(zip(variables, combinacio)), temps, triar_voraç), temps, durades, camp)
                for combinacio in product(*(llistes[i] for i in variables))
            )
        millor_de_l_ordre = None
        for resultat in resultats:
            if resultat is None:
                continue
            clau = (resultat[2] + resultat[3], resultat[2]) #tuples per cost i temps (comparades per cost)
            if millor_de_l_ordre is None or clau < (millor_de_l_ordre[2] + millor_de_l_ordre[3], millor_de_l_ordre[2]):
                millor_de_l_ordre = resultat
        if millor_de_l_ordre is None:
            continue
        clau = (millor_de_l_ordre[2] + millor_de_l_ordre[3], millor_de_l_ordre[2])
        factibles.append((millor_de_l_ordre[2] + millor_de_l_ordre[3], millor_de_l_ordre[2], ordre))
        if millor_clau is None or clau < millor_clau:
            millor_clau = clau
            millor = (ordre, millor_de_l_ordre)

    factibles.sort()
    traca.append(
        PasTraca(
            "ordres",
            {
                "provats": provats,
                "factibles": len(factibles),
                "millors": [
                    {"ordre": list(ordre), "temps_min": round(total, 2), "cost_min": round(cost, 2)}
                    for cost, total, ordre in factibles[:MAX_ORDRES_A_LA_TRACA]
                ],
            },
        )
    )
    if millor is None:
        return None

    ordre, (parades, arribada_desti, total, _) = millor #desempaqueta el millor
    traca.append(
        PasTraca(
            "ordre_final",
            {
                "ordre": list(ordre),
                "temps_total_min": round(total, 2),
                "parades": [
                    {
                        "categoria": p.categoria,
                        **_descriure_lloc(p.establiment),
                        "arribada": p.arribada.isoformat(),
                        "avisos": [a.codi for a in p.avisos],
                    }
                    for p in parades
                ],
            },
        )
    )
    parades = _alternatives(parades, ordre, llistes, categories, origen, desti, sortida, combustible, temps)
    return PlaRuta(parades, arribada_desti, total, tuple(traca), seleccio_usada)
#FI PLANIFICAR NUCLI ------------------------------------------------