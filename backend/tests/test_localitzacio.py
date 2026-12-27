from app.algorismes.localitzacio import (
    decidir,
    normalitzar,
    puntuar,
    separar_numero,
    tipus_via,
    tokens_significatius,
)
from app.models.localitzacio import FONT_LLOC, LlocTrobat


def _lloc(nom, lat=41.40, lon=2.17, puntuacio=0.0):
    return LlocTrobat(nom, lat, lon, FONT_LLOC, puntuacio)


def test_normalitzar_treu_accents_majuscules_i_signes():
    assert normalitzar("Sagrada Família") == "sagrada familia"
    assert normalitzar("Col·legi d'Arquitectes") == "col legi d arquitectes"
    assert normalitzar("  Plaça   Catalunya!! ") == "placa catalunya"


def test_tokens_significatius_treuen_tipus_de_carrer_i_articles():
    assert tokens_significatius("Carrer de Mallorca") == ("mallorca",)
    assert tokens_significatius("Calle del Pau Claris") == ("pau", "claris")
    assert tokens_significatius("Avinguda Diagonal") == ("diagonal",)


def test_separar_numero():
    assert separar_numero("Carrer de Mallorca 401") == ("Carrer de Mallorca", "401")
    assert separar_numero("calle mallorca, nº 401") == ("calle mallorca", "401")
    assert separar_numero("Mallorca 401 B") == ("Mallorca", "401")
    assert separar_numero("Hotel Arts") == ("Hotel Arts", None)


def test_puntuar_exacte_parcial_i_res_en_comu():
    tokens = tokens_significatius("Carrer de Mallorca")
    assert puntuar(tokens, "Carrer de Mallorca") == 1.0
    assert puntuar(tokens, "Carrer de Mallorca Nord") == 0.5
    assert puntuar(tokens, "Carrer de Provença") == 0.0
    assert puntuar((), "Qualsevol") == 0.0


def test_tipus_via_unifica_catala_castella_i_abreviatures():
    assert tipus_via("Plaza Catalunya") == tipus_via("Plaça de Catalunya") == "placa"
    assert tipus_via("C/ Mallorca") == tipus_via("calle Mallorca") == "carrer"
    assert tipus_via("Sagrada Família") is None
    assert tipus_via("Farmàcia Plaça Catalunya") is None
    assert tipus_via("") is None


def test_puntuar_penalitza_un_nom_sense_el_tipus_de_via_demanat():
    tokens = tokens_significatius("Plaça Catalunya")
    assert puntuar(tokens, "Plaça de Catalunya", "placa") == 1.0
    assert puntuar(tokens, "Catalunya", "placa") == 0.3


def test_puntuar_penalitza_menys_un_altre_tipus_de_via():
    tokens = tokens_significatius("calle Diagonal")
    assert puntuar(tokens, "Avinguda Diagonal", "carrer") == 0.5


def test_puntuar_sense_tipus_demanat_no_penalitza():
    assert puntuar(("diagonal",), "Avinguda Diagonal") == 1.0


def test_decidir_sense_candidats():
    assert decidir([]) == (None, False)


def test_decidir_un_clar_es_segur():
    millor, segur = decidir([_lloc("A", puntuacio=1.0), _lloc("B", puntuacio=0.3)])
    assert millor.nom == "A" and segur


def test_decidir_puntuacio_baixa_no_es_segur():
    millor, segur = decidir([_lloc("A", puntuacio=0.5)])
    assert millor.nom == "A" and not segur


def test_decidir_empat_en_llocs_diferents_no_es_segur():
    candidats = [
        _lloc("Mercadona", 41.40, 2.17, 1.0),
        _lloc("Mercadona", 41.43, 2.20, 1.0),
    ]
    assert decidir(candidats)[1] is False


def test_decidir_empat_en_el_mateix_lloc_es_segur():
    candidats = [
        _lloc("Mercadona", 41.4000, 2.1700, 1.0),
        _lloc("Mercadona", 41.4001, 2.1701, 1.0),
    ]
    assert decidir(candidats)[1] is True