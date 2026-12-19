import pytest

from app.algorismes import distancia_temps
from app.algorismes.distancia_temps import (
    desviacio_minuts,
    distancia_recta_km,
    temps_minuts,
)
from app.models.geografia import Punt

PLACA_CATALUNYA = Punt(41.3879, 2.1700)
SAGRADA_FAMILIA = Punt(41.4036, 2.1744)


def test_distancia_recta_mateix_punt_zero():
    assert distancia_recta_km(PLACA_CATALUNYA, PLACA_CATALUNYA) == 0.0


def test_distancia_recta_es_simetrica():
    anada = distancia_recta_km(PLACA_CATALUNYA, SAGRADA_FAMILIA)
    tornada = distancia_recta_km(SAGRADA_FAMILIA, PLACA_CATALUNYA)
    assert anada == pytest.approx(tornada)


def test_distancia_recta_placa_catalunya_sagrada_familia():
    distancia = distancia_recta_km(PLACA_CATALUNYA, SAGRADA_FAMILIA)
    assert distancia == pytest.approx(1.78, abs=0.01)


def test_distancia_recta_un_grau_latitud():
    assert distancia_recta_km(Punt(41.0, 2.0), Punt(42.0, 2.0)) == pytest.approx(111.19, abs=0.05)


def test_temps_placa_catalunya_sagrada_familia():
    assert temps_minuts(PLACA_CATALUNYA, SAGRADA_FAMILIA) == pytest.approx(6.96, abs=0.05)


def test_temps_usa_velocitat_mitjana(monkeypatch):
    monkeypatch.setattr(distancia_temps, "FACTOR_CIRCUITOSITAT", 1.0)
    monkeypatch.setattr(distancia_temps, "VELOCITAT_MITJANA_KMH", 60.0)
    assert temps_minuts(Punt(41.0, 2.0), Punt(42.0, 2.0)) == pytest.approx(111.19, abs=0.05)


def test_desviacio_parada_sobre_cami_es_zero():
    origen = Punt(41.0, 2.0)
    parada = Punt(41.01, 2.0)
    desti = Punt(41.02, 2.0)
    assert desviacio_minuts(origen, parada, desti) == pytest.approx(0.0, abs=1e-6)


def test_desviacio_parada_fora_cami_es_positiva():
    parada = Punt(41.3950, 2.1600)
    assert desviacio_minuts(PLACA_CATALUNYA, parada, SAGRADA_FAMILIA) == pytest.approx(3.51, abs=0.05)


def test_desviacio_parada_a_origen_zero():
    assert desviacio_minuts(PLACA_CATALUNYA, PLACA_CATALUNYA, SAGRADA_FAMILIA) == pytest.approx(0.0, abs=1e-9)


@pytest.mark.parametrize("latitud, longitud", [(41.40, 2.10), (41.35, 2.25), (41.45, 2.17), (41.30, 2.05)])
def test_desviacio_mai_negativa(latitud, longitud):
    parada = Punt(latitud, longitud)
    assert desviacio_minuts(PLACA_CATALUNYA, parada, SAGRADA_FAMILIA) >= -1e-9