from itertools import count

import pytest

from app.repositoris.repositori_usuaris import Usuari
from app.serveis.comptes import (
    MAX_INTENTS,
    ErrorCompte,
    LimitIntents,
    eliminar_compte,
    iniciar_sessio,
    registrar,
    usuari_de_la_sessio,
)

CORREU, CONTRASENYA = "ian@exemple.cat", "una frase de prova"


class _UsuarisFalsos:
    def __init__(self):
        self.usuaris = {}
        self._ids = count(1)

    def cercar_per_correu(self, correu):
        return next((u for u in self.usuaris.values() if u.correu == correu), None)

    def cercar_per_id(self, id_usuari):
        return self.usuaris.get(id_usuari)

    def crear(self, correu, hash_contrasenya):
        usuari = Usuari(str(next(self._ids)), correu, hash_contrasenya)
        self.usuaris[usuari.id_usuari] = usuari
        return usuari

    def eliminar(self, id_usuari):
        self.usuaris.pop(id_usuari, None)


class _Rellotge:
    ara = 1000.0

    def __call__(self):
        return self.ara


@pytest.fixture
def usuaris():
    return _UsuarisFalsos()


@pytest.fixture
def limit():
    return LimitIntents()


def _estat(funcio, *arguments):
    with pytest.raises(ErrorCompte) as error:
        funcio(*arguments)
    return error.value.estat_http


def test_registrar_guarda_el_correu_net_i_mai_la_contrasenya(usuaris):
    usuari = registrar(usuaris, "  Ian@Exemple.CAT ", CONTRASENYA)
    assert usuari.correu == CORREU
    assert CONTRASENYA not in usuari.hash_contrasenya


@pytest.mark.parametrize("correu", ["", "ian", "ian@exemple", "ian @exemple.cat", "a" * 250 + "@b.cat"])
def test_un_correu_no_valid_es_rebutja(usuaris, correu):
    assert _estat(registrar, usuaris, correu, CONTRASENYA) == 422


def test_una_contrasenya_curta_es_rebutja(usuaris):
    assert _estat(registrar, usuaris, CORREU, "1234567") == 422


def test_un_correu_repetit_es_rebutja(usuaris):
    registrar(usuaris, CORREU, CONTRASENYA)
    assert _estat(registrar, usuaris, CORREU.upper(), "una altra contrasenya") == 409


def test_dos_registres_alhora_amb_el_mateix_correu(usuaris):
    usuaris.crear = lambda correu, hash_contrasenya: None
    assert _estat(registrar, usuaris, CORREU, CONTRASENYA) == 409


def test_s_entra_amb_el_correu_i_la_contrasenya(usuaris, limit):
    usuari = registrar(usuaris, CORREU, CONTRASENYA)
    assert iniciar_sessio(usuaris, limit, " IAN@exemple.cat", CONTRASENYA) == usuari


def test_l_error_es_el_mateix_si_el_correu_no_existeix(usuaris, limit):
    registrar(usuaris, CORREU, CONTRASENYA)
    missatges = set()
    for correu in (CORREU, "ningu@exemple.cat"):
        with pytest.raises(ErrorCompte) as error:
            iniciar_sessio(usuaris, limit, correu, "incorrecta")
        missatges.add((error.value.estat_http, error.value.text))
    assert len(missatges) == 1


def test_massa_intents_bloquegen_el_correu_una_estona(usuaris):
    rellotge = _Rellotge()
    limit = LimitIntents(finestra_s=60, rellotge=rellotge)
    registrar(usuaris, CORREU, CONTRASENYA)
    for _ in range(MAX_INTENTS):
        assert _estat(iniciar_sessio, usuaris, limit, CORREU, "incorrecta") == 401
    assert _estat(iniciar_sessio, usuaris, limit, CORREU, CONTRASENYA) == 429
    rellotge.ara += 61
    assert iniciar_sessio(usuaris, limit, CORREU, CONTRASENYA).correu == CORREU


def test_entrar_be_posa_els_intents_a_zero(usuaris, limit):
    registrar(usuaris, CORREU, CONTRASENYA)
    for _ in range(3):
        for _ in range(MAX_INTENTS - 1):
            _estat(iniciar_sessio, usuaris, limit, CORREU, "incorrecta")
        iniciar_sessio(usuaris, limit, CORREU, CONTRASENYA)


def test_un_compte_de_google_no_entra_amb_contrasenya(usuaris, limit):
    usuaris.crear(CORREU, None)
    assert _estat(iniciar_sessio, usuaris, limit, CORREU, "contrasenya fictícia") == 401


def test_la_sessio_no_serveix_si_el_compte_ja_no_existeix(usuaris, limit):
    usuari = registrar(usuaris, CORREU, CONTRASENYA)
    assert usuari_de_la_sessio(usuaris, usuari.id_usuari) == usuari
    eliminar_compte(usuaris, limit, usuari, CONTRASENYA)
    assert _estat(usuari_de_la_sessio, usuaris, usuari.id_usuari) == 401
    assert _estat(usuari_de_la_sessio, usuaris, None) == 401


def test_eliminar_el_compte_demana_la_contrasenya(usuaris, limit):
    usuari = registrar(usuaris, CORREU, CONTRASENYA)
    assert _estat(eliminar_compte, usuaris, limit, usuari, "incorrecta") == 403
    assert usuaris.cercar_per_correu(CORREU) == usuari
