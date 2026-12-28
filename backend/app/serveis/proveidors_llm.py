import json
import os
import re
from collections.abc import Callable, Mapping

from app.serveis.ruta_guia import Enviar, enviar_json

TEMPS_LIMIT_S = 12.0
MAX_TOKENS = 2048
AGENT = "pfg-rutes-aparcament/1.0"
SUFIX_GRATUIT = ":free"

URL_GROQ = "https://api.groq.com/openai/v1/chat/completions"
URL_OPENROUTER = "https://openrouter.ai/api/v1/chat/completions"
URL_GEMINI = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

MODEL_GROQ = "openai/gpt-oss-120b"
MODEL_OPENROUTER = "google/gemma-4-31b-it:free"
MODEL_GEMINI = "gemini-3.5-flash-lite"

PATRO_BLOC_JSON = re.compile(r"^```(?:json)?\s*|\s*```$")

ProveidorLlm = Callable[[str, str], dict]


class ErrorProveidorLlm(Exception):
    pass


def _json_des_de_text(text: str) -> dict:
    try:
        return json.loads(PATRO_BLOC_JSON.sub("", text.strip()))
    except (AttributeError, ValueError) as error:
        raise ErrorProveidorLlm("El model no ha retornat un JSON vàlid.") from error


def _proveidor_xat(
    url: str, clau: str, model: str, esquema: dict, opcions: dict, temps_limit: float, enviar: Enviar
) -> ProveidorLlm:
    def demanar(instruccions: str, frase: str) -> dict:
        cos = {
            "model": model,
            "messages": [
                {"role": "system", "content": instruccions},
                {"role": "user", "content": frase},
            ],
            "temperature": 0,
            "response_format": {
                "type": "json_schema",
                "json_schema": {"name": "peticio_ruta", "strict": True, "schema": esquema},
            },
            **opcions,
        }
        capcaleres = {"Authorization": f"Bearer {clau}", "User-Agent": AGENT}
        resposta = enviar(url, cos, capcaleres, temps_limit)
        try:
            text = resposta["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as error:
            raise ErrorProveidorLlm("Resposta del model no vàlida.") from error
        return _json_des_de_text(text)

    return demanar


def proveidor_groq(
    clau: str, esquema: dict, model: str = MODEL_GROQ, temps_limit: float = TEMPS_LIMIT_S, enviar: Enviar = enviar_json
) -> ProveidorLlm:
    opcions = {"reasoning_effort": "low", "max_completion_tokens": MAX_TOKENS}
    return _proveidor_xat(URL_GROQ, clau, model, esquema, opcions, temps_limit, enviar)


def proveidor_openrouter(
    clau: str,
    esquema: dict,
    model: str = MODEL_OPENROUTER,
    temps_limit: float = TEMPS_LIMIT_S,
    enviar: Enviar = enviar_json,
) -> ProveidorLlm:
    if not model.endswith(SUFIX_GRATUIT):
        raise ValueError(f"A OpenRouter només es permeten models gratuïts ({SUFIX_GRATUIT}).")
    return _proveidor_xat(URL_OPENROUTER, clau, model, esquema, {"max_tokens": MAX_TOKENS}, temps_limit, enviar)


def proveidor_gemini(
    clau: str,
    esquema: dict,
    model: str = MODEL_GEMINI,
    temps_limit: float = TEMPS_LIMIT_S,
    enviar: Enviar = enviar_json,
) -> ProveidorLlm:
    def demanar(instruccions: str, frase: str) -> dict:
        cos = {
            "systemInstruction": {"parts": [{"text": instruccions}]},
            "contents": [{"role": "user", "parts": [{"text": frase}]}],
            "generationConfig": {
                "maxOutputTokens": MAX_TOKENS,
                "responseFormat": {"text": {"mimeType": "APPLICATION_JSON", "schema": esquema}},
            },
        }
        capcaleres = {"x-goog-api-key": clau, "User-Agent": AGENT}
        resposta = enviar(URL_GEMINI.format(model=model), cos, capcaleres, temps_limit)
        try:
            parts = resposta["candidates"][0]["content"]["parts"]
            text = "".join(part.get("text", "") for part in parts if not part.get("thought"))
        except (KeyError, IndexError, TypeError, AttributeError) as error:
            raise ErrorProveidorLlm("Resposta del model no vàlida.") from error
        return _json_des_de_text(text)

    return demanar


def proveidors_llm_des_de_entorn(
    esquema: dict, entorn: Mapping[str, str] | None = None
) -> list[tuple[str, ProveidorLlm]]:
    entorn = os.environ if entorn is None else entorn
    disponibles = (
        ("groq", "GROQ_API_KEY", "GROQ_MODEL", MODEL_GROQ, proveidor_groq),
        ("openrouter", "OPENROUTER_API_KEY", "OPENROUTER_MODEL", MODEL_OPENROUTER, proveidor_openrouter),
        ("gemini", "GEMINI_API_KEY", "GEMINI_MODEL", MODEL_GEMINI, proveidor_gemini),
    )
    return [
        (nom, crear(entorn[variable], esquema, entorn.get(variable_model) or model))
        for nom, variable, variable_model, model, crear in disponibles
        if entorn.get(variable)
    ]
