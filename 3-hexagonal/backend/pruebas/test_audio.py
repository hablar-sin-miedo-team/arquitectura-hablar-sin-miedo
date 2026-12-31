"""Pruebas de el adaptador de audio: abrir el audio con PyAV (HSM-36)."""

import numpy as np
import pytest

from app.modulos.analisis.adaptadores.salida import audio
from pruebas.sonidos import como_archivo, voz


def frecuencia_principal(onda: np.ndarray) -> float:
    espectro = np.abs(np.fft.rfft(onda))
    return float(np.fft.rfftfreq(len(onda), 1 / audio.TASA)[espectro.argmax()])


def test_abre_el_webm_del_navegador_a_16_khz_en_mono():
    archivo = como_archivo(voz(200, 2.0), "webm")

    onda = audio.abrir(archivo)

    assert onda.dtype == np.float32
    assert onda.ndim == 1
    # Opus agrega unos milisegundos al principio; la duración se mantiene.
    assert len(onda) / audio.TASA == pytest.approx(2.0, abs=0.05)
    assert np.abs(onda).max() <= 1.0
    assert frecuencia_principal(onda) == pytest.approx(200, abs=5)


def test_un_wav_en_estereo_y_a_otra_frecuencia_queda_igual():
    archivo = como_archivo(voz(150, 1.0), "wav", tasa=44_100, canales=2)

    onda = audio.abrir(archivo)

    assert len(onda) / audio.TASA == pytest.approx(1.0, abs=0.01)
    assert frecuencia_principal(onda) == pytest.approx(150, abs=5)


# Vacío, texto y un webm cortado: solo la cabecera.
NO_SON_AUDIO = [b"", b"esto no es un audio", b"\x1aE\xdf\xa3" + b"\x00" * 50]


@pytest.mark.parametrize("contenido", NO_SON_AUDIO)
def test_un_archivo_que_no_es_audio_no_se_puede_abrir(contenido):
    with pytest.raises(audio.AudioIlegible):
        audio.abrir(contenido)
