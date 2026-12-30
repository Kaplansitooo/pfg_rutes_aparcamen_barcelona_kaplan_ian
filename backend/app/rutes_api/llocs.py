import re

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.engine import Connection

from app.models.avis import lloc_no_trobat
from app.models.localitzacio import LlocTrobat, ResultatLocalitzacio
from app.repositoris.repositori_llocs import cercar_osm_des_de_connexio
from app.repositoris.repositori_registre import sumar_crides
from app.rutes_api.comptes import Testimoni, transaccio, usuari_autenticat
from app.serveis.geocodificador import cercador_ors_des_de_entorn, localitzar
from app.serveis.interpret import ara_a_barcelona

LIMIT_LLOCS_DIA = 200
ETIQUETA = re.compile(r"LLOC_(\d+)")
ALTRE_LLOC = r"(?!\s+(?:del?\s+[^\W\d]|[A-ZÀ-Ý][a-zà-ÿ]))"

LLISTAR = text(
    """
    SELECT id_lloc, nom, adreca, latitud, longitud FROM app.lloc_desat
    WHERE id_usuari = CAST(:id_usuari AS bigint) ORDER BY length(nom) DESC, nom
    """
)
DESAR = text(
    """
    INSERT INTO app.lloc_desat (id_usuari, nom, adreca, latitud, longitud)
    VALUES (CAST(:id_usuari AS bigint), :nom, :adreca, :latitud, :longitud)
    ON CONFLICT (id_usuari, nom) DO UPDATE
    SET adreca = EXCLUDED.adreca, latitud = EXCLUDED.latitud, longitud = EXCLUDED.longitud
    """
)
ELIMINAR = text(
    "DELETE FROM app.lloc_desat WHERE id_lloc = :id_lloc AND id_usuari = CAST(:id_usuari AS bigint)"
)

router = APIRouter()


class LlocEntrada(BaseModel):
    nom: str = Field(max_length=40)
    adreca: str = Field(max_length=150)


def netejar_nom(nom: str) -> str:
    return " ".join(nom.lower().split()).removeprefix("mi ")


def amagar(frase: str, llocs: list[LlocTrobat]) -> str:
    for numero, lloc in enumerate(llocs, start=1):
        frase = re.sub(rf"\b(?i:{re.escape(lloc.nom)})\b{ALTRE_LLOC}", f"LLOC_{numero}", frase)
    return frase


def restaurar(valor, llocs: list[LlocTrobat]):
    if isinstance(valor, dict):
        return {camp: restaurar(contingut, llocs) for camp, contingut in valor.items()}
    if isinstance(valor, list):
        return [restaurar(element, llocs) for element in valor]
    if isinstance(valor, str):
        return ETIQUETA.sub(lambda etiqueta: llocs[int(etiqueta[1]) - 1].nom, valor)
    return valor


def proveidor_amb_llocs(proveidor, llocs: list[LlocTrobat]):
    return lambda instruccions, frase: restaurar(proveidor(instruccions, amagar(frase, llocs)), llocs)


def localitzador_amb_llocs(localitzar_lloc, llocs: list[LlocTrobat]):
    desats = {lloc.nom: ResultatLocalitzacio(lloc) for lloc in llocs}
    return lambda lloc: desats.get(netejar_nom(lloc)) or localitzar_lloc(lloc)


def _llistar(connexio: Connection, id_usuari: str) -> list[dict]:
    return [dict(fila) for fila in connexio.execute(LLISTAR, {"id_usuari": id_usuari}).mappings()]


@router.get("/llocs")
def veure_llocs(testimoni: Testimoni) -> list[dict]:
    with transaccio() as connexio:
        return _llistar(connexio, usuari_autenticat(connexio, testimoni).id_usuari)


@router.post("/llocs", status_code=201)
def desar_lloc(entrada: LlocEntrada, testimoni: Testimoni) -> list[dict]:
    nom = netejar_nom(entrada.nom)
    if len(nom) < 3:
        raise HTTPException(422, "Escribe un nombre de al menos 3 letras, por ejemplo «casa».")
    with transaccio() as connexio:
        id_usuari = usuari_autenticat(connexio, testimoni).id_usuari
        if sumar_crides(connexio, ara_a_barcelona().date(), "llocs_desats") > LIMIT_LLOCS_DIA:
            raise HTTPException(429, "Hoy no se pueden guardar más lugares. Vuelve a probar mañana.")
        lloc = localitzar(entrada.adreca, cercar_osm_des_de_connexio(connexio), cercador_ors_des_de_entorn()).lloc
        if lloc is None:
            raise HTTPException(422, lloc_no_trobat(entrada.adreca).text)
        dades = {"nom": nom, "adreca": lloc.nom, "latitud": lloc.latitud, "longitud": lloc.longitud}
        connexio.execute(DESAR, {"id_usuari": id_usuari, **dades})
        return _llistar(connexio, id_usuari)


@router.delete("/llocs/{id_lloc}")
def eliminar_lloc(id_lloc: int, testimoni: Testimoni) -> list[dict]:
    with transaccio() as connexio:
        id_usuari = usuari_autenticat(connexio, testimoni).id_usuari
        connexio.execute(ELIMINAR, {"id_lloc": id_lloc, "id_usuari": id_usuari})
        return _llistar(connexio, id_usuari)


def llocs_de_l_usuari(testimoni: Testimoni) -> list[LlocTrobat]:
    files = veure_llocs(testimoni) if testimoni else []
    return [LlocTrobat(f["nom"], f["latitud"], f["longitud"], "desat", 1.0) for f in files]