import pytest

from app.models.ruta_guia import FONT_GOOGLE, FONT_ORS, FONT_RECTA
from app.serveis.ruta_guia import (
    ErrorProveidor,
    decodificar_polilinia,
    obtenir_ruta_guia,
    proveidor_google,
    proveidor_ors,
    proveidors_des_de_entorn,
)

ORIGEN = (41.3870, 2.1700)
DESTI = (41.4036, 2.1744)
RESPOSTA_ORS = {"features": [{"geometry": {"coordinates": [[2.1700, 41.3870], [2.1720, 41.3950], [2.1744, 41.4036]]}}]}
RESPOSTA_GOOGLE = {"routes": [{"polyline": {"encodedPolyline": "ipkcFfichVnP@j@BLoFVwM{E?"}}]}


def _enviar_fals(resposta, registre=None):
    def enviar(url, cos, capcaleres, temps_limit):
        if registre is not None:
            registre.append((url, cos, capcaleres, temps_limit))
        return resposta

    return enviar


def _proveidor_que_falla(nom):
    def proveidor(origen, desti):
        raise TimeoutError(nom)

    return proveidor


def _proveidor_que_funciona(font):
    def proveidor(origen, desti):
        from app.models.ruta_guia import RutaGuia

        return RutaGuia((origen, desti), font)

    return proveidor


def test_decodificar_polilinia_exemple_conegut():
    punts = decodificar_polilinia("_p~iF~ps|U_ulLnnqC_mqNvxq`@")
    esperats = [(38.5, -120.2), (40.7, -120.95), (43.252, -126.453)]
    assert len(punts) == 3
    for obtingut, esperat in zip(punts, esperats):
        assert obtingut == pytest.approx(esperat, abs=1e-5)


def test_decodificar_polilinia_buida_no_te_punts():
    assert decodificar_polilinia("") == ()


def test_ors_converteix_lon_lat_en_lat_lon():
    ruta = proveidor_ors("clau", enviar=_enviar_fals(RESPOSTA_ORS))(ORIGEN, DESTI)
    assert ruta.font == FONT_ORS
    assert ruta.punts[0] == (41.3870, 2.1700)
    assert ruta.punts[-1] == (41.4036, 2.1744)


def test_ors_envia_coordenades_en_ordre_lon_lat_i_la_clau():
    registre = []
    proveidor_ors("clau-ors", temps_limit=2.5, enviar=_enviar_fals(RESPOSTA_ORS, registre))(ORIGEN, DESTI)
    url, cos, capcaleres, temps_limit = registre[0]
    assert cos["coordinates"] == [[2.1700, 41.3870], [2.1744, 41.4036]]
    assert capcaleres["Authorization"] == "clau-ors"
    assert temps_limit == 2.5
    assert "openrouteservice" in url


def test_ors_amb_resposta_sense_geometria_es_error():
    with pytest.raises(ErrorProveidor):
        proveidor_ors("clau", enviar=_enviar_fals({"features": []}))(ORIGEN, DESTI)


def test_ors_amb_un_sol_punt_es_error():
    resposta = {"features": [{"geometry": {"coordinates": [[2.17, 41.38]]}}]}
    with pytest.raises(ErrorProveidor):
        proveidor_ors("clau", enviar=_enviar_fals(resposta))(ORIGEN, DESTI)


def test_google_decodifica_la_polilinia():
    ruta = proveidor_google("clau", enviar=_enviar_fals(RESPOSTA_GOOGLE))(ORIGEN, DESTI)
    assert ruta.font == FONT_GOOGLE
    assert len(ruta.punts) >= 2
    assert ruta.punts[0] == pytest.approx((37.41973, -122.08278), abs=5e-4)


