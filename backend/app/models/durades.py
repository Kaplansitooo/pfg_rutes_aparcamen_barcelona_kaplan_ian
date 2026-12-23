DURADA_PER_CATEGORIA = {
    "restaurant": 60,
    "cafe": 20,
    "bar": 30,
    "supermercat": 20,
    "farmacia": 10,
    "botiga_roba": 30,
    "perruqueria": 45,
    "menjar_rapid": 20,
    "forn": 5,
    "botiga_alimentacio": 10,
    "escola": 10,
    "hotel": 15,
    "banc": 15,
    "fruiteria": 10,
    "caixer": 5,
    "clinica": 45,
    "dentista": 45,
    "llar_infants": 10,
    "hostal": 15,
    "metge": 30,
    "taller_cotxes": 30,
    "teatre": 120,
    "museu": 90,
    "gasolinera": 10,
    "biblioteca": 30,
    "universitat": 20,
    "correus": 15,
    "mercat": 30,
    "rentat_cotxes": 20,
    "cinema": 150,
}

DURADA_PER_DEFECTE_MIN = 15


def durada_parada(categoria: str) -> int:
    return DURADA_PER_CATEGORIA.get(categoria, DURADA_PER_DEFECTE_MIN)