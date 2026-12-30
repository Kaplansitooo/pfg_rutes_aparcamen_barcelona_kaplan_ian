from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.connexio import ErrorConfiguracio
from app.serveis.seguretat import (
    DURADA_SESSIO,
    clau_des_de_entorn,
    contrasenya_correcta,
    crear_testimoni,
    llegir_testimoni,
    resumir_contrasenya,
)

CLAU = "clau-de-prova-" + "x" * 32
ALTRA_CLAU = "una-altra-clau-" + "y" * 32


def test_el_resum_no_conte_la_contrasenya_i_canvia_cada_vegada():
    primer, segon = resumir_contrasenya("secret1234"), resumir_contrasenya("secret1234")
    assert "secret1234" not in primer
    assert primer.startswith("$argon2id$")
    assert primer != segon


def test_nomes_s_accepta_la_contrasenya_correcta():
    resum = resumir_contrasenya("secret1234")
    assert contrasenya_correcta("secret1234", resum)
    assert not contrasenya_correcta("Secret1234", resum)


def test_sense_resum_o_amb_un_resum_trencat_no_s_entra():
    assert not contrasenya_correcta("contrasenya fictícia", None)
    assert not contrasenya_correcta("secret1234", "no-es-un-resum")


def test_un_testimoni_valid_retorna_l_usuari():
    assert llegir_testimoni(crear_testimoni("7", CLAU), CLAU) == "7"


def test_un_testimoni_caducat_no_serveix():
    abans = datetime.now(timezone.utc) - DURADA_SESSIO - timedelta(minutes=1)
    assert llegir_testimoni(crear_testimoni("7", CLAU, abans), CLAU) is None


def test_un_testimoni_signat_amb_una_altra_clau_no_serveix():
    assert llegir_testimoni(crear_testimoni("7", ALTRA_CLAU), CLAU) is None


def test_un_testimoni_sense_signatura_no_serveix():
    dema = datetime.now(timezone.utc) + timedelta(days=1)
    assert llegir_testimoni(jwt.encode({"sub": "7", "exp": dema}, None, algorithm="none"), CLAU) is None
    assert llegir_testimoni("qualsevol cosa", CLAU) is None


def test_un_testimoni_sense_caducitat_no_serveix():
    assert llegir_testimoni(jwt.encode({"sub": "7"}, CLAU, algorithm="HS256"), CLAU) is None


def test_la_clau_ha_d_existir_i_ser_llarga():
    assert clau_des_de_entorn({"CLAU_JWT": f" {CLAU} "}) == CLAU
    for entorn in ({}, {"CLAU_JWT": "curta"}):
        with pytest.raises(ErrorConfiguracio):
            clau_des_de_entorn(entorn)
