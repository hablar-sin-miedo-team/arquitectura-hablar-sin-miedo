"""Medalla por constancia (HSM-41, F25, RN-31).

Se gana al practicar 3 días seguidos. Se calcula con las fechas del historial, sin IA.
"""

from datetime import datetime, timedelta, timezone

DIAS_SEGUIDOS = 3
# Ecuador continental: UTC-5 todo el año, sin horario de verano.
HORA_ECUADOR = timezone(timedelta(hours=-5))


class FechaSinZona(ValueError):
    """La fecha no dice en qué zona horaria está."""


def contar_racha_maxima(fechas: list[datetime]) -> int:
    """Devuelve la mayor cantidad de días seguidos con práctica, en hora de Ecuador."""
    if any(fecha.tzinfo is None for fecha in fechas):
        raise FechaSinZona("Las fechas deben traer su zona horaria")

    dias = sorted({fecha.astimezone(HORA_ECUADOR).date() for fecha in fechas})
    racha_maxima = racha = 0
    anterior = None
    for dia in dias:
        es_seguido = anterior is not None and dia - anterior == timedelta(days=1)
        racha = racha + 1 if es_seguido else 1
        racha_maxima = max(racha_maxima, racha)
        anterior = dia
    return racha_maxima


def gana_medalla_constancia(fechas: list[datetime]) -> bool:
    """Indica si alguna vez practicó los días seguidos que pide la medalla."""
    return contar_racha_maxima(fechas) >= DIAS_SEGUIDOS
