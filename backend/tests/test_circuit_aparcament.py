from datetime import datetime

from app.algorismes.circuit_aparcament import (
    construir_circuit,
    minuts_a_peu,
    radi_metres,
    triar_reserva,
)
from app.algorismes.planificacio_parades import Punt
from app.models.aparcament import EstatAparcament, Horari, Interval, Tarifa, ZonaAparcament
from app.models.circuit import CandidatAparcament, ParkingReserva

DILLUNS_10 = datetime(2026, 12, 28, 10, 0)
DILLUNS_0730 = datetime(2026, 12, 28, 7, 30)
DIUMENGE_10 = datetime(2026, 12, 27, 10, 0)
ENTRADA = Punt(41.390, 2.170)
TARIFA = Tarifa(import_hora=2.0, temps_maxim_hores=2, import_maxim=10.0)


def _zona(tipus="VM"):
    horari = Horari(tuple(Interval(d, 480, 1200) for d in range(1, 6)), False, False, False)
    return ZonaAparcament(tipus, horari, TARIFA if tipus != "DUM" else None)


def _candidat(identificador, lat, lon=2.170, places=20, distancia=100.0, tipus="VM", sospitos=False):
    return CandidatAparcament(
        identificador, tipus, lat, lon, places, distancia, sospitos, _zona(tipus)
    )


def _reserva(identificador, distancia, horari=None, gratuit=None):
    return ParkingReserva(
        identificador, identificador, "municipal", 41.40, 2.17, distancia, horari, gratuit
    )


def _codis(avisos):
    return [a.codi for a in avisos]


def _ids(circuit):
    return [p.identificador for p in circuit.parades]


def test_minuts_a_peu_i_radi_son_inversos():
    assert round(minuts_a_peu(radi_metres(5)), 6) == 5.0


def test_candidat_no_disponible_es_descarta():
    dum = _candidat("dum", 41.400, tipus="DUM")
    circuit = construir_circuit(ENTRADA, DILLUNS_10, 60, [dum], [])
    assert circuit.parades == ()
    assert "sense_aparcament" in _codis(circuit.avisos)


def test_dum_entra_en_diumenge():
    dum = _candidat("dum", 41.400, tipus="DUM")
    circuit = construir_circuit(ENTRADA, DIUMENGE_10, 60, [dum], [])
    assert _ids(circuit) == ["dum"]
    assert circuit.parades[0].estat == EstatAparcament.GRATUIT
    assert "comprovar_senyal" in _codis(circuit.parades[0].avisos)


def _gratis(identificador, lat, distancia=100.0):
    return CandidatAparcament(
        identificador, "VM", lat, 2.170, 20, distancia, False,
        ZonaAparcament("VM", Horari((Interval(7, 480, 1200),), False, False, False), TARIFA),
    )


def test_la_preferencia_decideix_qui_entra_quan_nomes_hi_cap_un():
    pagament = _candidat("pagament", 41.400)
    gratis = _gratis("gratis", 41.405)
    circuit = construir_circuit(ENTRADA, DILLUNS_10, 60, [pagament, gratis], [], etapes=((5, 0),))
    assert _ids(circuit) == ["gratis"]
    assert circuit.parades[0].estat == EstatAparcament.GRATUIT


def test_ordre_per_recorregut_des_de_lentrada():
    candidats = [
        _candidat("c", 41.403, distancia=30.0),
        _candidat("a", 41.401, distancia=10.0),
        _candidat("b", 41.402, distancia=20.0),
    ]
    circuit = construir_circuit(ENTRADA, DIUMENGE_10, 60, candidats, [])
    assert _ids(circuit) == ["a", "b", "c"]


def test_gratuit_avanca_si_no_afegeix_mes_de_dos_minuts():
    zona_pagament = _candidat("pagament", 41.400)
    zona_gratis = CandidatAparcament(
        "gratis", "VM", 41.401, 2.170, 20, 100.0, False,
        ZonaAparcament("VM", Horari((Interval(7, 480, 1200),), False, False, False), TARIFA),
    )
    circuit = construir_circuit(ENTRADA, DILLUNS_10, 60, [zona_pagament, zona_gratis], [])
    assert _ids(circuit) == ["gratis", "pagament"]


def test_gratuit_molt_lluny_no_avanca():
    zona_pagament = _candidat("pagament", 41.400)
    zona_gratis = CandidatAparcament(
        "gratis", "VM", 41.420, 2.170, 20, 100.0, False,
        ZonaAparcament("VM", Horari((Interval(7, 480, 1200),), False, False, False), TARIFA),
    )
    circuit = construir_circuit(
        ENTRADA, DILLUNS_10, 60, [zona_pagament, zona_gratis], [], etapes=((5, 30),)
    )
    assert _ids(circuit) == ["pagament", "gratis"]


def test_canvi_destat_durant_lestada_avisa():
    candidat = _candidat("vm", 41.400)
    circuit = construir_circuit(ENTRADA, DILLUNS_0730, 60, [candidat], [])
    assert "canvi_estat" in _codis(circuit.parades[0].avisos)


def test_tram_sospitos_va_al_final_i_porta_avis():
    fiable = _candidat("fiable", 41.402, distancia=50.0)
    dubtos = _candidat("dubtos", 41.400, distancia=10.0, sospitos=True)
    sol = construir_circuit(ENTRADA, DIUMENGE_10, 60, [fiable, dubtos], [], etapes=((5, 0),))
    assert _ids(sol) == ["fiable"]
    tots = construir_circuit(ENTRADA, DIUMENGE_10, 60, [dubtos], [])
    assert "tram_sospitos" in _codis(tots.parades[0].avisos)


