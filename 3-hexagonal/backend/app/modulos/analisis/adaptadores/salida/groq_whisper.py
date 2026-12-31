"""Adaptador de salida: cumple el puerto Transcriptor con Whisper en Groq (HSM-13)."""

import httpx2

from app.compartido import config
from app.modulos.analisis.dominio.transcripcion import ErrorTranscripcion, Transcripcion

URL = "https://api.groq.com/openai/v1/audio/transcriptions"
MODELO = "whisper-large-v3-turbo"
# Whisper tiende a borrar las muletillas; este texto de ejemplo lo anima a escribirlas.
EJEMPLO_CON_MULETILLAS = "Eh, este, o sea, bueno, entonces, mmm, ya."


def transcribir_audio(
    contenido: bytes, nombre: str, cliente: httpx2.Client | None = None
) -> dict:
    """Envía el audio a Groq y devuelve la respuesta con el texto y la hora de cada palabra."""
    if not config.GROQ_API_KEY:
        raise ErrorTranscripcion("Falta GROQ_API_KEY en el archivo .env")

    datos = {
        "model": MODELO,
        "language": "es",
        "prompt": EJEMPLO_CON_MULETILLAS,
        "response_format": "verbose_json",
        "timestamp_granularities[]": "word",
    }
    cliente_propio = cliente is None
    cliente = cliente or httpx2.Client(timeout=60)
    try:
        respuesta = cliente.post(
            URL,
            headers={"Authorization": f"Bearer {config.GROQ_API_KEY}"},
            data=datos,
            files={"file": (nombre, contenido)},
        )
        respuesta.raise_for_status()
        return respuesta.json()
    except (httpx2.HTTPError, ValueError) as error:
        raise ErrorTranscripcion("Groq no pudo transcribir el audio") from error
    finally:
        if cliente_propio:
            cliente.close()


class TranscriptorGroq:
    def __init__(self, cliente: httpx2.Client | None = None):
        self._cliente = cliente

    def transcribir(self, contenido: bytes, nombre: str) -> Transcripcion:
        respuesta = transcribir_audio(contenido, nombre, self._cliente)
        return Transcripcion(
            texto=str(respuesta.get("text", "")).strip(),
            palabras=list(respuesta.get("words") or []),
            duracion=_segundos(respuesta.get("duration")),
        )


def _segundos(valor) -> float | None:
    try:
        return float(valor) if valor is not None else None
    except (TypeError, ValueError):
        return None
