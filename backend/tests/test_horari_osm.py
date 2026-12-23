from app.algorismes.horari_osm import llegir_horari_osm
from app.models.aparcament import Interval


def _del_dia(intervals, dia):
    return [(i.inici, i.fi) for i in intervals if i.dia == dia]


def _dies_amb_horari(intervals):
    return sorted({i.dia for i in intervals})


def test_obert_24_7_cobreix_tots_els_dies_tot_el_dia():
    resultat = llegir_horari_osm("24/7")
    assert resultat == tuple(Interval(dia, 0, 1440) for dia in range(1, 8))


def test_dilluns_a_dissabte_deixa_el_diumenge_tancat():
    resultat = llegir_horari_osm("Mo-Sa 09:00-21:00")
    assert _dies_amb_horari(resultat) == [1, 2, 3, 4, 5, 6]
    assert _del_dia(resultat, 3) == [(540, 1260)]


def test_dilluns_a_diumenge_cobreix_els_set_dies():
    resultat = llegir_horari_osm("Mo-Su 06:00-22:00")
    assert _dies_amb_horari(resultat) == [1, 2, 3, 4, 5, 6, 7]


def test_dos_trams_el_mateix_dia():
    resultat = llegir_horari_osm("Mo-Fr 09:00-13:30,16:30-20:00; Sa 09:00-13:30")
    assert _del_dia(resultat, 1) == [(540, 810), (990, 1200)]
    assert _del_dia(resultat, 6) == [(540, 810)]
    assert _del_dia(resultat, 7) == []


def test_regles_separades_per_punt_i_coma():
    resultat = llegir_horari_osm("Mo-Fr 08:30-20:30; Sa 09:00-14:00")
    assert _del_dia(resultat, 5) == [(510, 1230)]
    assert _del_dia(resultat, 6) == [(540, 840)]


def test_sense_dies_s_aplica_a_tots_els_dies():
    resultat = llegir_horari_osm("09:00-23:00")
    assert _dies_amb_horari(resultat) == [1, 2, 3, 4, 5, 6, 7]
    assert _del_dia(resultat, 4) == [(540, 1380)]


def test_tram_que_passa_de_mitjanit_es_parteix_en_dos_dies():
    resultat = llegir_horari_osm("Mo-Su 12:00-01:00")
    assert _del_dia(resultat, 2) == [(0, 60), (720, 1440)]
    assert _del_dia(resultat, 1) == [(0, 60), (720, 1440)]


def test_tram_que_acaba_a_mitjanit_no_passa_al_dia_seguent():
    resultat = llegir_horari_osm("Mo-Su 13:00-00:00")
    assert _del_dia(resultat, 3) == [(780, 1440)]


def test_nomes_diumenge_i_festius_tancat_no_dona_horari():
    assert llegir_horari_osm("Su,PH off") is None


def test_regla_off_posterior_treu_el_dia():
    resultat = llegir_horari_osm("Mo-Su 09:00-21:00; Su off")
    assert _dies_amb_horari(resultat) == [1, 2, 3, 4, 5, 6]


def test_festius_es_ignoren_quan_nomes_es_tanca():
    resultat = llegir_horari_osm("Mo-Fr 09:00-20:00; PH off")
    assert _dies_amb_horari(resultat) == [1, 2, 3, 4, 5]


def test_festius_dins_la_llista_de_dies_es_ignoren():
    resultat = llegir_horari_osm("Mo-Su,PH 09:00-22:00")
    assert _dies_amb_horari(resultat) == [1, 2, 3, 4, 5, 6, 7]


def test_rang_de_dies_que_dona_la_volta_a_la_setmana():
    resultat = llegir_horari_osm("Sa-Mo 10:00-14:00")
    assert _dies_amb_horari(resultat) == [1, 6, 7]


def test_espai_despres_de_la_coma_entre_trams():
    resultat = llegir_horari_osm("Mo-Fr 09:00-13:00, 16:00-20:00")
    assert _del_dia(resultat, 2) == [(540, 780), (960, 1200)]


def test_hora_amb_un_sol_digit():
    resultat = llegir_horari_osm("Mo-Fr 9:00-18:00")
    assert _del_dia(resultat, 1) == [(540, 1080)]


def test_vint_i_quatre_hores_com_a_final():
    resultat = llegir_horari_osm("Mo-Su 00:00-24:00")
    assert _del_dia(resultat, 1) == [(0, 1440)]


def test_text_buit_o_nul_no_dona_horari():
    assert llegir_horari_osm(None) is None
    assert llegir_horari_osm("") is None


def test_formats_no_suportats_no_donen_horari():
    assert llegir_horari_osm("sunrise-sunset") is None
    assert llegir_horari_osm("Jan-Mar Mo-Fr 09:00-18:00") is None
    assert llegir_horari_osm("Mo-Fr 09:00-18:00 open") is None
    assert llegir_horari_osm("Mo-Fr SH off") is None


def test_hores_invalides_no_donen_horari():
    assert llegir_horari_osm("Mo-Fr 25:00-26:00") is None
    assert llegir_horari_osm("Mo-Fr 09:00-09:00") is None
    assert llegir_horari_osm("Mo-Fr 09:75-18:00") is None