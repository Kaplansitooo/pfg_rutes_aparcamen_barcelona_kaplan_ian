from app.algorismes.horari_miteco import llegir_horari_miteco
from app.models.aparcament import Interval


def _del_dia(intervals, dia):
    return [(i.inici, i.fi) for i in intervals if i.dia == dia]


def _dies_amb_horari(intervals):
    return sorted({i.dia for i in intervals})


def test_obert_24_hores_tots_els_dies():
    resultat = llegir_horari_miteco("L-D: 24H")
    assert resultat == tuple(Interval(dia, 0, 1440) for dia in range(1, 8))


def test_interval_de_dilluns_a_diumenge():
    resultat = llegir_horari_miteco("L-D: 06:00-22:00")
    assert _dies_amb_horari(resultat) == [1, 2, 3, 4, 5, 6, 7]
    assert _del_dia(resultat, 4) == [(360, 1320)]


def test_regles_separades_per_punt_i_coma():
    resultat = llegir_horari_miteco("L-J: 06:00-22:00; V: 06:00-23:00; S-D: 10:00-14:30")
    assert _del_dia(resultat, 1) == [(360, 1320)]
    assert _del_dia(resultat, 5) == [(360, 1380)]
    assert _del_dia(resultat, 6) == [(600, 870)]
    assert _del_dia(resultat, 7) == [(600, 870)]


def test_dos_trams_units_per_la_lletra_y():
    resultat = llegir_horari_miteco("S-D: 10:00-14:30 y 15:30-21:00")
    assert _del_dia(resultat, 6) == [(600, 870), (930, 1260)]


def test_lletra_x_es_dimecres():
    resultat = llegir_horari_miteco("X: 08:00-20:00")
    assert _dies_amb_horari(resultat) == [3]


def test_llista_de_dies_amb_comes():
    resultat = llegir_horari_miteco("L,X,V: 09:00-18:00")
    assert _dies_amb_horari(resultat) == [1, 3, 5]


def test_rang_que_travessa_el_diumenge():
    resultat = llegir_horari_miteco("S-L: 08:00-20:00")
    assert _dies_amb_horari(resultat) == [1, 6, 7]


def test_dies_no_esmentats_queden_tancats():
    resultat = llegir_horari_miteco("L-V: 07:00-21:00")
    assert _del_dia(resultat, 6) == []
    assert _del_dia(resultat, 7) == []


def test_regla_posterior_sobreescriu_l_anterior():
    resultat = llegir_horari_miteco("L-D: 24H; D: 10:00-14:00")
    assert _del_dia(resultat, 7) == [(600, 840)]
    assert _del_dia(resultat, 1) == [(0, 1440)]


def test_tram_que_passa_de_mitjanit_es_reparteix_al_dia_seguent():
    resultat = llegir_horari_miteco("V: 20:00-02:00")
    assert _del_dia(resultat, 5) == [(1200, 1440)]
    assert _del_dia(resultat, 6) == [(0, 120)]


def test_espais_i_minuscules_es_toleren():
    resultat = llegir_horari_miteco("  l-d :  24h ")
    assert _dies_amb_horari(resultat) == [1, 2, 3, 4, 5, 6, 7]


def test_fusiona_trams_que_es_toquen():
    resultat = llegir_horari_miteco("L: 08:00-12:00 y 12:00-16:00")
    assert _del_dia(resultat, 1) == [(480, 960)]


def test_text_buit_o_absent_retorna_none():
    assert llegir_horari_miteco(None) is None
    assert llegir_horari_miteco("") is None


def test_format_no_reconegut_retorna_none():
    assert llegir_horari_miteco("Tots els dies de 8 a 20") is None
    assert llegir_horari_miteco("L-D: obert") is None
    assert llegir_horari_miteco("Z: 08:00-20:00") is None


def test_hores_invalides_retornen_none():
    assert llegir_horari_miteco("L-D: 25:00-26:00") is None
    assert llegir_horari_miteco("L-D: 10:00-10:00") is None