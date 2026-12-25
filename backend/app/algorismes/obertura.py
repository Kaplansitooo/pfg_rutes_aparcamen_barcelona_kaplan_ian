from datetime import datetime

from app.algorismes.calendari import es_festiu
from app.models.aparcament import Interval


def dia_efectiu(moment: datetime) -> int:
    if es_festiu(moment.date()):
        return 7
    return moment.isoweekday()


def esta_obert(intervals: tuple[Interval, ...], moment: datetime) -> bool:
    dia = dia_efectiu(moment)
    minut = moment.hour * 60 + moment.minute
    return any(
        interval.dia == dia and interval.inici <= minut < interval.fi
        for interval in intervals
    )

def marge_dins_interval(intervals: tuple[Interval, ...], moment: datetime) -> int | None:
    dia = dia_efectiu(moment)
    minut = moment.hour * 60 + moment.minute
    marges = [
        min(minut - interval.inici, interval.fi - minut)
        for interval in intervals
        if interval.dia == dia and interval.inici <= minut < interval.fi
    ]
    return max(marges) if marges else None  