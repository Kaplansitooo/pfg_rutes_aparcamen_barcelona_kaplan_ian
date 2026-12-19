import pytest

from app.algorismes import enllac_maps
from app.algorismes.enllac_maps import construir_enllac, dividir_en_trams, generar_enllacos
from app.models.geografia import Punt

def fer_punts(quantitat):
    return [Punt(41.0 + i / 100, 2.0 + i / 100) for i in range(quantitat)]

def test_enllac_dos_punts_no_waypoints():
    enllac = construir_enllac([Punt(41.0, 2.17), Punt(41.1, 2.19)])
    assert "origin=41.0%2C2.17" in enllac
    assert "destination=41.1%2C2.19" in enllac
    assert "waypoints" not in enllac
    assert "travelmode=driving" in enllac

def test_enllac_tres_intermedies_separa_barra():
    enllac = construir_enllac(fer_punts(5))
    assert "waypoints=" in enllac
    assert enllac.count("%7C") == 2

def test_enllac_cuatre_intermedies_error():
    with pytest.raises(ValueError):
        construir_enllac(fer_punts(6))

def test_enllac_massa_llarg_error():
    with pytest.raises(ValueError):
        construir_enllac(fer_punts(1))

def test_enllac_massa_llarg_error(monkeypatch):
    monkeypatch.setattr(enllac_maps, "MAXIM_CARACTERS", 20)
    with pytest.raises(ValueError):
        construir_enllac(fer_punts(2))

@pytest.mark.parametrize("n", [0, 1, 2, 3])
def test_fins_tres_intermedies_un_tram(n):
    punts = fer_punts(n+2)
    assert dividir_en_trams(punts, [1]*n) == [punts]




#test de cuatre intermedis
def test_quatre_intermedies_descarta_primera_encara_que_siguie_mes_llarga():
    punts = fer_punts(6)
    trams = dividir_en_trams(punts, [30, 5, 10 ,5])
    assert trams == [punts[:4], punts[3: ]]

def test_quatre_intermedies_descarta_ultima_encara_que_siguie_mes_llarga():
    punts = fer_punts(6)
    trams = dividir_en_trams(punts, [5, 10, 5, 30])
    assert trams == [punts[:3], punts[2: ]]

def test_quatre_intermedies_empat_talla_primera_valida():
    punts = fer_punts(6)
    trams = dividir_en_trams(punts, [10, 10, 10, 10])
    assert trams == [punts[:3], punts[2: ]]



#test de 5, 6, 7 i 8 intermedis
def test_cinc_intermedies_talla_mes_llarga():
    punts = fer_punts(7)
    trams = dividir_en_trams(punts, [10, 5, 30, 5, 10])
    assert trams == [punts[:4], punts[3: ]]

def test_sis_intermedies_nomes_pot_tallar_tercera_o_quarta():
    punts = fer_punts(8)
    trams = dividir_en_trams(punts, [5, 5, 5, 20, 5, 5])
    assert trams == [punts[:5], punts[4:]]
    trams = dividir_en_trams(punts, [5, 5, 20, 5, 5, 5])
    assert trams == [punts[:4], punts[3:]]

def test_set_intermedies_talla_sempre_quarta():
    punts = fer_punts(9)
    trams = dividir_en_trams(punts, [50, 5, 5, 5, 5, 5, 5])
    assert trams == [punts[:5], punts[4: ]]

def test_vuit_intermedies_error():
    with pytest.raises(ValueError):
        dividir_en_trams(fer_punts(10), [1]*8)



#tests de errors generals
def test_enllac_menys_de_dos_punts_error():
    with pytest.raises(ValueError):
        construir_enllac(fer_punts(1))
        
def test_durades_mida_incorrecta_error():
    with pytest.raises(ValueError):
        dividir_en_trams(fer_punts(6), [1, 2, 3])

def test_dividir_amb_menys_de_dos_punts_error():
    with pytest.raises(ValueError):
        dividir_en_trams(fer_punts(1), [])

@pytest.mark.parametrize("n", [4, 5, 6, 7])
def test_els_dos_trams_son_coherents(n):
    punts = fer_punts(n+2)
    primer, segon = dividir_en_trams(punts, [1]*n)
    assert primer[0] == punts[0]
    assert segon [-1] == punts[-1]
    assert primer[-1] == segon[0]
    assert 1 <= len(primer) - 2 <= 3
    assert 1 <= len(segon) - 2 <= 3
    assert len(primer) - 2 +1 + len(segon) - 2 == n

def test_generar_enllacos_dona_enllac_per_tram():
    assert len(generar_enllacos(fer_punts(5), [1, 2, 3])) == 1
    assert len(generar_enllacos(fer_punts(7), [10, 5, 30, 5, 10])) == 2
