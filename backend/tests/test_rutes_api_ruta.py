from collections import Counter
from datetime import date

import pytest
from pydantic import ValidationError

from app.connexio import ErrorConfiguracio, adreca_sqlalchemy
from app.repositoris.repositori_registre import registrar_crides, sumar_crides
from app.rutes_api.ruta import PeticioEntrada, _comptat


class _ConnexioFalsa:
    def __init__(self):
        self.crides = []

    def execute(self, consulta, parametres):
        self.crides.append((str(consulta), parametres))
        return self

    def scalar_one(self):
        return 7


def test_una_frase_massa_llarga_no_s_accepta():
    with pytest.raises(ValidationError):
        PeticioEntrada(frase="a" * 501)


def test_l_aparcament_esta_activat_per_defecte():
    assert PeticioEntrada(frase="hola").amb_aparcament is True


def test_comptat_suma_una_crida_encara_que_falli():
    comptador = Counter()

    def falla(_):
        raise TimeoutError

    with pytest.raises(TimeoutError):
        _comptat("llm_groq", falla, comptador)("frase")
    assert comptador == {"llm_groq": 1}


def test_sumar_crides_acumula_en_una_sola_fila_per_dia_i_servei():
    connexio = _ConnexioFalsa()
    assert sumar_crides(connexio, date(2026, 12, 28), "llm_groq") == 7
    consulta, parametres = connexio.crides[0]
    assert "ON CONFLICT (data, servei)" in consulta
    assert parametres == {"data": date(2026, 12, 28), "servei": "llm_groq", "crides": 1}


def test_registrar_crides_nomes_guarda_els_serveis_utilitzats():
    connexio = _ConnexioFalsa()
    registrar_crides(connexio, date(2026, 12, 28), Counter({"ruta_ors": 1, "llm_groq": 2, "res": 0}))
    assert [parametres["servei"] for _, parametres in connexio.crides] == ["llm_groq", "ruta_ors"]


def test_l_adreca_de_la_base_de_dades_s_adapta_a_sqlalchemy():
    assert adreca_sqlalchemy("postgresql://servidor/bd") == "postgresql+psycopg2://servidor/bd"
    with pytest.raises(ErrorConfiguracio):
        adreca_sqlalchemy(None)
