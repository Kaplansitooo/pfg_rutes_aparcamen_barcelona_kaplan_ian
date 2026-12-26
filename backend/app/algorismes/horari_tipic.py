from app.models.aparcament import Interval
from app.models.horari_defecte import HORARI_DEFECTE

MINUTS_DIA = 1440
FRANJA_MIN = 30
PERCENTATGE_OBERT = 0.5
MINIM_MOSTRES = 30
FONT_DADES = "dades"
FONT_RESPATLLER = "respatller"


def _obert_en(intervals: tuple[Interval, ...], dia: int, minut: int) -> bool:
    return any(i.dia == dia and i.inici <= minut < i.fi for i in intervals)


def calcular_horari_tipic(horaris: list[tuple[Interval, ...]]) -> tuple[Interval, ...]:
    if not horaris:
        return ()
    resultat = []
    for dia in range(1, 8):
        inici_obert = None
        for franja in range(MINUTS_DIA // FRANJA_MIN + 1):
            minut = franja * FRANJA_MIN
            obert = False
            if minut < MINUTS_DIA:
                oberts = sum(1 for horari in horaris if _obert_en(horari, dia, minut))
                obert = oberts / len(horaris) >= PERCENTATGE_OBERT
            if obert and inici_obert is None:
                inici_obert = minut
            if not obert and inici_obert is not None:
                resultat.append(Interval(dia, inici_obert, minut))
                inici_obert = None
    return tuple(resultat)


def triar_horari_categoria(
    categoria: str, horaris: list[tuple[Interval, ...]]
) -> tuple[tuple[Interval, ...], str, int]:
    if len(horaris) >= MINIM_MOSTRES:
        intervals = calcular_horari_tipic(horaris)
        if intervals:
            return intervals, FONT_DADES, len(horaris)
    return HORARI_DEFECTE[categoria], FONT_RESPATLLER, len(horaris)