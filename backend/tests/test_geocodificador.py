from urllib.parse import parse_qs, urlparse

import pytest

from app.models.localitzacio import FONT_ADRECA, FONT_CARRER, FONT_GEO_ORS, FONT_LLOC, LlocTrobat
from app.serveis.geocodificador import (
    ErrorGeocodificador,
    _url_ors,
    cercador_ors,
    cercador_ors_des_de_entorn,
    lloc_des_de_resposta_ors,
    localitzar,
)


def _osm(candidats):
    crides = []

    def cercar(tokens, numero):
        crides.append((tokens, numero))
        return candidats

    cercar.crides = crides
    return cercar


def _resposta_ors(lon=2.1744, lat=41.4036, **propietats):
    return {
        "features": [
            {
                "geometry": {"coordinates": [lon, lat]},
                "properties": propietats or {"name": "Basílica de la Sagrada Família"},
            }
        ]
    }


def test_coincidencia_exacta_a_osm_no_crida_ors_ni_avisa():
    cercar_osm = _osm([LlocTrobat("Carrer de Mallorca", 41.39, 2.16, FONT_ADRECA)])
    crides_ors = []
    resultat = localitzar("Carrer de Mallorca 401", cercar_osm, lambda t: crides_ors.append(t))
    assert resultat.lloc.nom == "Carrer de Mallorca"
    assert resultat.avisos == ()
    assert crides_ors == []
    assert cercar_osm.crides == [(("mallorca",), "401")]


def test_coincidencia_parcial_segura_porta_avis_dinterpretacio():
    cercar_osm = _osm([LlocTrobat("Museu Picasso Barcelona Gotic", 41.385, 2.181, FONT_LLOC)])
    resultat = localitzar("Museu Picasso Barcelona", cercar_osm)
    assert resultat.lloc.nom == "Museu Picasso Barcelona Gotic"
    assert [a.codi for a in resultat.avisos] == ["lloc_interpretat"]


def test_coincidencia_poc_fiable_sense_ors_es_usa_amb_avis_de_dubte():
    cercar_osm = _osm([LlocTrobat("Hotel Arts Barcelona", 41.386, 2.196, FONT_LLOC)])
    resultat = localitzar("Hotel Arts", cercar_osm)
    assert resultat.lloc.nom == "Hotel Arts Barcelona"
    assert [a.codi for a in resultat.avisos] == ["lloc_dubtos"]


def test_sense_resultats_osm_usa_ors_amb_avis():
    ors = lambda text: LlocTrobat("Sagrada Família", 41.4036, 2.1744, FONT_GEO_ORS, 0.9)
    resultat = localitzar("Sagrada Familia", _osm([]), ors)
    assert resultat.lloc.font == FONT_GEO_ORS
    assert [a.codi for a in resultat.avisos] == ["lloc_interpretat"]


def test_empat_a_osm_va_a_ors():
    cercar_osm = _osm(
        [LlocTrobat("Mercadona", 41.40, 2.17, FONT_LLOC), LlocTrobat("Mercadona", 41.43, 2.20, FONT_LLOC)]
    )
    ors = lambda text: LlocTrobat("Mercadona Gràcia", 41.4, 2.15, FONT_GEO_ORS, 0.8)
    assert localitzar("Mercadona", cercar_osm, ors).lloc.font == FONT_GEO_ORS


def test_ors_falla_i_osm_te_alguna_cosa_dubtosa():
    cercar_osm = _osm([LlocTrobat("Basílica Sagrada Família Barcelona", 41.4036, 2.1744, FONT_LLOC)])

    def ors(text):
        raise TimeoutError("sense xarxa")

    resultat = localitzar("Sagrada Familia", cercar_osm, ors)
    assert resultat.lloc is not None
    assert [a.codi for a in resultat.avisos] == ["lloc_dubtos"]
    assert resultat.intents == ("ors: TimeoutError",)


def test_una_botiga_amb_el_nom_de_la_placa_no_guanya_a_la_placa():
    cercar_osm = _osm(
        [
            LlocTrobat("Catalunya", 41.40003, 2.19563, FONT_LLOC),
            LlocTrobat("Plaça de Catalunya", 41.3870, 2.1700, FONT_CARRER),
        ]
    )
    resultat = localitzar("Plaça Catalunya", cercar_osm)
    assert resultat.lloc.nom == "Plaça de Catalunya"
    assert resultat.avisos == ()


def test_si_nomes_hi_ha_la_botiga_es_descarta():
    cercar_osm = _osm([LlocTrobat("Catalunya", 41.40003, 2.19563, FONT_LLOC)])
    assert localitzar("Plaça Catalunya", cercar_osm).lloc is None


def test_ors_que_no_sassembla_al_text_es_descarta():
    ors = lambda text: LlocTrobat(
        "Plaça de les Madres de la Plaza de Mayo", 41.42938, 2.21825, FONT_GEO_ORS
    )
    assert localitzar("Plaza España", _osm([]), ors).lloc is None


