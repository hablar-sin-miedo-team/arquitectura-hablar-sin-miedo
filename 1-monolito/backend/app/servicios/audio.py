"""Abrir el audio de una grabación para analizarlo en el servidor (HSM-36).

El navegador graba en webm con Opus (Chrome, Firefox) o en mp4 (Safari): formatos
comprimidos. PyAV, que trae ffmpeg dentro, los descomprime y devuelve la forma de la onda:
16 000 números por segundo entre -1 y 1, en un solo canal.

Es lógica local: no llama a ninguna API.
"""

import io

import av
import numpy as np

TASA = 16_000  # medidas por segundo; para la voz basta con 16 000


class AudioIlegible(Exception):
    """El archivo no se pudo abrir como audio."""


def abrir(contenido: bytes) -> np.ndarray:
    """Devuelve la onda del audio a 16 kHz en mono (float32, de -1 a 1)."""
    try:
        with av.open(io.BytesIO(contenido)) as archivo:
            if not archivo.streams.audio:
                raise AudioIlegible("El archivo no tiene audio.")
            # Convierte cualquier formato, canales y frecuencia a 16 kHz mono.
            conversor = av.AudioResampler(format="flt", layout="mono", rate=TASA)
            trozos = []
            for cuadro in archivo.decode(audio=0):
                trozos.extend(c.to_ndarray()[0] for c in conversor.resample(cuadro))
            # Lo que el conversor todavía tenía guardado.
            trozos.extend(c.to_ndarray()[0] for c in conversor.resample(None))
    except av.FFmpegError as error:
        raise AudioIlegible("No se pudo leer el audio.") from error
    if not trozos:
        raise AudioIlegible("El audio está vacío.")
    return np.concatenate(trozos)
