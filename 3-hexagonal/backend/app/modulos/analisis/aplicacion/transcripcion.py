"""Caso de uso: transcribir el audio de una exposición (HSM-13)."""

from app.modulos.analisis.aplicacion.puertos import Transcriptor
from app.modulos.analisis.dominio.transcripcion import Transcripcion, validar_audio


def transcribir(contenido: bytes, nombre: str, transcriptor: Transcriptor) -> Transcripcion:
    """Valida el audio antes de enviarlo y devuelve el texto y las palabras con su hora."""
    validar_audio(contenido, nombre)
    return transcriptor.transcribir(contenido, nombre)
