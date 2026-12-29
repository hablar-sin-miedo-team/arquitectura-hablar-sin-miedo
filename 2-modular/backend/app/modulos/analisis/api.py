"""Lo único que otros módulos pueden usar de Análisis (ADR-0012)."""

from app.modulos.analisis.servicios.audio import abrir
from app.modulos.analisis.servicios.muletillas import analizar_muletillas
from app.modulos.analisis.servicios.nota import calcular_nota
from app.modulos.analisis.servicios.tono import analizar_tono
from app.modulos.analisis.servicios.transcripcion import TAMANO_MAXIMO, transcribir
from app.modulos.analisis.servicios.velocidad import analizar_velocidad

__all__ = [
    "TAMANO_MAXIMO",
    "abrir",
    "analizar_muletillas",
    "analizar_tono",
    "analizar_velocidad",
    "calcular_nota",
    "transcribir",
]
