"""Llamada a Whisper en Groq para convertir audio en texto (HSM-13)."""

import httpx2

from app.compartido import config

URL = "https://api.groq.com/openai/v1/audio/transcriptions"
MODELO = "whisper-large-v3-turbo"
# Whisper tiende a borrar las muletillas; este texto de ejemplo lo anima a escribirlas.
EJEMPLO_CON_MULETILLAS = "Eh, este, o sea, bueno, entonces, mmm, ya."


class ErrorTranscripcion(Exception):
    """No se pudo obtener la transcripción."""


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
