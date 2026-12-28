from datetime import datetime

import pytest

from app.algorismes.interpretacio import (
    CATEGORIES,
    ESQUEMA,
    ErrorInterpretacio,
    construir_instruccions,
    validar_resposta,
)
from app.models.peticio import LlocDemanat, ParadaDemanada

ARA = datetime(2026, 12, 27, 15, 0)


def _dades(**canvis):
    base = {
        "origen_text": None,
        "origen_nom_oficial": None,
        "desti_text": "Plaza España",
        "desti_nom_oficial": "Plaça d'Espanya",
        "parades": [],
        "ordre": [],
        "parades_no_admeses": [],
        "arribada": None,
        "sortida": None,
        "estada_min": None,
        "combustible": "no_indicat",
        "aparcament": "no_indicat",
        "parking_tancat": "no_indicat",
    }
    return {**base, **canvis}


def _parada(categoria, nom=None, durada_min=None):
    return {"categoria": categoria, "nom": nom, "durada_min": durada_min}


def _codis(peticio):
    return [avis.codi for avis in peticio.avisos]


def test_les_instruccions_porten_dia_data_i_hora():
    text = construir_instruccions(ARA)
    assert "diumenge 2026-12-27, a les 15:00" in text


def _comprovar_objectes_estrictes(esquema):
    if esquema.get("type") == "object":
        assert esquema["additionalProperties"] is False
        assert esquema["required"] == list(esquema["properties"])
        for propietat in esquema["properties"].values():
            _comprovar_objectes_estrictes(propietat)
    if "items" in esquema:
        _comprovar_objectes_estrictes(esquema["items"])


def test_l_esquema_compleix_el_mode_estricte_i_te_totes_les_categories():
    _comprovar_objectes_estrictes(ESQUEMA)
    assert ESQUEMA["properties"]["parades"]["items"]["properties"]["categoria"]["enum"] == list(CATEGORIES)
    assert len(CATEGORIES) == 30


def test_peticio_completa():
    peticio = validar_resposta(
        _dades(
            parades=[_parada("gasolinera"), _parada("supermercat", "Mercadona", 15)],
            ordre=[{"abans": 0, "despres": 1}],
            arribada="2026-12-28T09:00",
            estada_min=120,
            combustible="gasoil",
            aparcament="sense",
            parking_tancat="no",
        ),
        ARA,
    )
    assert peticio.origen is None
    assert peticio.desti == LlocDemanat("Plaça d'Espanya", "Plaza España")
    assert peticio.parades == (ParadaDemanada("gasolinera"), ParadaDemanada("supermercat", "Mercadona", 15))
    assert peticio.restriccions_ordre == ((0, 1),)
    assert peticio.arribada == datetime(2026, 12, 28, 9, 0)
    assert peticio.estada_min == 120
    assert peticio.combustible == "gasoil"
    assert peticio.amb_aparcament is False
    assert peticio.amb_reserva is False
    assert peticio.avisos == ()


def test_valors_per_defecte_si_no_es_diu_res():
    peticio = validar_resposta(_dades(), ARA)
    assert (peticio.estada_min, peticio.combustible) == (60, "95")
    assert (peticio.arribada, peticio.sortida) == (None, None)
    assert (peticio.amb_aparcament, peticio.amb_reserva) == (None, None)


def test_sense_desti_no_hi_ha_error_i_queda_buit():
    assert validar_resposta(_dades(desti_text=None, desti_nom_oficial=None), ARA).desti is None


def test_si_falta_un_dels_dos_noms_del_lloc_s_utilitza_l_altre():
    peticio = validar_resposta(_dades(desti_nom_oficial=None), ARA)
    assert peticio.desti == LlocDemanat("Plaza España", "Plaza España")


def test_una_categoria_inventada_es_descarta_i_l_ordre_es_reindexa():
    peticio = validar_resposta(
        _dades(
            parades=[_parada("zoo", "Zoo de Barcelona"), _parada("cafe"), _parada("farmacia")],
            ordre=[{"abans": 0, "despres": 1}, {"abans": 1, "despres": 2}],
        ),
        ARA,
    )
    assert [p.categoria for p in peticio.parades] == ["cafe", "farmacia"]
    assert peticio.restriccions_ordre == ((0, 1),)
    assert _codis(peticio) == ["parada_no_admesa"]


def test_una_adreca_com_a_parada_avisa():
    peticio = validar_resposta(_dades(parades_no_admeses=["Aragó 200"]), ARA)
    assert _codis(peticio) == ["parada_no_admesa"]
    assert "Aragó 200" in peticio.avisos[0].text


def test_mes_de_set_parades_es_retallen_amb_avis():
    peticio = validar_resposta(_dades(parades=[_parada("cafe")] * 9), ARA)
    assert len(peticio.parades) == 7
    assert _codis(peticio) == ["massa_parades"]


def test_un_ordre_impossible_s_ignora():
    parades = [_parada("cafe"), _parada("farmacia")]
    cicle = [{"abans": 0, "despres": 1}, {"abans": 1, "despres": 0}]
    fora = [{"abans": 0, "despres": 5}, {"abans": 1, "despres": 1}]
    assert validar_resposta(_dades(parades=parades, ordre=cicle), ARA).restriccions_ordre == ()
    assert validar_resposta(_dades(parades=parades, ordre=fora), ARA).restriccions_ordre == ()


@pytest.mark.parametrize("camp", ["arribada", "sortida"])
def test_una_hora_passada_s_ignora_i_avisa(camp):
    peticio = validar_resposta(_dades(**{camp: "2026-12-27T09:00"}), ARA)
    assert (peticio.arribada, peticio.sortida) == (None, None)
    assert _codis(peticio) == ["hora_passada"]


def test_una_sortida_de_fa_pocs_minuts_encara_val():
    assert validar_resposta(_dades(sortida="2026-12-27T14:58"), ARA).sortida == datetime(2026, 12, 27, 14, 58)


def test_una_hora_mal_escrita_s_ignora():
    peticio = validar_resposta(_dades(arribada="demà a les 9"), ARA)
    assert peticio.arribada is None
    assert peticio.avisos == ()


def test_una_sortida_posterior_a_l_arribada_s_ignora():
    peticio = validar_resposta(_dades(arribada="2026-12-28T09:00", sortida="2026-12-28T10:00"), ARA)
    assert peticio.arribada == datetime(2026, 12, 28, 9, 0)
    assert peticio.sortida is None


@pytest.mark.parametrize("estada", [0, -5, 5000, True, "60"])
def test_una_estada_sense_sentit_passa_al_valor_per_defecte(estada):
    assert validar_resposta(_dades(estada_min=estada), ARA).estada_min == 60


@pytest.mark.parametrize("dades", [None, [], "text", {"una_altra_cosa": 1}])
def test_un_format_inesperat_es_error(dades):
    with pytest.raises(ErrorInterpretacio):
        validar_resposta(dades, ARA)
