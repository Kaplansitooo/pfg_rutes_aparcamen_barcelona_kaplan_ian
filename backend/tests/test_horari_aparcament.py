from app.algorismes.horari_aparcament import intervals_24h, llegir_horari_municipal
from app.models.aparcament import Interval


def test_obert_24h_dona_tots_els_dies_complets():
    intervals = llegir_horari_municipal(True, "qualsevol text")
    assert intervals == intervals_24h()
    assert len(intervals) == 7
    assert all(i.inici == 0 and i.fi == 1440 for i in intervals)


def test_dilluns_a_divendres():
    intervals = llegir_horari_municipal(False, "De dilluns a divendres de 07:00 h a 23:00 h")
    assert intervals == tuple(Interval(d, 420, 1380) for d in range(1, 6))


def test_excepte_festius_i_majuscules():
    intervals = llegir_horari_municipal(
        False, "De dilluns a divendres excepte festius de 06:00 h a 22:00 h"
    )
    assert intervals == tuple(Interval(d, 360, 1320) for d in range(1, 6))


def test_dissabtes_inclosos():
    intervals = llegir_horari_municipal(False, "de dilluns a dissabtes de 08:00 h a 22:00 h")
    assert {i.dia for i in intervals} == {1, 2, 3, 4, 5, 6}


def test_text_buit_o_desconegut():
    assert llegir_horari_municipal(False, None) is None
    assert llegir_horari_municipal(False, "") is None
    assert llegir_horari_municipal(False, "Consulteu l'horari al web") is None


def test_hores_invalides_o_nocturnes():
    assert llegir_horari_municipal(False, "De dilluns a divendres de 22:00 h a 02:00 h") is None
    assert llegir_horari_municipal(False, "De dilluns a divendres de 08:70 h a 20:00 h") is None
