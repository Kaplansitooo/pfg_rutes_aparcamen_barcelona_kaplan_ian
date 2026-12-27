import re
from collections.abc import Sequence

from app.algorismes.localitzacio import tokens_significatius

PATRO_POSSESSIU = re.compile(r"['’]s\b", re.IGNORECASE)


def _paraules(nom: str) -> frozenset[str]:
    return frozenset(tokens_significatius(PATRO_POSSESSIU.sub("s", nom)))


def filtrar_per_nom(candidats: Sequence, nom: str | None) -> list:
    demanades = _paraules(nom) if nom else frozenset()
    if not demanades:
        return list(candidats)
    return [c for c in candidats if c.nom and demanades <= _paraules(c.nom)]