def test_google_envia_clau_mascara_i_coordenades():
    registre = []
    proveidor_google("clau-google", enviar=_enviar_fals(RESPOSTA_GOOGLE, registre))(ORIGEN, DESTI)
    url, cos, capcaleres, _ = registre[0]
    assert capcaleres["X-Goog-Api-Key"] == "clau-google"
    assert capcaleres["X-Goog-FieldMask"] == "routes.polyline.encodedPolyline"
    assert cos["origin"]["location"]["latLng"] == {"latitude": 41.3870, "longitude": 2.1700}
    assert cos["travelMode"] == "DRIVE"
    assert "routes.googleapis.com" in url


def test_google_amb_resposta_buida_es_error():
    with pytest.raises(ErrorProveidor):
        proveidor_google("clau", enviar=_enviar_fals({}))(ORIGEN, DESTI)


def test_cascada_usa_el_primer_proveidor_si_funciona():
    proveidors = [("ors", _proveidor_que_funciona(FONT_ORS)), ("google", _proveidor_que_funciona(FONT_GOOGLE))]
    assert obtenir_ruta_guia(ORIGEN, DESTI, proveidors).font == FONT_ORS


def test_cascada_passa_al_segon_si_el_primer_falla():
    proveidors = [("ors", _proveidor_que_falla("ors")), ("google", _proveidor_que_funciona(FONT_GOOGLE))]
    ruta = obtenir_ruta_guia(ORIGEN, DESTI, proveidors)
    assert ruta.font == FONT_GOOGLE


def test_cascada_cau_a_la_linia_recta_si_tots_fallen_i_registra_els_intents():
    proveidors = [("ors", _proveidor_que_falla("ors")), ("google", _proveidor_que_falla("google"))]
    ruta = obtenir_ruta_guia(ORIGEN, DESTI, proveidors)
    assert ruta.font == FONT_RECTA
    assert ruta.punts == (ORIGEN, DESTI)
    assert ruta.intents == ("ors: TimeoutError", "google: TimeoutError")


def test_cascada_sense_proveidors_es_linia_recta_sense_intents():
    ruta = obtenir_ruta_guia(ORIGEN, DESTI, [])
    assert ruta.font == FONT_RECTA
    assert ruta.intents == ()


def test_cascada_no_crida_proveidors_si_origen_i_desti_son_molt_a_prop():
    desti_proper = (41.3871, 2.1701)
    ruta = obtenir_ruta_guia(ORIGEN, desti_proper, [("ors", _proveidor_que_falla("ors"))])
    assert ruta.font == FONT_RECTA
    assert ruta.intents == ()


def test_els_missatges_d_error_no_contenen_la_clau():
    def proveidor(origen, desti):
        raise RuntimeError("clau-secreta")

    ruta = obtenir_ruta_guia(ORIGEN, DESTI, [("ors", proveidor)])
    assert all("clau-secreta" not in intent for intent in ruta.intents)


def test_proveidors_des_de_entorn_respecta_l_ordre_ors_google():
    proveidors = proveidors_des_de_entorn({"ORS_API_KEY": "a", "GOOGLE_ROUTES_API_KEY": "b"})
    assert [nom for nom, _ in proveidors] == ["ors", "google"]


def test_proveidors_des_de_entorn_ignora_les_claus_absents():
    assert proveidors_des_de_entorn({}) == []
    assert [n for n, _ in proveidors_des_de_entorn({"GOOGLE_ROUTES_API_KEY": "b"})] == ["google"]


def test_els_errors_http_registren_el_codi_d_estat_sense_el_missatge():
    from urllib.error import HTTPError

    def falla(origen, desti):
        raise HTTPError("https://exemple/clau-secreta", 403, "Forbidden clau-secreta", {}, None)

    ruta = obtenir_ruta_guia(ORIGEN, DESTI, [("ors", falla)])
    assert ruta.intents == ("ors: HTTPError 403",)


def test_els_errors_de_xarxa_registren_el_tipus_del_motiu():
    import ssl
    from urllib.error import URLError

    def falla(origen, desti):
        raise URLError(ssl.SSLCertVerificationError("secret"))

    ruta = obtenir_ruta_guia(ORIGEN, DESTI, [("ors", falla)])
    assert ruta.intents == ("ors: URLError (SSLCertVerificationError)",)