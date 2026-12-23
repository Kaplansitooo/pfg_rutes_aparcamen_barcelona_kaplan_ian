from app.models.aparcament import Interval

MINUTS_DIA = 1440


def _hores(hores: str) -> int:
    h, m = hores.split(":")
    return int(h) * 60 + int(m)


def _setmana(dies: range, inici: str, fi: str) -> tuple[Interval, ...]:
    return tuple(Interval(dia, _hores(inici), _hores(fi)) for dia in dies)


TOTS = range(1, 8)
LABORABLES = range(1, 6)
DILLUNS_DISSABTE = range(1, 7)
DIMARTS_DIUMENGE = range(2, 8)

HORARI_DEFECTE: dict[str, tuple[Interval, ...]] = {
    "restaurant": _setmana(TOTS, "12:00", "23:30"),
    "cafe": _setmana(TOTS, "07:30", "21:00"),
    "bar": _setmana(TOTS, "08:00", "24:00"),
    "menjar_rapid": _setmana(TOTS, "11:00", "24:00"),
    "supermercat": _setmana(DILLUNS_DISSABTE, "09:00", "21:00"),
    "farmacia": _setmana(LABORABLES, "09:00", "21:00") + _setmana(range(6, 7), "09:30", "14:00"),
    "botiga_roba": _setmana(DILLUNS_DISSABTE, "10:00", "20:30"),
    "perruqueria": _setmana(DILLUNS_DISSABTE, "10:00", "20:00"),
    "forn": _setmana(DILLUNS_DISSABTE, "07:00", "20:30"),
    "botiga_alimentacio": _setmana(DILLUNS_DISSABTE, "09:00", "21:00"),
    "fruiteria": _setmana(DILLUNS_DISSABTE, "09:00", "20:30"),
    "escola": _setmana(LABORABLES, "08:00", "17:00"),
    "llar_infants": _setmana(LABORABLES, "08:00", "17:00"),
    "universitat": _setmana(LABORABLES, "08:00", "21:00"),
    "hotel": _setmana(TOTS, "00:00", "24:00"),
    "hostal": _setmana(TOTS, "00:00", "24:00"),
    "banc": _setmana(LABORABLES, "08:30", "14:30"),
    "caixer": _setmana(TOTS, "00:00", "24:00"),
    "correus": _setmana(LABORABLES, "08:30", "20:30") + _setmana(range(6, 7), "09:30", "13:00"),
    "clinica": _setmana(LABORABLES, "09:00", "20:00"),
    "dentista": _setmana(LABORABLES, "09:00", "20:00"),
    "metge": _setmana(LABORABLES, "09:00", "20:00"),
    "taller_cotxes": _setmana(LABORABLES, "08:00", "19:00"),
    "rentat_cotxes": _setmana(DILLUNS_DISSABTE, "09:00", "20:00"),
    "teatre": _setmana(DIMARTS_DIUMENGE, "18:00", "22:30"),
    "museu": _setmana(DIMARTS_DIUMENGE, "10:00", "19:00"),
    "biblioteca": _setmana(LABORABLES, "09:00", "20:00") + _setmana(range(6, 7), "10:00", "14:00"),
    "mercat": _setmana(DILLUNS_DISSABTE, "08:00", "15:00"),
    "cinema": _setmana(TOTS, "16:00", "24:00"),
    "gasolinera": _setmana(TOTS, "06:00", "22:00"),
}