import json
from datetime import datetime

from app.algorismes.planificacio_parades import Punt
from app.models.aparcament import Interval
from app.models.circuit import ParkingReserva
from app.models.localitzacio import FONT_CARRER, LlocTrobat, ResultatLocalitzacio
from app.models.parada import Establiment, FontHorari, HorariEstabliment
from app.rutes_api.ruta import resposta_json
from app.serveis.calcul_ruta import Dependencies, calcular_ruta

ARA = datetime(2026, 12, 28, 11, 0)
UBICACIO = Punt(41.3870, 2.1700)
SEMPRE = tuple(Interval(dia, 0, 1440) for dia in range(1, 8))
OBERT = HorariEstabliment(SEMPRE, FontHorari.REAL)
TANCAT = HorariEstabliment((), FontHorari.REAL)
ESPANYA = LlocTrobat("Plaça d'Espanya", 41.3749, 2.1485, FONT_CARRER, 1.0)
MALLORCA = LlocTrobat("Carrer de Mallorca", 41.4032, 2.1748, FONT_CARRER, 1.0)
LLOCS = {"Plaça d'Espanya": ESPANYA, "Carrer de Mallorca 401": MALLORCA}


def _farmacia(horari=OBERT):
    return Establiment("f1", "Farmàcia Central", "farmacia", 41.3810, 2.1600, horari)


def _reserva():
    return ParkingReserva("p1", "Parking Espanya", "municipal", 41.3752, 2.1490, 50.0, SEMPRE, False)


def _dades(**canvis):
    parada = {"categoria": "farmacia", "nom": None, "durada_min": None}
    return {"desti_text": "Plaza España", "desti_nom_oficial": "Plaça d'Espanya", "parades": [parada], **canvis}


def _calcular(dades, ubicacio=UBICACIO, farmacia=None, amb_aparcament=True, llm=None, registre=None):
    def reserves(latitud, longitud):
        if registre is not None:
            registre.append((latitud, longitud))
        return [_reserva()]

    dependencies = Dependencies(
        proveidors_llm=[("groq", llm or (lambda instruccions, frase: dades))],
        localitzar_lloc=lambda text: ResultatLocalitzacio(LLOCS.get(text)),
        proveidors_guia=[],
        candidats_parades=lambda categoria, ruta, marge: [farmacia or _farmacia()],
        candidats_aparcament=lambda latitud, longitud, radi: [],
        reserves=reserves,
    )
    return calcular_ruta("frase", ubicacio, ARA, dependencies, amb_aparcament)


def _codis(resultat):
    return [avis.codi for avis in resultat.avisos]


def test_de_la_frase_als_enllacos():
    resultat = _calcular(_dades())
    assert resultat.estat == "ok"
    assert [p.establiment.nom for p in resultat.planificacio.pla.parades] == ["Farmàcia Central"]
    assert resultat.circuit.reserva.nom == "Parking Espanya"
    assert len(resultat.enllacos) == 1
    assert "destination=41.375200%2C2.149000" in resultat.enllacos[0].url


def test_amb_la_ubicacio_del_mobil_l_enllac_no_porta_origen():
    assert "origin=" not in _calcular(_dades()).enllacos[0].url


def test_amb_un_origen_escrit_l_enllac_el_porta_i_no_cal_ubicacio():
    dades = _dades(origen_text="calle Mallorca 401", origen_nom_oficial="Carrer de Mallorca 401")
    resultat = _calcular(dades, ubicacio=None)
    assert resultat.estat == "ok"
    assert "origin=41.403200%2C2.174800" in resultat.enllacos[0].url


def test_sense_origen_ni_ubicacio_es_demana_l_origen():
    resultat = _calcular(_dades(), ubicacio=None)
    assert (resultat.estat, resultat.falta) == ("falta_informacio", ("origen",))
    assert _codis(resultat) == ["falta_origen"]
    assert resultat.enllacos == ()


