"""Todo lo que se puede pedir a Análisis, con sus adaptadores ya puestos."""

from app.modulos.analisis.aplicacion import tono, transcripcion
from app.modulos.analisis.aplicacion.puertos import MedidorDeVoz, Transcriptor
from app.modulos.analisis.dominio.nota import calcular_nota
from app.modulos.analisis.dominio.tono import ResultadoTono
from app.modulos.analisis.dominio.transcripcion import TAMANO_MAXIMO, Transcripcion
from app.modulos.analisis.dominio.velocidad import ResultadoVelocidad, analizar_velocidad


class Analisis:
    TAMANO_MAXIMO = TAMANO_MAXIMO

    def __init__(self, transcriptor: Transcriptor, medidor: MedidorDeVoz):
        self._transcriptor = transcriptor
        self._medidor = medidor

    def transcribir(self, contenido: bytes, nombre: str) -> Transcripcion:
        return transcripcion.transcribir(contenido, nombre, self._transcriptor)

    def analizar_tono(self, contenido: bytes) -> ResultadoTono:
        return tono.analizar_tono(contenido, self._medidor)

    def analizar_velocidad(self, palabras: list[dict] | None) -> ResultadoVelocidad:
        return analizar_velocidad(palabras)

    def calcular_nota(self, puntajes: dict[str, int | None]) -> int | None:
        return calcular_nota(puntajes)
