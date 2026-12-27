from urllib.parse import parse_qs, urlparse

import pytest

from app.models.localitzacio import FONT_ADRECA, FONT_GEO_ORS, FONT_LLOC, LlocTrobat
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


def _resposta_ors(confianca=0.9, lon=2.1744, lat=41.4036, label="Basílica de la Sagrada Família"):
    return {
        "features": [
            {
                "geometry": {"coordinates": [lon, lat]},
                "properties": {"label": label, "confidence": confianca},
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


def test_res_trobat_enlloc_dona_cap_lloc():
    resultat = localitzar("xyzzy", _osm([]), lambda text: None)
    assert resultat.lloc is None


def test_text_sense_tokens_significatius_va_directe_a_ors():
    cercar_osm = _osm([LlocTrobat("X", 41.4, 2.17, FONT_LLOC)])
    ors = lambda text: LlocTrobat("Carrer", 41.4, 2.17, FONT_GEO_ORS, 0.9)
    resultat = localitzar("el carrer de la", cercar_osm, ors)
    assert resultat.lloc.font == FONT_GEO_ORS


def test_ors_resposta_valida_dins_barcelona():
    lloc = lloc_des_de_resposta_ors(_resposta_ors())
    assert lloc.nom == "Basílica de la Sagrada Família"
    assert (lloc.latitud, lloc.longitud) == (41.4036, 2.1744)


def test_ors_descarta_confianca_baixa_i_fora_de_barcelona():
    assert lloc_des_de_resposta_ors(_resposta_ors(confianca=0.2)) is None
    assert lloc_des_de_resposta_ors(_resposta_ors(lon=-3.70, lat=40.41)) is None


def test_ors_resposta_malformada_dona_error():
    with pytest.raises(ErrorGeocodificador):
        lloc_des_de_resposta_ors({"features": [{"geometry": {}}]})


def test_url_ors_limita_a_barcelona():
    parametres = parse_qs(urlparse(_url_ors("Sagrada Familia")).query)
    assert parametres["text"] == ["Sagrada Familia"]
    assert parametres["boundary.rect.min_lat"] == ["41.32"]
    assert parametres["boundary.rect.max_lon"] == ["2.23"]
    assert "focus.point.lat" in parametres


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