def test_capacitat_suficient_no_amplia():
    candidat = _candidat("gran", 41.400, places=40, distancia=100.0)
    circuit = construir_circuit(ENTRADA, DIUMENGE_10, 60, [candidat], [])
    assert circuit.radi_a_peu_min == 5
    assert circuit.limit_circuit_min == 10
    assert _codis(circuit.avisos) == ["sense_reserva"]


def test_capacitat_baixa_amplia_radi_i_avisa():
    lluny = _candidat("lluny", 41.400, places=5, distancia=400.0)
    circuit = construir_circuit(ENTRADA, DIUMENGE_10, 60, [lluny], [])
    assert _ids(circuit) == ["lluny"]
    assert circuit.radi_a_peu_min == 10
    assert {"radi_ampliat", "poques_opcions"} <= set(_codis(circuit.avisos))


def test_amplia_el_temps_del_circuit():
    a = _candidat("a", 41.400, places=20)
    b = _candidat("b", 41.430, places=20)
    circuit = construir_circuit(ENTRADA, DIUMENGE_10, 60, [a, b], [])
    assert set(_ids(circuit)) == {"a", "b"}
    assert circuit.limit_circuit_min == 15
    assert "temps_ampliat" in _codis(circuit.avisos)
    assert "radi_ampliat" not in _codis(circuit.avisos)
    assert circuit.durada_circuit_min > 10


def test_visitats_van_darrere_dels_nous():
    a = _candidat("a", 41.400, places=40)
    b = _candidat("b", 41.401, places=40)
    circuit = construir_circuit(
        ENTRADA, DIUMENGE_10, 60, [a, b], [], visitats=frozenset({"a"}), etapes=((5, 0),)
    )
    assert _ids(circuit) == ["b"]


def test_si_nomes_hi_ha_visitats_es_repeteixen():
    a = _candidat("a", 41.400, places=40)
    b = _candidat("b", 41.401, places=40)
    circuit = construir_circuit(ENTRADA, DIUMENGE_10, 60, [a, b], [], visitats=frozenset({"a", "b"}))
    assert set(_ids(circuit)) == {"a", "b"}
    assert "sense_aparcament" not in _codis(circuit.avisos)


def test_amb_molts_candidats_entren_primer_els_nous_i_es_completa_amb_visitats():
    candidats = [_candidat(str(i), 41.400 + i * 0.0002, places=1) for i in range(8)]
    visitats = frozenset(str(i) for i in range(6))
    circuit = construir_circuit(ENTRADA, DIUMENGE_10, 60, candidats, [], visitats=visitats)
    assert len(circuit.parades) == 6
    assert {"6", "7"} <= set(_ids(circuit))


def test_maxim_de_parades_al_circuit():
    candidats = [_candidat(str(i), 41.400 + i * 0.0002, places=1) for i in range(10)]
    circuit = construir_circuit(ENTRADA, DIUMENGE_10, 60, candidats, [])
    assert len(circuit.parades) == 6


def test_reserva_mes_propera_oberta():
    obert = tuple(Interval(d, 0, 1440) for d in range(1, 8))
    reserves = [
        _reserva("propera", 100.0, obert),
        _reserva("lluny", 400.0, obert),
    ]
    triada = triar_reserva(reserves, DILLUNS_10, 60)
    assert triada.identificador == "propera"
    assert "tarifa_desconeguda" in _codis(triada.avisos)


def test_reserva_tancada_es_descarta_tambe_a_la_sortida():
    fins_22 = tuple(Interval(d, 0, 1320) for d in range(1, 8))
    reserves = [_reserva("tanca", 100.0, fins_22), _reserva("oberta", 300.0, tuple(Interval(d, 0, 1440) for d in range(1, 8)))]
    triada = triar_reserva(reserves, datetime(2026, 12, 28, 21, 30), 60)
    assert triada.identificador == "oberta"


def test_reserva_similar_tria_la_gratuita():
    obert = tuple(Interval(d, 0, 1440) for d in range(1, 8))
    reserves = [
        _reserva("de_pagament", 100.0, obert, gratuit=False),
        _reserva("gratuita", 150.0, obert, gratuit=True),
        _reserva("molt_lluny", 600.0, obert, gratuit=True),
    ]
    triada = triar_reserva(reserves, DILLUNS_10, 60)
    assert triada.identificador == "gratuita"
    assert "tarifa_desconeguda" not in _codis(triada.avisos)


def test_reserva_sense_horari_nomes_si_no_hi_ha_cap_confirmat():
    obert = tuple(Interval(d, 0, 1440) for d in range(1, 8))
    reserves = [_reserva("desconeguda", 50.0, None), _reserva("oberta", 500.0, obert)]
    assert triar_reserva(reserves, DILLUNS_10, 60).identificador == "oberta"
    nomes = triar_reserva([_reserva("desconeguda", 50.0, None)], DILLUNS_10, 60)
    assert "reserva_horari_no_confirmat" in _codis(nomes.avisos)


def test_sense_reserves_avisa_al_circuit():
    candidat = _candidat("a", 41.400, places=40)
    circuit = construir_circuit(ENTRADA, DIUMENGE_10, 60, [candidat], [])
    assert circuit.reserva is None
    assert "sense_reserva" in _codis(circuit.avisos)


def test_sense_reserva_demanada_no_hi_ha_reserva_ni_avis():
    candidat = _candidat("a", 41.400, places=40)
    obert = tuple(Interval(d, 0, 1440) for d in range(1, 8))
    circuit = construir_circuit(
        ENTRADA, DIUMENGE_10, 60, [candidat], [_reserva("p", 100.0, obert)], amb_reserva=False
    )
    assert circuit.reserva is None
    assert "sense_reserva" not in _codis(circuit.avisos)
