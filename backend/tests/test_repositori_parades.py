from decimal import Decimal

from app.models.aparcament import Interval
from app.models.parada import FontHorari
from app.models.ruta_guia import FONT_ORS, FONT_RECTA, RutaGuia
from app.repositoris.repositori_parades import (
    establiment_des_de_fila,
    gasolinera_des_de_fila,
    linia_wkt,
)

HORARI_TIPIC = {
    "farmacia": (Interval(1, 540, 1260),),
    "gasolinera": (Interval(1, 360, 1320),),
}


def _fila_establiment(**canvis):
    fila = {
        "identificador": "123-point",
        "nom": "Farmàcia Gràcia",
        "categoria": "farmacia",
        "horari_osm": "Mo-Fr 09:00-21:00",
        "latitud": 41.40,
        "longitud": 2.15,
    }
    fila.update(canvis)
    return fila


def _fila_gasolinera(**canvis):
    fila = {
        "identificador": "4521",
        "nom": "Repsol",
        "horari_miteco": "L-D: 24H",
        "preu_95": Decimal("1.599"),
        "preu_98": None,
        "preu_gasoil": Decimal("1.489"),
        "latitud": 41.38,
        "longitud": 2.19,
    }
    fila.update(canvis)
    return fila


def test_establiment_amb_horari_osm_valid_te_horari_real():
    establiment = establiment_des_de_fila(_fila_establiment(), HORARI_TIPIC)
    assert establiment.horari.font == FontHorari.REAL
    assert Interval(1, 540, 1260) in establiment.horari.intervals


def test_establiment_sense_horari_usa_el_tipic_com_a_aproximat():
    establiment = establiment_des_de_fila(_fila_establiment(horari_osm=None), HORARI_TIPIC)
    assert establiment.horari.font == FontHorari.APROXIMAT
    assert establiment.horari.intervals == HORARI_TIPIC["farmacia"]


def test_establiment_amb_horari_no_interpretable_usa_el_tipic():
    establiment = establiment_des_de_fila(
        _fila_establiment(horari_osm="Mo-Fr sunrise-sunset"), HORARI_TIPIC
    )
    assert establiment.horari.font == FontHorari.APROXIMAT


def test_establiment_sense_horari_ni_tipic_no_te_horari():
    establiment = establiment_des_de_fila(
        _fila_establiment(horari_osm=None, categoria="museu"), HORARI_TIPIC
    )
    assert establiment.horari is None


def test_establiment_converteix_identificador_i_coordenades():
    establiment = establiment_des_de_fila(_fila_establiment(identificador=77), HORARI_TIPIC)
    assert establiment.identificador == "77"
    assert isinstance(establiment.latitud, float)
    assert establiment.nom == "Farmàcia Gràcia"


def test_gasolinera_converteix_els_preus_a_float_i_respecta_els_absents():
    gasolinera = gasolinera_des_de_fila(_fila_gasolinera(), HORARI_TIPIC)
    assert gasolinera.preu_95 == 1.599
    assert isinstance(gasolinera.preu_95, float)
    assert gasolinera.preu_98 is None
    assert gasolinera.preu_gasoil == 1.489


def test_gasolinera_amb_horari_miteco_te_horari_real():
    gasolinera = gasolinera_des_de_fila(_fila_gasolinera(), HORARI_TIPIC)
    assert gasolinera.horari.font == FontHorari.REAL
    assert len(gasolinera.horari.intervals) == 7


def test_gasolinera_amb_horari_no_interpretable_usa_el_respatller():
    gasolinera = gasolinera_des_de_fila(_fila_gasolinera(horari_miteco="obert"), HORARI_TIPIC)
    assert gasolinera.horari.font == FontHorari.APROXIMAT
    assert gasolinera.horari.intervals == HORARI_TIPIC["gasolinera"]


def test_gasolinera_identificador_es_text():
    gasolinera = gasolinera_des_de_fila(_fila_gasolinera(identificador=4521), HORARI_TIPIC)
    assert gasolinera.identificador == "4521"


def test_linia_wkt_posa_la_longitud_abans_que_la_latitud():
    ruta = RutaGuia(((41.387, 2.17), (41.4036, 2.1744)), FONT_RECTA)
    assert linia_wkt(ruta) == "LINESTRING(2.17 41.387, 2.1744 41.4036)"


def test_linia_wkt_conserva_tots_els_punts_de_la_ruta():
    ruta = RutaGuia(((41.38, 2.17), (41.39, 2.18), (41.40, 2.19)), FONT_ORS)
    assert linia_wkt(ruta).count(",") == 2


def test_establiment_guarda_la_distancia_a_la_ruta_com_a_float():
    fila = _fila_establiment(distancia_ruta_m=Decimal("123.5"))
    assert establiment_des_de_fila(fila, HORARI_TIPIC).distancia_ruta_m == 123.5


def test_establiment_ignora_la_distancia_a_la_ruta_si_no_es_demana():
    fila = _fila_establiment(distancia_ruta_m=Decimal("123.5"))
    assert establiment_des_de_fila(fila, HORARI_TIPIC, amb_distancia_ruta=False).distancia_ruta_m is None


def test_establiment_sense_distancia_a_la_ruta_la_deixa_buida():
    assert establiment_des_de_fila(_fila_establiment(), HORARI_TIPIC).distancia_ruta_m is None


def test_gasolinera_guarda_la_distancia_a_la_ruta():
    fila = _fila_gasolinera(distancia_ruta_m=80.0)
    assert gasolinera_des_de_fila(fila, HORARI_TIPIC).distancia_ruta_m == 80.0
