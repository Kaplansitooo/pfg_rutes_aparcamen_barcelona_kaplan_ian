from datetime import datetime

from app.algorismes.obertura import dia_efectiu, esta_obert, marge_dins_interval
from app.models.aparcament import Interval

HORARI_LABORABLE = (
    Interval(1, 540, 840),
    Interval(1, 960, 1200),
    Interval(2, 540, 1200),
)


def test_obert_dins_d_un_interval():
    assert esta_obert(HORARI_LABORABLE, datetime(2026, 12, 14, 10, 0)) is True


def test_tancat_entre_dos_intervals_del_mateix_dia():
    assert esta_obert(HORARI_LABORABLE, datetime(2026, 12, 14, 14, 30)) is False


def test_l_hora_d_inici_compta_com_a_obert():
    assert esta_obert(HORARI_LABORABLE, datetime(2026, 12, 14, 9, 0)) is True


def test_l_hora_de_fi_compta_com_a_tancat():
    assert esta_obert(HORARI_LABORABLE, datetime(2026, 12, 14, 14, 0)) is False


def test_dia_sense_cap_interval_esta_tancat():
    assert esta_obert(HORARI_LABORABLE, datetime(2026, 12, 16, 10, 0)) is False


def test_horari_buit_sempre_tancat():
    assert esta_obert((), datetime(2026, 12, 14, 10, 0)) is False


def test_obert_les_24_hores_fins_l_ultim_minut():
    tot_el_dia = tuple(Interval(dia, 0, 1440) for dia in range(1, 8))
    assert esta_obert(tot_el_dia, datetime(2026, 12, 20, 23, 59)) is True
    assert esta_obert(tot_el_dia, datetime(2026, 12, 20, 0, 0)) is True


def test_dia_efectiu_d_un_dia_normal_es_el_dia_de_la_setmana():
    assert dia_efectiu(datetime(2026, 12, 14, 10, 0)) == 1
    assert dia_efectiu(datetime(2026, 12, 19, 10, 0)) == 6


def test_un_festiu_es_tracta_com_un_diumenge():
    assert dia_efectiu(datetime(2026, 12, 25, 10, 0)) == 7


def test_festiu_amb_horari_que_no_cobreix_el_diumenge_esta_tancat():
    horari_dilluns_a_dissabte = tuple(Interval(dia, 540, 1200) for dia in range(1, 7))
    assert esta_obert(horari_dilluns_a_dissabte, datetime(2026, 12, 25, 10, 0)) is False


def test_festiu_amb_horari_que_cobreix_el_diumenge_esta_obert():
    tots_els_dies = tuple(Interval(dia, 540, 1200) for dia in range(1, 8))
    assert esta_obert(tots_els_dies, datetime(2026, 12, 25, 10, 0)) is True


def test_marge_dins_interval_es_la_distancia_a_la_vora_mes_propera():
    assert marge_dins_interval(HORARI_LABORABLE, datetime(2026, 12, 14, 10, 0)) == 60
    assert marge_dins_interval(HORARI_LABORABLE, datetime(2026, 12, 14, 12, 0)) == 120


def test_marge_dins_interval_a_l_hora_d_inici_es_zero():
    assert marge_dins_interval(HORARI_LABORABLE, datetime(2026, 12, 14, 9, 0)) == 0


def test_marge_dins_interval_tancat_es_none():
    assert marge_dins_interval(HORARI_LABORABLE, datetime(2026, 12, 14, 14, 30)) is None


def test_marge_dins_interval_dia_sense_horari_es_none():
    assert marge_dins_interval(HORARI_LABORABLE, datetime(2026, 12, 16, 10, 0)) is None