def test_osm_dubtos_guanya_a_un_ors_que_no_sassembla():
    cercar_osm = _osm([LlocTrobat("Hotel Arts Barcelona", 41.386, 2.196, FONT_LLOC)])
    ors = lambda text: LlocTrobat("Una altra cosa", 41.40, 2.10, FONT_GEO_ORS)
    assert localitzar("Hotel Arts", cercar_osm, ors).lloc.nom == "Hotel Arts Barcelona"


def test_res_trobat_enlloc_dona_cap_lloc():
    resultat = localitzar("xyzzy", _osm([]), lambda text: None)
    assert resultat.lloc is None


def test_text_sense_tokens_significatius_no_cerca_enlloc():
    cercar_osm = _osm([LlocTrobat("X", 41.4, 2.17, FONT_LLOC)])
    crides_ors = []
    resultat = localitzar("el carrer de la", cercar_osm, lambda t: crides_ors.append(t))
    assert resultat.lloc is None
    assert cercar_osm.crides == []
    assert crides_ors == []


def test_ors_resposta_valida_dins_barcelona():
    lloc = lloc_des_de_resposta_ors(_resposta_ors())
    assert lloc.nom == "Basílica de la Sagrada Família"
    assert (lloc.latitud, lloc.longitud) == (41.4036, 2.1744)


def test_ors_una_adreca_sense_nom_usa_carrer_i_numero():
    resposta = _resposta_ors(street="Carrer de Mallorca", housenumber="401")
    assert lloc_des_de_resposta_ors(resposta).nom == "Carrer de Mallorca 401"


def test_ors_descarta_sense_nom_i_fora_de_barcelona():
    assert lloc_des_de_resposta_ors(_resposta_ors(osm_key="place")) is None
    assert lloc_des_de_resposta_ors(_resposta_ors(lon=-3.70, lat=40.41)) is None


def test_ors_resposta_malformada_dona_error():
    with pytest.raises(ErrorGeocodificador):
        lloc_des_de_resposta_ors({"features": [{"geometry": {}}]})


def test_url_ors_limita_a_barcelona():
    parametres = parse_qs(urlparse(_url_ors("Sagrada Familia")).query)
    assert parametres["q"] == ["Sagrada Familia"]
    assert parametres["bbox"] == ["2.05,41.32,2.23,41.47"]
    assert "lat" in parametres and "lon" in parametres


def test_cercador_ors_envia_la_clau_a_la_capcalera():
    rebut = {}

    def enviar(url, capcaleres, temps_limit):
        rebut.update(url=url, capcaleres=capcaleres)
        return _resposta_ors()

    lloc = cercador_ors("clau-de-prova", enviar=enviar)("Sagrada Familia")
    assert lloc is not None
    assert rebut["capcaleres"] == {"Authorization": "clau-de-prova"}


def test_cercador_des_de_entorn():
    assert cercador_ors_des_de_entorn({}) is None
    assert cercador_ors_des_de_entorn({"ORS_API_KEY": "x"}) is not None

def test_una_estacio_es_busca_nomes_entre_estacions_i_sense_les_paraules_generiques():
    crides = []

    def ors(consulta, nomes_estacions=False):
        crides.append((consulta, nomes_estacions))
        return LlocTrobat("Passeig de Gràcia", 41.3920, 2.1650, FONT_GEO_ORS)

    cercar_osm = _osm([LlocTrobat("Gràcia", 41.40, 2.15, FONT_LLOC)])
    resultat = localitzar("Estació de tren de Passeig de Gràcia", cercar_osm, ors)
    assert crides == [("passeig de gracia", True)]
    assert cercar_osm.crides == []
    assert resultat.lloc.nom == "Estació Passeig de Gràcia"
    assert [a.codi for a in resultat.avisos] == ["lloc_interpretat"]


def test_l_estacio_de_sants_es_reconeix_encara_que_es_digui_barcelona_sants():
    ors = lambda consulta, nomes_estacions=False: LlocTrobat("Barcelona-Sants", 41.3790, 2.1400, FONT_GEO_ORS)
    assert localitzar("Estació de Sants", _osm([]), ors).lloc.nom == "Estació Barcelona-Sants"


def test_si_no_es_troba_l_estacio_es_fa_la_cerca_normal():
    def ors(consulta, nomes_estacions=False):
        return None if nomes_estacions else LlocTrobat("Estació del Nord", 41.3945, 2.1830, FONT_GEO_ORS)

    assert localitzar("Estació del Nord", _osm([]), ors).lloc.nom == "Estació del Nord"


def test_url_ors_filtra_per_estacions():
    assert parse_qs(urlparse(_url_ors("sants", True)).query)["osm_tag"] == ["railway:station"]
    assert "osm_tag" not in _url_ors("sants")