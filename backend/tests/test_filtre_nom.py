from types import SimpleNamespace

from app.algorismes.filtre_nom import filtrar_per_nom


def _llocs(*noms):
    return [SimpleNamespace(nom=nom) for nom in noms]


def _noms(candidats, nom):
    return [c.nom for c in filtrar_per_nom(candidats, nom)]


def test_nomes_queden_els_llocs_amb_el_nom_demanat():
    candidats = _llocs("Mercadona", "Bonpreu", "Supermercat Mercadona Aragó", "Lidl")
    assert _noms(candidats, "Mercadona") == ["Mercadona", "Supermercat Mercadona Aragó"]


def test_no_depen_de_majuscules_accents_ni_articles():
    candidats = _llocs("EL CORTE INGLES", "Corte Moderno")
    assert _noms(candidats, "El Corte Inglés") == ["EL CORTE INGLES"]


def test_mcdonalds_amb_i_sense_apostrof_es_el_mateix():
    candidats = _llocs("McDonald's", "McDonald’s Diagonal", "Burger King")
    assert _noms(candidats, "McDonalds") == ["McDonald's", "McDonald’s Diagonal"]
    assert _noms(_llocs("McDonalds"), "McDonald's") == ["McDonalds"]


def test_compara_paraules_senceres_i_no_trossos():
    candidats = _llocs("Dia", "Supermercat Diagonal")
    assert _noms(candidats, "Dia") == ["Dia"]


def test_un_lloc_sense_nom_es_descarta_si_es_demana_un_nom():
    assert _noms(_llocs(None, "Mercadona"), "Mercadona") == ["Mercadona"]


def test_sense_nom_demanat_no_es_filtra_res():
    candidats = _llocs(None, "Mercadona", "Lidl")
    assert filtrar_per_nom(candidats, None) == candidats
    assert filtrar_per_nom(candidats, "") == candidats
    