"""Transcripción del audio de una exposición (HSM-13).

Las palabras salen como [{"word": "Hola", "start": 0.00, "end": 0.32}, ...],
que es lo que usan los análisis de velocidad y muletillas.
"""

from dataclasses import dataclass, field
from pathlib import Path

EXTENSIONES = {".flac", ".mp3", ".mp4", ".mpeg", ".mpga", ".m4a", ".ogg", ".wav", ".webm"}
TAMANO_MAXIMO = 25 * 1024 * 1024  # límite de Groq en el plan gratuito


class AudioNoValido(ValueError):
    """El archivo no se puede transcribir."""


class ErrorTranscripcion(Exception):
    """No se pudo obtener la transcripción."""


@dataclass
class Transcripcion:
    texto: str
    palabras: list[dict] = field(default_factory=list)
    duracion: float | None = None  # segundos que dura el audio, según Groq (HSM-64)


def validar_audio(contenido: bytes, nombre: str) -> None:
    if not contenido:
        raise AudioNoValido("El audio está vacío")
    if len(contenido) > TAMANO_MAXIMO:
        raise AudioNoValido("El audio pesa más de 25 MB")
    if Path(nombre).suffix.lower() not in EXTENSIONES:
        raise AudioNoValido("Formato de audio no admitido")
