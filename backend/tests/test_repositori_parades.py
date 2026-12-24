from decimal import Decimal

from app.models.aparcament import Interval
from app.models.parada import FontHorari
from app.repositoris.repositori_parades import (
    establiment_des_de_fila,
    gasolinera_des_de_fila,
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