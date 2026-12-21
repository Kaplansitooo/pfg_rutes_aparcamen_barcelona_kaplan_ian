from datetime import date

import pytest

from app.algorismes.calendari import es_festiu


def test_nadal_2026_es_festiu():
    assert es_festiu(date(2026, 12, 25)) is True


def test_sant_esteve_2026_es_festiu():
    assert es_festiu(date(2026, 12, 26)) is True


def test_dia_laborable_no_es_festiu():
    assert es_festiu(date(2026, 12, 21)) is False


def test_segona_pasqua_barcelona_2026():
    assert es_festiu(date(2026, 5, 25)) is True


def test_merce_2026():
    assert es_festiu(date(2026, 9, 24)) is True


@pytest.mark.parametrize(
    "dia",
    [
        date(2027, 1, 1),
        date(2027, 1, 6),
        date(2027, 3, 26),
        date(2027, 3, 29),
        date(2027, 5, 17),
        date(2027, 9, 24),
        date(2027, 12, 25),
    ],
)
def test_festius_2027(dia):
    assert es_festiu(dia) is True


def test_diumenge_normal_no_es_a_la_llista():
    assert es_festiu(date(2026, 12, 27)) is False