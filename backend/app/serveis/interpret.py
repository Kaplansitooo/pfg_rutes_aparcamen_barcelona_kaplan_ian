from collections.abc import Callable, Sequence
from datetime import datetime
from zoneinfo import ZoneInfo

from app.algorismes.interpretacio import construir_instruccions, validar_resposta
from app.models import avis as avisos_models
from app.models.avis import Avis
from app.models.localitzacio import LlocTrobat, ResultatLocalitzacio
from app.models.peticio import LlocDemanat, PeticioRuta, ResultatInterpretacio
from app.serveis.proveidors_llm import ProveidorLlm

ZONA_HORARIA = ZoneInfo("Europe/Madrid")
MAX_CARACTERS_FRASE = 500

LocalitzarLloc = Callable[[str], ResultatLocalitzacio]


def ara_a_barcelona() -> datetime:
    return datetime.now(ZONA_HORARIA).replace(tzinfo=None, second=0, microsecond=0)


def _descriure_error(nom: str, error: Exception) -> str:
    codi = getattr(error, "code", None)
    return f"{nom}: {type(error).__name__}" + (f" {codi}" if isinstance(codi, int) else "")


def _demanar_peticio(
    frase: str, ara: datetime, proveidors: Sequence[tuple[str, ProveidorLlm]]
) -> tuple[PeticioRuta | None, str | None, tuple[str, ...]]:
    instruccions = construir_instruccions(ara)
    intents: list[str] = []
    for nom, proveidor in proveidors:
        try:
            return validar_resposta(proveidor(instruccions, frase), ara), nom, tuple(intents)
        except Exception as error:
            intents.append(_descriure_error(nom, error))
    return None, None, tuple(intents)


def _resoldre(lloc: LlocDemanat, localitzar_lloc: LocalitzarLloc) -> tuple[LlocTrobat | None, tuple[Avis, ...]]:
    for text in dict.fromkeys((lloc.nom_oficial, lloc.text_original)):
        resultat = localitzar_lloc(text)
        if resultat.lloc is not None:
            return resultat.lloc, resultat.avisos
    return None, (avisos_models.lloc_no_trobat(lloc.text_original),)


def interpretar(
    frase: str,
    ara: datetime,
    proveidors: Sequence[tuple[str, ProveidorLlm]],
    localitzar_lloc: LocalitzarLloc,
) -> ResultatInterpretacio:
    frase = frase.strip()
    if len(frase) > MAX_CARACTERS_FRASE:
        raise ValueError(f"La frase no pot tenir més de {MAX_CARACTERS_FRASE} caràcters.")
    if not frase:
        return ResultatInterpretacio(None, falta=("desti",), avisos=(avisos_models.FALTA_DESTI,))

    peticio, proveidor, intents = _demanar_peticio(frase, ara, proveidors)
    if peticio is None:
        return ResultatInterpretacio(None, avisos=(avisos_models.INTERPRET_NO_DISPONIBLE,), intents=intents)

    falta: list[str] = []
    avisos = list(peticio.avisos)
    trobats: dict[str, LlocTrobat | None] = {"origen": None, "desti": None}
    for camp, demanat in (("origen", peticio.origen), ("desti", peticio.desti)):
        if demanat is None:
            continue
        trobats[camp], avisos_lloc = _resoldre(demanat, localitzar_lloc)
        avisos.extend(avisos_lloc)
        if trobats[camp] is None:
            falta.append(camp)
    if peticio.desti is None:
        falta.append("desti")
        avisos.append(avisos_models.FALTA_DESTI)

    return ResultatInterpretacio(
        peticio, trobats["origen"], trobats["desti"], tuple(falta), tuple(avisos), proveidor, intents
    )
