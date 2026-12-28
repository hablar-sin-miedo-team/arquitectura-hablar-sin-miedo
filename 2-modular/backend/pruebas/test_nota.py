"""Pruebas de app/servicios/nota.py con los pesos del ADR-0010."""

import pytest

from app.modulos.analisis.servicios.nota import PESOS, PuntajeNoValido, calcular_nota, evaluar_nota

COMPLETO = {"velocidad": 80, "muletillas": 60, "tono": 70, "cuerpo": 90, "coherencia": 50}


def test_los_pesos_suman_100():
    assert sum(PESOS.values()) == 100


def test_nota_con_todos_los_analisis():
    # 80*15 + 60*15 + 70*10 + 90*30 + 50*30 = 7000, entre 100 = 70
    assert calcular_nota(COMPLETO) == 70


def test_sin_documento_la_voz_pesa_57_y_el_cuerpo_43():
    voz_perfecta = {"velocidad": 100, "muletillas": 100, "tono": 100, "cuerpo": 0}
    cuerpo_perfecto = {"velocidad": 0, "muletillas": 0, "tono": 0, "cuerpo": 100}

    assert calcular_nota(voz_perfecta) == 57
    assert calcular_nota(cuerpo_perfecto) == 43


@pytest.mark.parametrize("sin_coherencia", [{}, {"coherencia": None}])
def test_no_subir_documento_no_baja_la_nota(sin_coherencia):
    puntajes = {"velocidad": 80, "muletillas": 80, "tono": 80, "cuerpo": 80}
    assert calcular_nota({**puntajes, **sin_coherencia}) == 80


def test_si_falla_un_analisis_su_peso_se_reparte():
    # Quedan velocidad (15) y cuerpo (30): (90*15 + 60*30) / 45 = 70
    assert calcular_nota({"velocidad": 90, "muletillas": None, "cuerpo": 60}) == 70


def test_un_solo_analisis_da_su_mismo_puntaje():
    assert calcular_nota({"tono": 73}) == 73


def test_un_puntaje_de_cero_si_cuenta():
    assert calcular_nota({"velocidad": 0, "muletillas": 100}) == 50


def test_el_medio_punto_sube():
    # (80 + 81) / 2 = 80.5
    assert calcular_nota({"velocidad": 80, "muletillas": 81}) == 81


@pytest.mark.parametrize("puntajes", [{}, {"velocidad": None}, {"transcripcion": 100}])
def test_sin_ningun_analisis_no_hay_nota(puntajes):
    assert calcular_nota(puntajes) is None
    assert evaluar_nota(puntajes) is None


@pytest.mark.parametrize("puntaje", [-1, 101])
def test_puntaje_fuera_de_rango(puntaje):
    with pytest.raises(PuntajeNoValido):
        calcular_nota({"velocidad": puntaje})


@pytest.mark.parametrize(
    ("nota", "mensaje", "color"),
    [
        (100, "¡Excelente!", "verde"),
        (90, "¡Excelente!", "verde"),
        (89, "Muy bien", "verde_claro"),
        (75, "Muy bien", "verde_claro"),
        (74, "Bien, vas mejorando", "ambar"),
        (60, "Bien, vas mejorando", "ambar"),
        (59, "Por mejorar", "naranja"),
        (40, "Por mejorar", "naranja"),
        (39, "Sigue practicando", "coral"),
        (0, "Sigue practicando", "coral"),
    ],
)
def test_mensaje_y_color_por_nivel(nota, mensaje, color):
    resultado = evaluar_nota({"velocidad": nota})

    assert resultado.nota_general == nota
    assert resultado.mensaje == mensaje
    assert resultado.color == color
