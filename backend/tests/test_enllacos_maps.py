from urllib.parse import parse_qs, urlparse

import pytest

from app.algorismes.enllacos_maps import (
    MAX_CARACTERS_URL,
    MAX_WAYPOINTS_ESCRIPTORI,
    MODE_CAP,
    MODE_JUNT,
    MODE_SEPARAT,
    _trams,
    enllacos_ruta,
)
from app.algorismes.planificacio_parades import Punt

ORIGEN = Punt(41.3870, 2.1700)
PARADA_A = Punt(41.3900, 2.1710)
PARADA_B = Punt(41.3950, 2.1720)
DESTI = Punt(41.4036, 2.1744)
C1 = Punt(41.4030, 2.1740)
C2 = Punt(41.4040, 2.1750)
C3 = Punt(41.4050, 2.1760)
RESERVA = Punt(41.4060, 2.1770)


def _parametres(enllac):
    return parse_qs(urlparse(enllac.url).query)


def _coord(punt):
    return f"{punt.latitud:.6f},{punt.longitud:.6f}"


def test_url_te_els_parametres_i_la_codificacio():
    resultat = enllacos_ruta(ORIGEN, [PARADA_A, PARADA_B], DESTI, [], None, MODE_CAP)
    enllac = resultat.enllacos[0]
    parametres = _parametres(enllac)
    assert parametres["api"] == ["1"]
    assert parametres["origin"] == [_coord(ORIGEN)]
    assert parametres["destination"] == [_coord(DESTI)]
    assert parametres["waypoints"] == [f"{_coord(PARADA_A)}|{_coord(PARADA_B)}"]
    assert parametres["travelmode"] == ["driving"]
    assert parametres["dir_action"] == ["navigate"]
    assert "%7C" in enllac.url and "%2C" in enllac.url
    assert "|" not in enllac.url and "," not in enllac.url


def test_sense_navegar_no_posa_dir_action():
    enllac = enllacos_ruta(ORIGEN, [], DESTI, [], None, MODE_CAP, navegar=False).enllacos[0]
    assert "dir_action" not in _parametres(enllac)


def test_trams_no_parteix_si_hi_cap():
    punts = list("abcde")
    assert _trams(punts, 3) == [punts]


def test_trams_comparteixen_el_punt_de_unio():
    punts = list("abcdefg")
    trams = _trams(punts, 3)
    assert trams == [list("abcde"), list("efg")]
    assert trams[0][-1] == trams[1][0]


def test_trams_amb_el_limit_descriptori():
    punts = list(range(12))
    trams = _trams(punts, MAX_WAYPOINTS_ESCRIPTORI)
    assert all(len(t) <= MAX_WAYPOINTS_ESCRIPTORI + 2 for t in trams)
    assert trams[0][0] == 0 and trams[-1][-1] == 11


def test_mode_cap_acaba_al_desti_sense_circuit():
    resultat = enllacos_ruta(ORIGEN, [PARADA_A], DESTI, [C1, C2], RESERVA, MODE_CAP)
    assert len(resultat.enllacos) == 1
    assert _parametres(resultat.enllacos[0])["destination"] == [_coord(DESTI)]
    assert resultat.avisos == ()


def test_mode_junt_passa_pel_circuit_i_acaba_a_la_reserva():
    resultat = enllacos_ruta(
        ORIGEN, [], DESTI, [C1, C2], RESERVA, MODE_JUNT, max_waypoints=MAX_WAYPOINTS_ESCRIPTORI
    )
    assert len(resultat.enllacos) == 1
    parametres = _parametres(resultat.enllacos[0])
    assert parametres["waypoints"] == [f"{_coord(C1)}|{_coord(C2)}"]
    assert parametres["destination"] == [_coord(RESERVA)]
    assert _coord(DESTI) not in resultat.enllacos[0].url.replace("%2C", ",")


def test_mode_junt_sense_reserva_acaba_al_darrer_candidat():
    resultat = enllacos_ruta(ORIGEN, [], DESTI, [C1, C2], None, MODE_JUNT)
    assert _parametres(resultat.enllacos[0])["destination"] == [_coord(C2)]


def test_mode_separat_fa_dos_enllacos_i_el_segon_comenca_on_acaba_el_primer():
    resultat = enllacos_ruta(ORIGEN, [PARADA_A], DESTI, [C1, C2, C3], RESERVA, MODE_SEPARAT)
    assert [e.tipus for e in resultat.enllacos] == ["ruta", "aparcament"]
    primer, segon = (_parametres(e) for e in resultat.enllacos)
    assert primer["destination"] == segon["origin"] == [_coord(C1)]
    assert segon["waypoints"] == [f"{_coord(C2)}|{_coord(C3)}"]
    assert segon["destination"] == [_coord(RESERVA)]


def test_mode_separat_amb_un_sol_candidat_i_sense_reserva_nomes_un_enllac():
    resultat = enllacos_ruta(ORIGEN, [], DESTI, [C1], None, MODE_SEPARAT)
    assert len(resultat.enllacos) == 1


def test_circuit_buit_amb_reserva_va_a_la_reserva():
    resultat = enllacos_ruta(ORIGEN, [], DESTI, [], RESERVA, MODE_JUNT)
    assert _parametres(resultat.enllacos[0])["destination"] == [_coord(RESERVA)]


def test_circuit_buit_sense_reserva_va_al_desti():
    resultat = enllacos_ruta(ORIGEN, [], DESTI, [], None, MODE_SEPARAT)
    assert _parametres(resultat.enllacos[0])["destination"] == [_coord(DESTI)]


def test_si_es_parteix_la_ruta_hi_ha_avis_i_etiquetes_de_tram():
    parades = [Punt(41.39 + i * 0.001, 2.17) for i in range(5)]
    resultat = enllacos_ruta(ORIGEN, parades, DESTI, [], None, MODE_CAP)
    assert len(resultat.enllacos) == 2
    assert [a.codi for a in resultat.avisos] == ["enllac_partit"]
    assert "tramo 1 de 2" in resultat.enllacos[0].etiqueta


def test_origen_none_usa_la_ubicacio_del_dispositiu():
    resultat = enllacos_ruta(None, [PARADA_A], DESTI, [], None, MODE_CAP)
    assert "origin" not in _parametres(resultat.enllacos[0])


def test_cap_url_supera_el_limit_de_caracters():
    parades = [Punt(41.30000 + i * 0.00123, 2.10000 + i * 0.00123) for i in range(7)]
    resultat = enllacos_ruta(ORIGEN, parades, DESTI, [C1, C2, C3], RESERVA, MODE_JUNT)
    assert all(len(e.url) <= MAX_CARACTERS_URL for e in resultat.enllacos)


def test_mode_desconegut_dona_error():
    with pytest.raises(ValueError):
        enllacos_ruta(ORIGEN, [], DESTI, [], None, "altre")