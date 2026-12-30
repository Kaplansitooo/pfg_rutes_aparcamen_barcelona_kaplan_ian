from dataclasses import dataclass

from sqlalchemy import text
from sqlalchemy.engine import Connection

CERCAR_PER_CORREU = text(
    """
    SELECT id_usuari, correu, hash_contrasenya
    FROM app.usuari
    WHERE correu = :correu
    """
)

CERCAR_PER_ID = text(
    """
    SELECT id_usuari, correu, hash_contrasenya
    FROM app.usuari
    WHERE id_usuari = CAST(:id_usuari AS bigint)
    """
)

CREAR = text(
    """
    INSERT INTO app.usuari (correu, hash_contrasenya, data_alta)
    VALUES (:correu, :hash_contrasenya, now())
    ON CONFLICT (correu) DO NOTHING
    RETURNING id_usuari, correu, hash_contrasenya
    """
)

ELIMINAR = text("DELETE FROM app.usuari WHERE id_usuari = CAST(:id_usuari AS bigint)")


@dataclass(frozen=True)
class Usuari:
    id_usuari: str
    correu: str
    hash_contrasenya: str | None


def _usuari_des_de_fila(fila) -> Usuari | None:
    if fila is None:
        return None
    return Usuari(str(fila["id_usuari"]), fila["correu"], fila["hash_contrasenya"])


class RepositoriUsuaris:
    def __init__(self, connexio: Connection):
        self._connexio = connexio

    def _un(self, consulta, **parametres) -> Usuari | None:
        return _usuari_des_de_fila(self._connexio.execute(consulta, parametres).mappings().first())

    def cercar_per_correu(self, correu: str) -> Usuari | None:
        return self._un(CERCAR_PER_CORREU, correu=correu)

    def cercar_per_id(self, id_usuari: str) -> Usuari | None:
        return self._un(CERCAR_PER_ID, id_usuari=id_usuari)

    def crear(self, correu: str, hash_contrasenya: str) -> Usuari | None:
        return self._un(CREAR, correu=correu, hash_contrasenya=hash_contrasenya)

    def eliminar(self, id_usuari: str) -> None:
        self._connexio.execute(ELIMINAR, {"id_usuari": id_usuari})
