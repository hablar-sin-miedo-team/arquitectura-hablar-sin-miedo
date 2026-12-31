"""Pruebas de app/servicios/tono.py con voces inventadas (HSM-36). Sin red ni archivos."""

import numpy as np
import pytest

from app.modulos.analisis.adaptadores.salida import praat as tono
from pruebas.sonidos import silencio, voz


def entonacion(altura: float, semitonos: float):
    """Voz que sube y baja `semitonos` alrededor de `altura`, una vez cada 2 segundos."""
    return lambda t: altura * 2 ** (semitonos * np.sin(2 * np.pi * 0.5 * t) / 12)


def quiebres(t):
    """Voz que salta de 150 a 240 Hz (8 semitonos) cada medio segundo."""
    return np.where((t * 2).astype(int) % 2, 150, 240)


# --- Altura ---


def test_mide_la_altura_cada_10_ms_sin_contar_el_silencio():
    tiempos, alturas = tono.medir_alturas(np.concatenate([voz(150, 3), silencio(2)]))

    assert len(alturas) == pytest.approx(500, abs=5)
    assert np.all(np.diff(tiempos) == pytest.approx(tono.PASO))
    assert np.median(alturas[alturas > 0]) == pytest.approx(150, abs=1)
    assert np.all(alturas[tiempos > 3.1] == 0)


def test_los_trozos_de_10_s_no_cortan_las_medidas():
    tiempos, alturas = tono.medir_alturas(voz(150, 25))

    huecos = np.diff(tiempos)
    # En cada unión de dos trozos (a los 10 y 20 s) faltan 3 medidas: 40 ms en vez de 10.
    uniones = np.abs(huecos - tono.PASO) > 1e-6
    assert list(np.round(tiempos[:-1][uniones])) == [10, 20]
    assert np.all(huecos[uniones] <= 0.04 + 1e-6)
    assert np.count_nonzero(alturas) / len(alturas) > 0.95


# --- Movimiento de la voz ---


def test_una_voz_plana_no_se_mueve():
    medidas = tono.medir(voz(150, 10))

    assert medidas.altura_habitual_hz == pytest.approx(150, abs=1)
    assert medidas.rango_semitonos < 0.5
    assert medidas.saltos_por_minuto == 0


def test_una_voz_con_entonacion_se_mueve_sin_saltos():
    medidas = tono.medir(voz(entonacion(150, 3), 10))

    assert 4 < medidas.rango_semitonos < 7
    assert medidas.saltos_por_minuto == 0


def test_el_movimiento_se_mide_igual_en_una_voz_grave_y_en_una_aguda():
    grave = tono.medir(voz(entonacion(110, 3), 10))
    aguda = tono.medir(voz(entonacion(220, 3), 10))

    assert grave.rango_semitonos == pytest.approx(aguda.rango_semitonos, abs=0.3)


def test_cuenta_los_quiebres_de_la_voz():
    tiempos, alturas = tono.medir_alturas(voz(quiebres, 10))

    # 19 cambios de altura en 10 s.
    assert tono.contar_saltos(tiempos, alturas) == pytest.approx(19, abs=2)


def test_una_pausa_entre_dos_alturas_no_es_un_salto():
    onda = np.concatenate([voz(150, 2), silencio(0.5), voz(240, 2)])
    tiempos, alturas = tono.medir_alturas(onda)

    assert tono.contar_saltos(tiempos, alturas) == 0


# --- Volumen y temblor ---


def test_una_voz_10_veces_mas_suave_tiene_20_db_menos():
    fuerte = tono.medir(voz(150, 5, volumen=0.3))
    suave = tono.medir(voz(150, 5, volumen=0.03))

    assert fuerte.volumen_db - suave.volumen_db == pytest.approx(20, abs=1)


def test_una_voz_que_tiembla_tiene_mas_shimmer():
    firme = tono.medir(voz(150, 10))
    temblorosa = tono.medir(voz(150, 10, temblor=0.25))

    assert firme.shimmer_por_ciento < 1
    assert temblorosa.shimmer_por_ciento > 10


# --- Sin voz ---


@pytest.mark.parametrize("onda", [silencio(3), np.zeros(0, dtype=np.float32), silencio(0.05)])
def test_sin_voz_no_hay_medidas(onda):
    medidas = tono.medir(onda)

    assert medidas.segundos_con_voz == 0
    assert medidas.altura_habitual_hz is None
    assert medidas.volumen_db is None
    assert medidas.jitter_por_ciento is None
