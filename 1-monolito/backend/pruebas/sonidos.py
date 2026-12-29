"""Sonidos inventados para las pruebas del audio y del tono (HSM-36). Sin red ni archivos."""

import io

import av
import numpy as np

TASA = 16_000


def voz(alturas_hz, segundos: float, temblor: float = 0.0, volumen: float = 0.3) -> np.ndarray:
    """Imita una voz: una onda con armónicos que sigue la altura pedida.

    `alturas_hz` es un número (voz plana) o una función del tiempo en segundos (voz que
    sube y baja). `temblor` cambia la fuerza de cada vibración al azar (0 = firme).
    """
    t = np.arange(int(segundos * TASA)) / TASA
    altura = alturas_hz(t) if callable(alturas_hz) else np.full_like(t, alturas_hz)
    fase = 2 * np.pi * np.cumsum(altura) / TASA
    onda = sum(np.sin(fase * n) / n for n in range(1, 6))
    if temblor:
        azar = np.random.default_rng(1)
        # Un valor de fuerza por cada vibración, para que cambie de una vibración a otra.
        vibraciones = np.floor(fase / (2 * np.pi)).astype(int)
        fuerza = 1 + temblor * azar.standard_normal(vibraciones.max() + 1)
        onda = onda * fuerza[vibraciones]
    return (volumen * onda / np.abs(onda).max()).astype(np.float32)


def silencio(segundos: float) -> np.ndarray:
    return np.zeros(int(segundos * TASA), dtype=np.float32)


def como_archivo(onda: np.ndarray, formato: str = "webm", tasa: int = TASA, canales: int = 1):
    """Guarda la onda (a 16 kHz) como webm con Opus, igual que el navegador, o como wav.

    `tasa` es la frecuencia del archivo: la onda se convierte a ella antes de guardarla.
    """
    salida = io.BytesIO()
    codec, tasa_archivo = ("libopus", 48_000) if formato == "webm" else ("pcm_s16le", tasa)
    capa = "mono" if canales == 1 else "stereo"
    with av.open(salida, "w", format=formato) as archivo:
        pista = archivo.add_stream(codec, rate=tasa_archivo, layout=capa)
        datos = np.tile(onda, (canales, 1)) if canales > 1 else onda[np.newaxis, :]
        cuadro = av.AudioFrame.from_ndarray(
            np.ascontiguousarray(datos, dtype=np.float32), format="fltp", layout=capa
        )
        cuadro.sample_rate = TASA
        formato_pista = pista.codec_context.format.name
        conversor = av.AudioResampler(format=formato_pista, layout=capa, rate=tasa_archivo)
        for parte in conversor.resample(cuadro) + conversor.resample(None):
            for paquete in pista.encode(parte):
                archivo.mux(paquete)
        for paquete in pista.encode(None):
            archivo.mux(paquete)
    return salida.getvalue()
