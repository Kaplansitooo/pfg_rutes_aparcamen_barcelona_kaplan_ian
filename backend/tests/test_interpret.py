from datetime import datetime

import pytest

from app.models.localitzacio import FONT_CARRER, LlocTrobat, ResultatLocalitzacio
from app.serveis.interpret import MAX_CARACTERS_FRASE, interpretar

ARA = datetime(2026, 12, 27, 15, 0)
ESPANYA = LlocTrobat("Plaça d'Espanya", 41.3749, 2.1485, FONT_CARRER, 1.0)
MALLORCA = LlocTrobat("Carrer de Mallorca", 41.4032, 2.1748, FONT_CARRER, 1.0)


def _dades(**canvis):
    return {"desti_text": "Plaza España", "desti_nom_oficial": "Plaça d'Espanya", **canvis}


def _llm(dades, crides=None):
    def demanar(instruccions, frase):
        if crides is not None:
            crides.append(frase)
        return dades

    return demanar


def _llm_que_falla(instruccions, frase):
    raise TimeoutError("sense resposta")


def _localitzador(llocs, crides=None):
    def localitzar(text):
        if crides is not None:
            crides.append(text)
        return ResultatLocalitzacio(llocs.get(text))

    return localitzar


def _codis(resultat):
    return [avis.codi for avis in resultat.avisos]


def test_la_frase_acaba_en_un_desti_amb_coordenades():
    resultat = interpretar(
        "a Plaza España", ARA, [("groq", _llm(_dades()))], _localitzador({"Plaça d'Espanya": ESPANYA})
    )
    assert resultat.desti == ESPANYA
    assert resultat.origen is None
    assert resultat.falta == ()
    assert resultat.proveidor == "groq"


def test_si_el_primer_llm_falla_es_prova_el_seguent():
    proveidors = [("groq", _llm_que_falla), ("openrouter", _llm(_dades()))]
    resultat = interpretar("frase", ARA, proveidors, _localitzador({"Plaça d'Espanya": ESPANYA}))
    assert resultat.proveidor == "openrouter"
    assert resultat.intents == ("groq: TimeoutError",)


def test_si_el_primer_llm_respon_malament_es_prova_el_seguent():
    proveidors = [("groq", _llm({"res": 1})), ("openrouter", _llm(_dades()))]
    resultat = interpretar("frase", ARA, proveidors, _localitzador({"Plaça d'Espanya": ESPANYA}))
    assert resultat.proveidor == "openrouter"
    assert resultat.intents == ("groq: ErrorInterpretacio",)


@pytest.mark.parametrize("proveidors", [[], [("groq", _llm_que_falla)]])
def test_si_cap_llm_respon_s_avisa(proveidors):
    resultat = interpretar("frase", ARA, proveidors, _localitzador({}))
    assert resultat.peticio is None
    assert _codis(resultat) == ["interpret_no_disponible"]


def test_si_el_nom_oficial_no_es_troba_es_prova_el_text_original():
    crides = []
    resultat = interpretar(
        "frase", ARA, [("groq", _llm(_dades()))], _localitzador({"Plaza España": ESPANYA}, crides)
    )
    assert crides == ["Plaça d'Espanya", "Plaza España"]
    assert resultat.desti == ESPANYA


def test_un_desti_que_no_existeix_falta_i_avisa():
    resultat = interpretar("frase", ARA, [("groq", _llm(_dades()))], _localitzador({}))
    assert resultat.falta == ("desti",)
    assert _codis(resultat) == ["lloc_no_trobat"]


def test_si_no_es_diu_el_desti_es_retorna_el_que_s_ha_entes():
    dades = _dades(
        desti_text=None,
        desti_nom_oficial=None,
        parades=[{"categoria": "gasolinera", "nom": None, "durada_min": None}],
    )
    resultat = interpretar("quiero poner gasolina", ARA, [("groq", _llm(dades))], _localitzador({}))
    assert resultat.falta == ("desti",)
    assert _codis(resultat) == ["falta_desti"]
    assert [p.categoria for p in resultat.peticio.parades] == ["gasolinera"]


def test_un_origen_demanat_que_no_es_troba_no_es_substitueix_pel_mobil():
    dades = _dades(origen_text="Calle Falsa 123", origen_nom_oficial="Carrer Fals 123")
    resultat = interpretar(
        "frase", ARA, [("groq", _llm(dades))], _localitzador({"Plaça d'Espanya": ESPANYA})
    )
    assert resultat.falta == ("origen",)
    assert "Calle Falsa 123" in resultat.avisos[0].text


def test_origen_i_desti_trobats():
    dades = _dades(origen_text="calle Mallorca 401", origen_nom_oficial="Carrer de Mallorca 401")
    llocs = {"Plaça d'Espanya": ESPANYA, "Carrer de Mallorca 401": MALLORCA}
    resultat = interpretar("frase", ARA, [("groq", _llm(dades))], _localitzador(llocs))
    assert (resultat.origen, resultat.desti, resultat.falta) == (MALLORCA, ESPANYA, ())


def test_una_frase_buida_no_gasta_cap_crida():
    crides = []
    resultat = interpretar("   ", ARA, [("groq", _llm(_dades(), crides))], _localitzador({}))
    assert crides == []
    assert _codis(resultat) == ["falta_desti"]


def test_una_frase_massa_llarga_es_error():
    with pytest.raises(ValueError):
        interpretar("a" * (MAX_CARACTERS_FRASE + 1), ARA, [], _localitzador({}))
