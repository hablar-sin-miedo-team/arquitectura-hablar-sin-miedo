"""Pruebas de app/servicios/velocidad.py con datos armados a mano."""

import pytest

from app.modulos.analisis.servicios.velocidad import MENSAJES, analizar_velocidad, calcular_puntaje


def palabras_seguidas(cantidad: int, duracion: float) -> list[dict]:
    """Arma `cantidad` palabras pegadas (sin pausas) que ocupan `duracion` segundos."""
    espacio = duracion / cantidad
    return [
        {"word": f"palabra{i}", "start": i * espacio, "end": (i + 1) * espacio}
        for i in range(cantidad)
    ]


def con_silencio(silencio: float) -> list[dict]:
    """Dos palabras separadas por `silencio` segundos."""
    return [
        {"word": "Hola", "start": 0.0, "end": 1.0},
        {"word": "mundo", "start": 1.0 + silencio, "end": 1.5 + silencio},
    ]


# --- Velocidad ---


@pytest.mark.parametrize(
    ("ppm", "categoria"),
    [
        (60, "lento"),
        (99, "lento"),
        (100, "ideal"),
        (130, "ideal"),
        (150, "ideal"),
        (151, "algo_rapido"),
        (170, "algo_rapido"),
        (171, "muy_rapido"),
        (200, "muy_rapido"),
    ],
)
def test_categoria_por_velocidad(ppm, categoria):
    resultado = analizar_velocidad(palabras_seguidas(ppm, 60.0))

    assert resultado.total_palabras == ppm
    assert resultado.duracion_segundos == pytest.approx(60.0)
    assert resultado.palabras_por_minuto == ppm
    assert resultado.categoria == categoria
    assert resultado.mensaje == MENSAJES[categoria]
    assert resultado.pausas == []


def test_ppm_se_redondea_a_un_decimal():
    # 7 palabras en 3.3 s = 127.27... ppm -> 127.3
    resultado = analizar_velocidad(palabras_seguidas(7, 3.3))
    assert resultado.palabras_por_minuto == 127.3


# --- Pausas ---


def test_silencio_de_0_3_s_no_cuenta():
    resultado = analizar_velocidad(con_silencio(0.3))
    assert resultado.pausas == []
    assert resultado.pausas_por_tipo == {"normal": 0, "larga": 0, "muy_larga": 0}


@pytest.mark.parametrize(
    ("silencio", "tipo"),
    [
        (0.5, "normal"),
        (1.0, "normal"),
        (2.0, "normal"),
        (2.5, "larga"),
        (3.0, "larga"),
        (4.0, "muy_larga"),
    ],
)
def test_tipo_de_pausa(silencio, tipo):
    resultado = analizar_velocidad(con_silencio(silencio))

    assert len(resultado.pausas) == 1
    pausa = resultado.pausas[0]
    assert pausa.inicio == 1.0
    assert pausa.fin == pytest.approx(1.0 + silencio)
    assert pausa.duracion == silencio
    assert pausa.tipo == tipo
    assert resultado.pausas_por_tipo[tipo] == 1


def test_cuenta_pausas_por_tipo():
    palabras = [
        {"word": "Uno", "start": 0.0, "end": 0.5},
        {"word": "dos", "start": 1.5, "end": 2.0},  # 1 s -> normal
        {"word": "tres", "start": 4.5, "end": 5.0},  # 2.5 s -> larga
        {"word": "cuatro", "start": 9.0, "end": 9.5},  # 4 s -> muy_larga
        {"word": "cinco", "start": 9.8, "end": 10.0},  # 0.3 s -> no cuenta
        {"word": "seis", "start": 11.0, "end": 11.5},  # 1 s -> normal
    ]
    resultado = analizar_velocidad(palabras)

    assert [p.tipo for p in resultado.pausas] == ["normal", "larga", "muy_larga", "normal"]
    assert resultado.pausas_por_tipo == {"normal": 2, "larga": 1, "muy_larga": 1}


# --- Puntaje (ADR-0010) ---


@pytest.mark.parametrize(
    ("ppm", "puntaje"), [(130, 100), (99, 85), (160, 85), (200, 70)]
)
def test_puntaje_sin_pausas_largas(ppm, puntaje):
    # Sin pausas largas, las pausas valen 100 y se promedian con la velocidad.
    assert analizar_velocidad(palabras_seguidas(ppm, 60.0)).puntaje == puntaje


