from app.models.durades import (
    DURADA_PER_CATEGORIA,
    DURADA_PER_DEFECTE_MIN,
    durada_parada,
)

CATEGORIES_BD = {
    "restaurant", "cafe", "bar", "supermercat", "farmacia", "botiga_roba",
    "perruqueria", "menjar_rapid", "forn", "botiga_alimentacio", "escola",
    "hotel", "banc", "fruiteria", "caixer", "clinica", "dentista",
    "llar_infants", "hostal", "metge", "taller_cotxes", "teatre", "museu",
    "gasolinera", "biblioteca", "universitat", "correus", "mercat",
    "rentat_cotxes", "cinema",
}


def test_hi_ha_durada_per_a_totes_les_categories_de_la_bd():
    assert set(DURADA_PER_CATEGORIA) == CATEGORIES_BD


def test_totes_les_durades_son_positives():
    assert all(durada > 0 for durada in DURADA_PER_CATEGORIA.values())


def test_durada_d_una_categoria_coneguda():
    assert durada_parada("supermercat") == 20


def test_categoria_desconeguda_usa_la_durada_per_defecte():
    assert durada_parada("inventada") == DURADA_PER_DEFECTE_MIN