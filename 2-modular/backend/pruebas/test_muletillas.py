import pytest

from app.modulos.analisis.servicios.muletillas import analizar_muletillas, calcular_puntaje


def hablar(frase, segundos_por_palabra=0.5):
    """Convierte una frase en palabras con hora, como las da la transcripción."""
    return [
        {"word": w, "start": i * segundos_por_palabra, "end": (i + 1) * segundos_por_palabra}
        for i, w in enumerate(frase.split())
    ]


LIMPIA = "Hoy voy a explicar cómo se forma la lluvia en nuestro planeta"


def test_sin_muletillas_saca_100():
    resultado = analizar_muletillas(hablar(LIMPIA))
    assert resultado.total_muletillas == 0
    assert resultado.puntaje == 100


def test_cuenta_muletillas_con_signos_y_mayusculas():
    resultado = analizar_muletillas(
        hablar("Eh, este... BUENO, entonces ya la lluvia cae del cielo")
    )
    assert resultado.muletillas == {"eh": 1, "este": 1, "bueno": 1, "entonces": 1, "ya": 1}


def test_o_sea_cuenta_como_una_sola():
    resultado = analizar_muletillas(hablar("o sea la lluvia cae o sea baja desde las nubes"))
    assert resultado.muletillas == {"o sea": 2}
    assert resultado.total_muletillas == 2


def test_detecta_palabras_repetidas_seguidas():
    resultado = analizar_muletillas(hablar("la la lluvia cae cae cae desde las nubes del cielo"))
    assert resultado.repeticiones == {"la": 1, "cae": 2}


def test_muletilla_repetida_no_se_cuenta_dos_veces():
    resultado = analizar_muletillas(hablar("eh eh la lluvia cae desde las nubes del cielo"))
    assert resultado.total_muletillas == 2
    assert resultado.total_repeticiones == 0


@pytest.mark.parametrize(
    ("por_minuto", "puntaje"), [(0, 100), (2, 100), (2.1, 80), (5, 80), (10, 60), (10.1, 40)]
)
def test_bordes_de_la_escala(por_minuto, puntaje):
    assert calcular_puntaje(por_minuto) == puntaje


@pytest.mark.parametrize("palabras", [None, [], hablar("eh este bueno")])
def test_con_pocas_palabras_no_hay_puntaje(palabras):
    assert analizar_muletillas(palabras).puntaje is None


def test_el_mensaje_nombra_la_muletilla_mas_usada():
    resultado = analizar_muletillas(hablar("este la este lluvia este cae desde las nubes eh"))
    assert '"este"' in resultado.mensaje
