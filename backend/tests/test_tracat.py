from app.models.ruta_guia import FONT_ORS, FONT_RECTA, Tracat
from app.rutes_api.ruta import _tracat_json
from app.serveis.ruta_guia import dibuixant_des_de_entorn, dibuixant_ors, obtenir_tracat

PARADES = [(41.3870, 2.1700), (41.3950, 2.1720), (41.4036, 2.1744)]
COORDENADES = [[2.1700, 41.3870], [2.1710, 41.3900], [2.1720, 41.3950], [2.1744, 41.4036]]


def _resposta(talls):
    return {"features": [{"geometry": {"coordinates": COORDENADES}, "properties": {"way_points": talls}}]}


def _dibuixant(talls, enviats=None):
    def enviar(url, cos, capcaleres, temps_limit):
        if enviats is not None:
            enviats.append(cos)
        return _resposta(talls)

    return dibuixant_ors("clau", enviar=enviar)


def test_envia_totes_les_parades_en_ordre_i_en_lon_lat():
    enviats = []
    _dibuixant([0, 2, 3], enviats)(PARADES)
    assert enviats == [{"coordinates": [[2.1700, 41.3870], [2.1720, 41.3950], [2.1744, 41.4036]]}]


def test_retorna_els_punts_i_on_cau_cada_parada():
    tracat = obtenir_tracat(PARADES, _dibuixant([0, 2, 3]))
    assert tracat.font == FONT_ORS
    assert tracat.punts[1] == (41.3900, 2.1710)
    assert tracat.talls == (0, 2, 3)


def test_si_falten_parades_dibuixa_linies_rectes():
    tracat = obtenir_tracat(PARADES, _dibuixant([0, 3]))
    assert tracat == Tracat(tuple(PARADES), (0, 1, 2), FONT_RECTA)


def test_si_ors_falla_dibuixa_linies_rectes():
    def dibuixar(parades):
        raise TimeoutError

    assert obtenir_tracat(PARADES, dibuixar).font == FONT_RECTA


def test_sense_clau_dibuixa_linies_rectes():
    assert dibuixant_des_de_entorn({}) is None
    assert obtenir_tracat(PARADES, None).font == FONT_RECTA


def test_un_sol_punt_no_te_tracat():
    assert obtenir_tracat(PARADES[:1], None) is None
    assert _tracat_json(None) is None


def test_el_json_porta_lon_lat_amb_cinc_decimals():
    tracat = Tracat(((41.38701234, 2.17001234), (41.4, 2.17)), (0, 1), FONT_ORS)
    assert _tracat_json(tracat) == {"punts": [[2.17001, 41.38701], [2.17, 41.4]], "talls": [0, 1], "font": "ors"}