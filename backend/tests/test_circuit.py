from datetime import datetime

from app.algorismes.circuit_aparcament import radi_metres
from app.algorismes.planificacio_parades import Punt
from app.models.aparcament import Horari, Interval, Tarifa, ZonaAparcament
from app.models.circuit import CandidatAparcament, ParkingReserva
from app.serveis.circuit import DURADA_DEFECTE_MIN, planificar_circuit

DESTI = Punt(41.40, 2.17)
ENTRADA = Punt(41.39, 2.17)
DIUMENGE = datetime(2026, 12, 27, 10, 0)


def _candidat(identificador, lat):
    horari = Horari((Interval(1, 480, 1200),), False, False, False)
    zona = ZonaAparcament("VM", horari, Tarifa(2.0, 2, 10.0))
    return CandidatAparcament(identificador, "VM", lat, 2.17, 40, 100.0, False, zona)


def test_demana_dades_amb_el_radi_maxim_i_el_desti():
    crides = {}

    def candidats(lat, lon, radi):
        crides["candidats"] = (lat, lon, radi)
        return [_candidat("a", 41.400)]

    def reserves(lat, lon):
        crides["reserves"] = (lat, lon)
        return [ParkingReserva("p", "P", "osm", 41.4, 2.17, 100.0, None, True)]

    circuit = planificar_circuit(DESTI, ENTRADA, DIUMENGE, candidats, reserves)
    assert crides["candidats"][:2] == (41.40, 2.17)
    assert round(crides["candidats"][2], 3) == round(radi_metres(10), 3)
    assert crides["reserves"] == (41.40, 2.17)
    assert [p.identificador for p in circuit.parades] == ["a"]
    assert circuit.reserva.identificador == "p"


def test_durada_per_defecte_i_visitats_es_pasen_a_lalgorisme():
    candidats = lambda lat, lon, radi: [_candidat("a", 41.400), _candidat("b", 41.401)]
    reserves = lambda lat, lon: []
    primer = planificar_circuit(DESTI, ENTRADA, DIUMENGE, candidats, reserves)
    segon = planificar_circuit(
        DESTI, ENTRADA, DIUMENGE, candidats, reserves, visitats=frozenset({"a", "b"})
    )
    assert DURADA_DEFECTE_MIN == 60
    assert len(primer.parades) == 2
    assert len(segon.parades) == 2


def test_sense_reserva_no_consulta_els_parkings():
    crides = []

    def reserves(lat, lon):
        crides.append((lat, lon))
        return []

    circuit = planificar_circuit(
        DESTI,
        ENTRADA,
        DIUMENGE,
        lambda lat, lon, radi: [_candidat("a", 41.400)],
        reserves,
        amb_reserva=False,
    )
    assert crides == []
    assert circuit.reserva is None