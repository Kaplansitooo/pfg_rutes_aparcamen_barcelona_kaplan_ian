from datetime import date

FESTIUS = {
    date(2026, 1, 1),
    date(2026, 1, 6),
    date(2026, 4, 3),
    date(2026, 4, 6),
    date(2026, 5, 1),
    date(2026, 5, 25),
    date(2026, 6, 24),
    date(2026, 8, 15),
    date(2026, 9, 11),
    date(2026, 9, 24),
    date(2026, 10, 12),
    date(2026, 12, 8),
    date(2026, 12, 25),
    date(2026, 12, 26),
    date(2027, 1, 1),
    date(2027, 1, 6),
    date(2027, 3, 26),
    date(2027, 3, 29),
    date(2027, 5, 1),
    date(2027, 5, 17),
    date(2027, 6, 24),
    date(2027, 9, 11),
    date(2027, 9, 24),
    date(2027, 10, 12),
    date(2027, 11, 1),
    date(2027, 12, 6),
    date(2027, 12, 8),
    date(2027, 12, 25),
}


def es_festiu(dia: date) -> bool:
    return dia in FESTIUS