@pytest.mark.parametrize(
    ("largas", "muy_largas", "puntaje"),
    [
        (0, 0, 100),
        (1, 0, 98),  # promedio de 100 y 95 = 97.5, sube a 98
        (0, 1, 95),
        (2, 1, 90),
        (0, 10, 50),
        (5, 20, 50),  # las pausas no bajan de 0
    ],
)
def test_las_pausas_largas_descuentan(largas, muy_largas, puntaje):
    pausas = {"normal": 7, "larga": largas, "muy_larga": muy_largas}
    assert calcular_puntaje("ideal", pausas) == puntaje


def test_sin_palabras_no_hay_puntaje():
    assert analizar_velocidad([]).puntaje is None


# --- Casos especiales ---


@pytest.mark.parametrize("entrada", [[], None])
def test_lista_vacia(entrada):
    resultado = analizar_velocidad(entrada)

    assert resultado.categoria == "sin_datos"
    assert resultado.mensaje == MENSAJES["sin_datos"]
    assert resultado.total_palabras == 0
    assert resultado.palabras_por_minuto == 0.0
    assert resultado.pausas == []


def test_solo_puntuacion_y_espacios():
    palabras = [
        {"word": " ", "start": 0.0, "end": 0.1},
        {"word": ",", "start": 0.1, "end": 0.2},
        {"word": "...", "start": 0.2, "end": 0.5},
        {"word": "¿?", "start": 0.5, "end": 0.6},
        {"word": "", "start": 0.6, "end": 0.7},
    ]
    resultado = analizar_velocidad(palabras)
    assert resultado.categoria == "sin_datos"


def test_ignora_puntuacion_entre_palabras():
    palabras = [
        {"word": " Hola", "start": 0.0, "end": 0.4},
        {"word": ",", "start": 0.4, "end": 0.5},
        {"word": " mundo", "start": 0.5, "end": 0.9},
        {"word": ".", "start": 5.0, "end": 6.0},  # no alarga la duración
    ]
    resultado = analizar_velocidad(palabras)

    assert resultado.total_palabras == 2
    assert resultado.duracion_segundos == 0.9


def test_palabras_desordenadas():
    ordenadas = [
        {"word": "Hola", "start": 0.0, "end": 0.4},
        {"word": "a", "start": 0.5, "end": 0.6},
        {"word": "todos", "start": 2.0, "end": 2.5},  # 1.4 s -> normal
        {"word": "hoy", "start": 2.6, "end": 3.0},
    ]
    desordenadas = [ordenadas[2], ordenadas[0], ordenadas[3], ordenadas[1]]

    assert analizar_velocidad(desordenadas) == analizar_velocidad(ordenadas)
    resultado = analizar_velocidad(desordenadas)
    assert resultado.duracion_segundos == 3.0
    assert len(resultado.pausas) == 1
    assert resultado.pausas[0].inicio == 0.6
    assert resultado.pausas[0].fin == 2.0


def test_palabras_solapadas_no_dan_pausa_negativa():
    palabras = [
        {"word": "Hola", "start": 0.0, "end": 1.0},
        {"word": "a", "start": 0.8, "end": 1.2},  # empieza antes de que termine "Hola"
        {"word": "todos", "start": 1.1, "end": 3.0},  # solapa y termina más tarde
        {"word": "ya", "start": 2.0, "end": 2.5},  # queda dentro de "todos"
        {"word": "bien", "start": 4.0, "end": 4.5},  # 1 s desde el fin de "todos" (3.0)
    ]
    resultado = analizar_velocidad(palabras)

    assert all(p.duracion > 0 for p in resultado.pausas)
    assert len(resultado.pausas) == 1
    assert resultado.pausas[0].inicio == 3.0
    assert resultado.pausas[0].duracion == 1.0
    assert resultado.duracion_segundos == 4.5


# --- Habla suficiente ---


@pytest.mark.parametrize(
    ("cantidad", "duracion", "hay_voz"),
    [(1, 0.5, False), (9, 6.0, False), (10, 4.9, False), (10, 5.0, True)],
)
def test_minimo_de_habla_para_puntuar(cantidad, duracion, hay_voz):
    resultado = analizar_velocidad(palabras_seguidas(cantidad, duracion))

    assert (resultado.categoria != "sin_voz") == hay_voz
    assert (resultado.puntaje is not None) == hay_voz


def test_sin_voz_suficiente_igual_cuenta_las_pausas():
    resultado = analizar_velocidad(con_silencio(4.0))

    assert resultado.categoria == "sin_voz"
    assert resultado.mensaje == MENSAJES["sin_voz"]
    assert resultado.pausas_por_tipo["muy_larga"] == 1