def test_una_ubicacio_fora_de_barcelona_avisa():
    resultat = _calcular(_dades(), ubicacio=Punt(41.98, 2.82))
    assert (resultat.estat, resultat.falta) == ("falta_informacio", ("origen",))
    assert _codis(resultat) == ["origen_fora"]


def test_un_origen_escrit_que_no_existeix_nomes_falta_un_cop():
    dades = _dades(origen_text="Calle Falsa 123", origen_nom_oficial="Carrer Fals 123")
    resultat = _calcular(dades)
    assert resultat.falta == ("origen",)
    assert _codis(resultat) == ["lloc_no_trobat"]


def test_sense_desti_es_retorna_el_que_s_ha_entes():
    resultat = _calcular(_dades(desti_text=None, desti_nom_oficial=None))
    assert (resultat.estat, resultat.falta) == ("falta_informacio", ("desti",))
    assert resultat.interpretacio.peticio.parades[0].categoria == "farmacia"


def test_si_cap_llm_respon_el_servei_no_esta_disponible():
    def falla(instruccions, frase):
        raise TimeoutError

    resultat = _calcular(None, llm=falla)
    assert resultat.estat == "no_disponible"
    assert _codis(resultat) == ["interpret_no_disponible"]


def test_si_tot_es_tancat_no_hi_ha_ruta():
    resultat = _calcular(_dades(), farmacia=_farmacia(TANCAT))
    assert resultat.estat == "sense_ruta"
    assert "tot_tancat" in _codis(resultat)


def test_sense_aparcament_no_es_consulta_i_s_acaba_al_desti():
    registre = []
    resultat = _calcular(_dades(), amb_aparcament=False, registre=registre)
    assert resultat.circuit is None
    assert registre == []
    assert "destination=41.374900%2C2.148500" in resultat.enllacos[0].url


def test_la_frase_mana_sobre_el_boto_d_aparcament():
    assert _calcular(_dades(aparcament="sense"), amb_aparcament=True).circuit is None
    assert _calcular(_dades(aparcament="amb"), amb_aparcament=False).circuit is not None


def test_si_no_vol_parking_tancat_no_hi_ha_reserva():
    assert _calcular(_dades(parking_tancat="no")).circuit.reserva is None


def test_un_desti_sense_parades_tambe_funciona():
    resultat = _calcular(_dades(parades=[]))
    assert resultat.estat == "ok"
    assert resultat.planificacio.pla.parades == ()


def test_el_circuit_s_avalua_a_l_hora_d_arribada_i_no_a_l_actual():
    resultat = _calcular(_dades(arribada="2026-12-29T09:00"))
    assert abs((resultat.planificacio.pla.arribada_desti - datetime(2026, 12, 29, 9, 0)).total_seconds()) <= 60


def test_la_resposta_es_pot_convertir_a_json_i_te_el_que_necessita_el_frontend():
    resposta = json.loads(json.dumps(resposta_json(_calcular(_dades()))))
    assert resposta["estat"] == "ok"
    assert resposta["entes"]["desti"]["nom"] == "Plaça d'Espanya"
    assert resposta["ruta"]["parades"][0]["nom"] == "Farmàcia Central"
    assert resposta["ruta"]["sortida"] == "2026-12-28T11:00"
    assert resposta["aparcament"]["reserva"]["nom"] == "Parking Espanya"
    assert resposta["enllacos"][0]["url"].startswith("https://www.google.com/maps/dir/")


def test_la_resposta_incompleta_diu_que_falta_i_no_porta_ruta():
    resposta = resposta_json(_calcular(_dades(), ubicacio=None))
    assert resposta["falta"] == ["origen"]
    assert resposta["ruta"] is None
    assert resposta["aparcament"] is None
    assert resposta["enllacos"] == []

def test_els_enllacos_mostren_la_ruta_sencera_abans_de_navegar():
    assert all("dir_action" not in enllac.url for enllac in _calcular(_dades()).enllacos)