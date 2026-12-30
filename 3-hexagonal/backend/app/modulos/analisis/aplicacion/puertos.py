"""Lo que el análisis necesita de afuera. Lo cumplen los adaptadores de salida."""

from typing import Protocol

from app.modulos.analisis.dominio.tono import Medidas
from app.modulos.analisis.dominio.transcripcion import Transcripcion


class Transcriptor(Protocol):
    def transcribir(self, contenido: bytes, nombre: str) -> Transcripcion:
        """Convierte el audio en texto. Si no puede, lanza ErrorTranscripcion."""


class MedidorDeVoz(Protocol):
    def medir(self, contenido: bytes) -> Medidas:
        """Mide la voz de un audio. Si no puede abrirlo, lanza una excepción."""
