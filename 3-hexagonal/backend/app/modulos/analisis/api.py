"""Lo único que otros módulos pueden usar de Análisis (ADR-0012).

Por ahora une aquí cada puerto con su adaptador; en el siguiente paso lo hará main.py.
"""

from app.modulos.analisis.adaptadores.salida.groq_whisper import TranscriptorGroq
from app.modulos.analisis.adaptadores.salida.praat import MedidorPraat
from app.modulos.analisis.aplicacion.tono import analizar_tono as _analizar_tono
from app.modulos.analisis.aplicacion.transcripcion import transcribir as _transcribir
from app.modulos.analisis.dominio.nota import calcular_nota
from app.modulos.analisis.dominio.tono import ResultadoTono
from app.modulos.analisis.dominio.transcripcion import TAMANO_MAXIMO, Transcripcion
from app.modulos.analisis.dominio.velocidad import analizar_velocidad


def transcribir(contenido: bytes, nombre: str) -> Transcripcion:
    return _transcribir(contenido, nombre, TranscriptorGroq())


def analizar_tono(contenido: bytes) -> ResultadoTono:
    return _analizar_tono(contenido, MedidorPraat())


__all__ = [
    "TAMANO_MAXIMO",
    "analizar_tono",
    "analizar_velocidad",
    "calcular_nota",
    "transcribir",
]
