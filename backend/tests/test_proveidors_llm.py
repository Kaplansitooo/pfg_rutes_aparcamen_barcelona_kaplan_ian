import json

import pytest

from app.serveis.proveidors_llm import (
    ErrorProveidorLlm,
    proveidor_gemini,
    proveidor_groq,
    proveidor_openrouter,
    proveidors_llm_des_de_entorn,
)

ESQUEMA = {"type": "object"}
DADES = {"desti_text": "Camp Nou"}


def _enviar_fals(resposta, rebut=None):
    def enviar(url, cos, capcaleres, temps_limit):
        if rebut is not None:
            rebut.update(url=url, cos=cos, capcaleres=capcaleres)
        return resposta

    return enviar


def _xat(text):
    return {"choices": [{"message": {"content": text}}]}


def _gemini(*parts):
    return {"candidates": [{"content": {"parts": list(parts)}}]}


def test_groq_envia_instruccions_frase_esquema_i_clau():
    rebut = {}
    demanar = proveidor_groq("clau", ESQUEMA, enviar=_enviar_fals(_xat(json.dumps(DADES)), rebut))
    assert demanar("instruccions", "frase") == DADES
    assert rebut["url"].startswith("https://api.groq.com/")
    assert [m["content"] for m in rebut["cos"]["messages"]] == ["instruccions", "frase"]
    assert rebut["cos"]["response_format"]["json_schema"]["schema"] == ESQUEMA
    assert rebut["cos"]["response_format"]["json_schema"]["strict"] is True
    assert rebut["capcaleres"]["Authorization"] == "Bearer clau"
    assert "urllib" not in rebut["capcaleres"]["User-Agent"]


def test_openrouter_nomes_admet_models_gratuits():
    with pytest.raises(ValueError):
        proveidor_openrouter("clau", ESQUEMA, model="google/gemma-4-31b-it")


def test_openrouter_accepta_un_json_dins_d_un_bloc_de_codi():
    text = "```json\n" + json.dumps(DADES) + "\n```"
    assert proveidor_openrouter("clau", ESQUEMA, enviar=_enviar_fals(_xat(text)))("i", "f") == DADES


def test_gemini_envia_la_clau_a_la_capcalera_i_no_a_la_url():
    rebut = {}
    resposta = _gemini({"text": "raonament", "thought": True}, {"text": json.dumps(DADES)})
    assert proveidor_gemini("clau-secreta", ESQUEMA, enviar=_enviar_fals(resposta, rebut))("i", "f") == DADES
    assert "clau-secreta" not in rebut["url"]
    assert rebut["capcaleres"]["x-goog-api-key"] == "clau-secreta"
    assert rebut["cos"]["generationConfig"]["responseFormat"]["text"]["schema"] == ESQUEMA


@pytest.mark.parametrize("resposta", [{}, {"choices": []}, _xat("no és json"), _xat(None)])
def test_una_resposta_de_xat_no_valida_es_error(resposta):
    with pytest.raises(ErrorProveidorLlm):
        proveidor_groq("clau", ESQUEMA, enviar=_enviar_fals(resposta))("i", "f")


def test_una_resposta_de_gemini_buida_es_error():
    with pytest.raises(ErrorProveidorLlm):
        proveidor_gemini("clau", ESQUEMA, enviar=_enviar_fals({"candidates": []}))("i", "f")


def test_l_entorn_decideix_els_proveidors_i_l_ordre():
    totes = {"GEMINI_API_KEY": "a", "GROQ_API_KEY": "b", "OPENROUTER_API_KEY": "c"}
    assert [nom for nom, _ in proveidors_llm_des_de_entorn(ESQUEMA, totes)] == ["groq", "openrouter", "gemini"]
    assert [nom for nom, _ in proveidors_llm_des_de_entorn(ESQUEMA, {"GEMINI_API_KEY": "a"})] == ["gemini"]
    assert proveidors_llm_des_de_entorn(ESQUEMA, {}) == []


def test_el_model_d_openrouter_de_l_entorn_tambe_ha_de_ser_gratuit():
    with pytest.raises(ValueError):
        proveidors_llm_des_de_entorn(ESQUEMA, {"OPENROUTER_API_KEY": "c", "OPENROUTER_MODEL": "de/pagament"})
