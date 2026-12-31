"""Caso de uso: analizar el tono de una exposición (HSM-36)."""

from app.modulos.analisis.aplicacion.puertos import MedidorDeVoz
from app.modulos.analisis.dominio.tono import ResultadoTono, evaluar


def analizar_tono(contenido: bytes, medidor: MedidorDeVoz) -> ResultadoTono:
    return evaluar(medidor.medir(contenido))
