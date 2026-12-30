"""Pruebas de app/servicios/medallas.py."""

from datetime import datetime, timezone

import pytest

from app.modulos.entrenamiento.servicios.medallas import (
    FechaSinZona,
    contar_racha_maxima,
    gana_medalla_constancia,
)


def en_utc(mes: int, dia: int, hora: int = 15, anio: int = 2027) -> datetime:
    return datetime(anio, mes, dia, hora, tzinfo=timezone.utc)


@pytest.mark.parametrize(
    ("fechas", "racha"),
    [
        ([], 0),
        ([en_utc(1, 5)], 1),
        ([en_utc(1, 5), en_utc(1, 6)], 2),
        ([en_utc(1, 5), en_utc(1, 6), en_utc(1, 7)], 3),
        ([en_utc(1, 7), en_utc(1, 5), en_utc(1, 6)], 3),  # desordenadas
        ([en_utc(1, 5), en_utc(1, 5, 18), en_utc(1, 6)], 2),  # dos el mismo día
        ([en_utc(1, 5), en_utc(1, 7), en_utc(1, 9)], 1),  # un día sí y otro no
        ([en_utc(12, 31, anio=2026), en_utc(1, 1), en_utc(1, 2)], 3),  # cambio de año
    ],
)
def test_racha_maxima(fechas, racha):
    assert contar_racha_maxima(fechas) == racha


def test_la_medalla_pide_3_dias():
    assert not gana_medalla_constancia([en_utc(1, 5), en_utc(1, 6)])
    assert gana_medalla_constancia([en_utc(1, 5), en_utc(1, 6), en_utc(1, 7)])


def test_una_pausa_posterior_no_quita_la_medalla():
    fechas = [en_utc(1, 5), en_utc(1, 6), en_utc(1, 7), en_utc(1, 20)]
    assert gana_medalla_constancia(fechas)


def test_el_dia_se_cuenta_con_la_hora_de_ecuador():
    # 03:00 UTC del 6 son las 22:00 del 5 en Ecuador: es el mismo día que la anterior.
    assert contar_racha_maxima([en_utc(1, 5), en_utc(1, 6, 3)]) == 1


def test_fecha_sin_zona_horaria():
    with pytest.raises(FechaSinZona):
        contar_racha_maxima([datetime(2027, 1, 5)])
