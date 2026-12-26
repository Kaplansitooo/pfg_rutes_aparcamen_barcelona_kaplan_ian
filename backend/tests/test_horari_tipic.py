from app.algorismes.horari_tipic import (
    FONT_DADES,
    FONT_RESPATLLER,
    MINIM_MOSTRES,
    calcular_horari_tipic,
    triar_horari_categoria,
)
from app.models.aparcament import Interval
from app.models.durades import DURADA_PER_CATEGORIA
from app.models.horari_defecte import HORARI_DEFECTE


def _dilluns(inici, fi):
    return (Interval(1, inici, fi),)


def _del_dia(intervals, dia):
    return [(i.inici, i.fi) for i in intervals if i.dia == dia]


def test_sense_horaris_no_hi_ha_horari_tipic():
    assert calcular_horari_tipic([]) == ()


def test_un_sol_horari_es_reprodueix_tal_qual():
    resultat = calcular_horari_tipic([_dilluns(540, 1200)])
    assert _del_dia(resultat, 1) == [(540, 1200)]


def test_franja_oberta_si_ho_esta_la_meitat_o_mes():
    horaris = [_dilluns(540, 1200), _dilluns(600, 1200)]
    resultat = calcular_horari_tipic(horaris)
    assert _del_dia(resultat, 1) == [(540, 1200)]


def test_franja_tancada_si_menys_de_la_meitat_obren():
    horaris = [_dilluns(540, 1200), _dilluns(600, 1200), _dilluns(600, 1200)]
    resultat = calcular_horari_tipic(horaris)
    assert _del_dia(resultat, 1) == [(600, 1200)]


def test_dia_sense_cap_local_obert_queda_tancat():
    resultat = calcular_horari_tipic([_dilluns(540, 1200)])
    assert _del_dia(resultat, 2) == []
    assert _del_dia(resultat, 7) == []


def test_horari_fins_a_mitjanit_acaba_a_1440():
    resultat = calcular_horari_tipic([_dilluns(1200, 1440)])
    assert _del_dia(resultat, 1) == [(1200, 1440)]


def test_dos_trams_separats_generen_dos_intervals():
    horari = (Interval(1, 540, 840), Interval(1, 960, 1200))
    resultat = calcular_horari_tipic([horari])
    assert _del_dia(resultat, 1) == [(540, 840), (960, 1200)]


def test_amb_prou_mostres_es_fa_servir_l_horari_de_les_dades():
    horaris = [_dilluns(540, 1200)] * MINIM_MOSTRES
    intervals, font, mostres = triar_horari_categoria("restaurant", horaris)
    assert font == FONT_DADES
    assert mostres == MINIM_MOSTRES
    assert _del_dia(intervals, 1) == [(540, 1200)]


def test_amb_poques_mostres_es_fa_servir_la_taula_de_respatller():
    horaris = [_dilluns(540, 1200)] * (MINIM_MOSTRES - 1)
    intervals, font, mostres = triar_horari_categoria("restaurant", horaris)
    assert font == FONT_RESPATLLER
    assert mostres == MINIM_MOSTRES - 1
    assert intervals == HORARI_DEFECTE["restaurant"]


def test_sense_cap_mostra_es_fa_servir_el_respatller():
    intervals, font, mostres = triar_horari_categoria("museu", [])
    assert font == FONT_RESPATLLER
    assert mostres == 0
    assert intervals == HORARI_DEFECTE["museu"]


def test_el_respatller_cobreix_totes_les_categories():
    assert set(HORARI_DEFECTE) == set(DURADA_PER_CATEGORIA)


def test_els_intervals_del_respatller_son_valids():
    for categoria, intervals in HORARI_DEFECTE.items():
        assert intervals, categoria
        for interval in intervals:
            assert 1 <= interval.dia <= 7, categoria
            assert 0 <= interval.inici < interval.fi <= 1440, categoria