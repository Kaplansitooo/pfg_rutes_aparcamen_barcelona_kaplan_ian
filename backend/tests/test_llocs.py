from datetime import datetime

import pytest

from app.models.localitzacio import LlocTrobat, ResultatLocalitzacio
from app.rutes_api.llocs import amagar, localitzador_amb_llocs, netejar_nom, proveidor_amb_llocs, restaurar
from app.serveis.interpret import interpretar

MARTA = LlocTrobat("casa de marta", 41.3752, 2.1390, "desat", 1.0)
FEINA = LlocTrobat("trabajo", 41.3930, 2.1360, "desat", 1.0)
CASA = LlocTrobat("casa", 41.4032, 2.1748, "desat", 1.0)
LLOCS = [MARTA, FEINA, CASA]


@pytest.mark.parametrize("nom, net", [("Casa", "casa"), ("  Mi   casa ", "casa"), ("Casa de Marta", "casa de marta")])
def test_el_nom_es_guarda_net(nom, net):
    assert netejar_nom(nom) == net


@pytest.mark.parametrize(
    "frase, amagada",
    [
        ("Salgo de casa y voy al Trabajo a las 9", "Salgo de LLOC_3 y voy al LLOC_2 a las 9"),
        ("voy a casa de Marta y luego a casa", "voy a LLOC_1 y luego a LLOC_3"),
        ("estaré en casa de 5 a 6", "estaré en LLOC_3 de 5 a 6"),
        ("voy a casa de Pau", "voy a casa de Pau"),
        ("quiero ver la Casa Batlló", "quiero ver la Casa Batlló"),
        ("vamos a Casanova 20", "vamos a Casanova 20"),
    ],
)
def test_els_llocs_desats_s_amaguen_amb_etiquetes(frase, amagada):
    assert amagar(frase, LLOCS) == amagada


def test_les_etiquetes_tornen_a_ser_noms_a_tota_la_resposta():
    dades = {"desti_text": "LLOC_3", "parades_no_admeses": ["LLOC_2"], "estada_min": 5}
    assert restaurar(dades, LLOCS) == {"desti_text": "casa", "parades_no_admeses": ["trabajo"], "estada_min": 5}


def test_el_llm_no_veu_el_nom_i_la_ruta_fa_servir_el_lloc_desat():
    frases, cerques = [], []

    def llm(instruccions, frase):
        frases.append(frase)
        return {"origen_text": "LLOC_1", "desti_text": "mi LLOC_3"}

    def localitzar(text):
        cerques.append(text)
        return ResultatLocalitzacio(None)

    resultat = interpretar(
        "salgo de casa de Marta y voy a mi casa",
        datetime(2026, 12, 30, 12, 0),
        [("groq", proveidor_amb_llocs(llm, LLOCS))],
        localitzador_amb_llocs(localitzar, LLOCS),
    )
    assert frases == ["salgo de LLOC_1 y voy a mi LLOC_3"]
    assert (resultat.origen, resultat.desti, cerques) == (MARTA, CASA, [])


def test_sense_llocs_desats_tot_funciona_com_abans():
    trobat = ResultatLocalitzacio(FEINA)
    assert amagar("voy a casa", []) == "voy a casa"
    assert localitzador_amb_llocs(lambda text: trobat, [])("Sants") == trobat