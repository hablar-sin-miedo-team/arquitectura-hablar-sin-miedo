"""Pruebas de la categoría, el puntaje y los consejos del tono (HSM-36, ADR-0017)."""

import json
from dataclasses import asdict, replace

import numpy as np
import pytest

from app.modulos.analisis.adaptadores.salida import praat
from app.modulos.analisis.dominio import tono
from pruebas.sonidos import silencio, voz


# Una voz natural: ni plana ni agitada, sin saltos ni temblor.
def analizar_tono(onda):
    """El recorrido completo: medir con Praat y evaluar en el dominio."""
    return tono.evaluar(praat.medir(onda))


NATURAL = tono.Medidas(
    segundos_con_voz=60.0,
    altura_habitual_hz=150,
    rango_semitonos=7.0,
    saltos_por_minuto=0.0,
    volumen_db=-20.0,
    variacion_volumen_db=4.0,
    jitter_por_ciento=1.0,
    shimmer_por_ciento=8.0,
)


def con(**cambios) -> tono.Medidas:
    return replace(NATURAL, **cambios)


# --- Categoría ---


@pytest.mark.parametrize(
    ("medidas", "categoria"),
    [
        (NATURAL, "estable"),
        (con(rango_semitonos=4.0), "estable"),
        (con(rango_semitonos=12.0), "estable"),
        (con(rango_semitonos=3.9), "monotono"),
        (con(rango_semitonos=12.1), "nervioso"),
        (con(saltos_por_minuto=10.0), "estable"),
        (con(saltos_por_minuto=10.1), "nervioso"),
        (con(jitter_por_ciento=2.1), "nervioso"),
        (con(shimmer_por_ciento=15.1), "nervioso"),
        # Plana y temblorosa: pesan más los nervios.
        (con(rango_semitonos=2.0, shimmer_por_ciento=20.0), "nervioso"),
        (con(segundos_con_voz=4.9), "sin_voz"),
    ],
)
def test_categoria(medidas, categoria):
    assert tono.clasificar(medidas) == categoria


# --- Puntaje ---


@pytest.mark.parametrize(
    ("medidas", "puntaje"),
    [
        (NATURAL, 100),
        (con(rango_semitonos=3.0), 60),
        (con(rango_semitonos=13.0), 70),
        (con(saltos_por_minuto=5.0), 100),
        (con(saltos_por_minuto=6.0), 95),
        (con(saltos_por_minuto=11.0), 90),
        (con(shimmer_por_ciento=16.0), 90),
        # Agitada, con muchos saltos y temblor: 70 - 10 - 10.
        (con(rango_semitonos=13.0, saltos_por_minuto=11.0, jitter_por_ciento=3.0), 50),
    ],
)
def test_puntaje(medidas, puntaje):
    assert tono.calcular_puntaje(medidas) == puntaje


def test_sin_voz_suficiente_no_hay_puntaje():
    assert tono.calcular_puntaje(con(segundos_con_voz=3.0)) is None


def test_sin_medidas_de_temblor_no_se_descuenta():
    medidas = con(jitter_por_ciento=None, shimmer_por_ciento=None)

    assert tono.calcular_puntaje(medidas) == 100


# --- Consejos ---


def test_una_voz_natural_no_necesita_consejos():
    assert tono.elegir_consejos(NATURAL) == []


def test_cada_senal_trae_su_consejo():
    medidas = con(volumen_db=-40.0, saltos_por_minuto=6.0, shimmer_por_ciento=16.0)

    assert tono.elegir_consejos(medidas) == [
        tono.CONSEJOS["volumen_bajo"],
        tono.CONSEJOS["saltos"],
        tono.CONSEJOS["temblor"],
    ]


# --- De la onda al resultado ---


def test_una_voz_plana_sale_monotona_con_su_mensaje():
    resultado = analizar_tono(voz(150, 10))

    assert resultado.categoria == "monotono"
    assert resultado.mensaje == tono.MENSAJES["monotono"]
    assert resultado.puntaje == 60


def test_una_voz_con_entonacion_sale_estable():
    # Sube y baja 4 semitonos una vez cada 2 segundos.
    resultado = analizar_tono(voz(lambda t: 150 * 2 ** (4 * np.sin(np.pi * t) / 12), 10))

    assert resultado.categoria == "estable"
    assert resultado.puntaje == 100


def test_el_silencio_no_tiene_puntaje_ni_consejos():
    resultado = analizar_tono(silencio(5))

    assert resultado.categoria == "sin_voz"
    assert resultado.puntaje is None
    assert resultado.consejos == []


def test_el_resultado_se_puede_guardar_como_json():
    resultado = asdict(analizar_tono(voz(150, 6)))

    # Se guarda en la columna jsonb de la etapa: sin tipos de numpy.
    assert json.loads(json.dumps(resultado)) == resultado
    assert set(resultado) == {"categoria", "mensaje", "medidas", "consejos", "puntaje"}
    assert resultado["medidas"]["altura_habitual_hz"] == pytest.approx(150, abs=1)
