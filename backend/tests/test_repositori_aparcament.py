from app.models.aparcament import EstatAparcament
from app.repositoris.repositori_aparcaments import (
    candidat_des_de_fila,
    reserva_municipal_des_de_fila,
    reserva_osm_des_de_fila,
    unir_reserves,
)


def _fila_tram(**canvis):
    fila = {
        "id_tram": 7,
        "tipus": "VM",
        "places": 12,
        "suspitos": False,
        "distancia_m": 85.5,
        "latitud": 41.4,
        "longitud": 2.17,
        "id_horari": 1,
        "inclus_festius": 0,
        "parquing_sols_dins_horari": 0,
        "especial": False,
        "intervals": [{"dia": 1, "inici": 480, "fi": 1200}],
        "tipus_fraccio": 1,
        "temps_maxim": 2.0,
        "import_fraccio": 2.0,
        "import_maxim": 10.0,
    }
    fila.update(canvis)
    return fila


def _fila_municipal(**canvis):
    fila = {
        "id": "a1",
        "nom": "Parking Plaça",
        "latitud": 41.4,
        "longitud": 2.17,
        "obert_24h": True,
        "horari_text": "Tots els dies de 00:00 h a 24:00 h",
        "distancia_m": 200.0,
    }
    fila.update(canvis)
    return fila


def _fila_osm(**canvis):
    fila = {
        "osm_id": 99,
        "name": "Pàrquing OSM",
        "fee": "yes",
        "opening_hours": "24/7",
        "capacity_num": 120.0,
        "latitud": 41.4,
        "longitud": 2.17,
        "distancia_m": 150.0,
    }
    fila.update(canvis)
    return fila


def test_candidat_des_de_fila_construeix_zona_i_camps():
    candidat = candidat_des_de_fila(_fila_tram())
    assert candidat.identificador == "7"
    assert candidat.places == 12
    assert candidat.distancia_desti_m == 85.5
    assert candidat.zona.tipus == "VM"
    assert candidat.zona.tarifa.import_hora == 2.0
    assert candidat.sospitos is False


def test_candidat_sense_places_te_zero():
    assert candidat_des_de_fila(_fila_tram(places=None)).places == 0


def test_reserva_municipal_24h_i_sense_tarifa():
    reserva = reserva_municipal_des_de_fila(_fila_municipal())
    assert reserva.identificador == "municipal-a1"
    assert len(reserva.horari) == 7
    assert reserva.gratuit is None


def test_reserva_municipal_sense_horari_llegible():
    reserva = reserva_municipal_des_de_fila(_fila_municipal(obert_24h=False, horari_text=None))
    assert reserva.horari is None


def test_reserva_osm_fee_i_horari():
    assert reserva_osm_des_de_fila(_fila_osm()).gratuit is False
    assert reserva_osm_des_de_fila(_fila_osm(fee="no")).gratuit is True
    assert reserva_osm_des_de_fila(_fila_osm(fee="Mo-Fr 08:00-20:00")).gratuit is None
    assert reserva_osm_des_de_fila(_fila_osm(opening_hours=None)).horari is None
    assert reserva_osm_des_de_fila(_fila_osm(capacity_num=None)).places is None


def test_unir_reserves_treu_osm_duplicats_a_menys_de_50_m():
    municipal = reserva_municipal_des_de_fila(_fila_municipal())
    duplicat = reserva_osm_des_de_fila(_fila_osm(latitud=41.40010))
    diferent = reserva_osm_des_de_fila(_fila_osm(osm_id=100, latitud=41.4100))
    unides = unir_reserves([municipal], [duplicat, diferent])
    assert [r.identificador for r in unides] == ["municipal-a1", "osm-100"]


def test_estat_inicial_del_candidat_es_evaluable():
    from app.algorismes.cost_aparcament import avaluar_aparcament
    from datetime import datetime

    candidat = candidat_des_de_fila(_fila_tram())
    resultat = avaluar_aparcament(candidat.zona, datetime(2026, 12, 28, 10, 0), 60)
    assert resultat.estat == EstatAparcament.PAGAMENT




def test_el_candidat_porta_l_adreca_i_la_forma_del_tram():
    linia = {"type": "MultiLineString", "coordinates": [[[2.17, 41.4], [2.171, 41.401]]]}
    candidat = candidat_des_de_fila(_fila_tram(adreca="ALI BEI, 42, C", linia=linia))
    assert candidat.adreca == "ALI BEI, 42, C"
    assert candidat.linia == linia
