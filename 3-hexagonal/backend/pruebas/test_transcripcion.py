import httpx2
import pytest

from app.modulos.analisis.integraciones import groq_whisper
from app.modulos.analisis.servicios import transcripcion

RESPUESTA_GROQ = {
    "text": " Eh, hola a todos.",
    "words": [
        {"word": "Eh,", "start": 0.0, "end": 0.3},
        {"word": "hola", "start": 0.9, "end": 1.2},
    ],
    "duration": 1.25,
}


def cliente_falso(estado: int, cuerpo: dict, vistas: list | None = None) -> httpx2.Client:
    def responder(peticion: httpx2.Request) -> httpx2.Response:
        if vistas is not None:
            vistas.append(peticion)
        return httpx2.Response(estado, json=cuerpo)

    return httpx2.Client(transport=httpx2.MockTransport(responder))


@pytest.fixture(autouse=True)
def clave_de_prueba(monkeypatch):
    monkeypatch.setattr(groq_whisper.config, "GROQ_API_KEY", "clave-de-prueba")


def test_devuelve_texto_y_palabras_con_hora():
    resultado = transcripcion.transcribir(b"audio", "a.webm", cliente_falso(200, RESPUESTA_GROQ))

    assert resultado.texto == "Eh, hola a todos."
    assert resultado.palabras == RESPUESTA_GROQ["words"]
    assert resultado.duracion == 1.25


def test_sin_duracion_en_la_respuesta_queda_vacia():
    cuerpo = {k: v for k, v in RESPUESTA_GROQ.items() if k != "duration"}

    resultado = transcripcion.transcribir(b"audio", "a.webm", cliente_falso(200, cuerpo))

    assert resultado.duracion is None


def test_pide_espanol_y_hora_por_palabra():
    vistas: list = []
    transcripcion.transcribir(b"audio", "a.webm", cliente_falso(200, RESPUESTA_GROQ, vistas))

    cuerpo = vistas[0].read()
    assert b"whisper-large-v3-turbo" in cuerpo
    assert b'name="language"\r\n\r\nes' in cuerpo
    assert b'name="timestamp_granularities[]"\r\n\r\nword' in cuerpo


@pytest.mark.parametrize(
    ("contenido", "nombre"),
    [(b"", "a.webm"), (b"audio", "a.txt"), (b"x" * (25 * 1024 * 1024 + 1), "a.webm")],
)
def test_rechaza_audio_no_valido(contenido, nombre):
    with pytest.raises(transcripcion.AudioNoValido):
        transcripcion.transcribir(contenido, nombre)


def test_sin_clave_avisa(monkeypatch):
    monkeypatch.setattr(groq_whisper.config, "GROQ_API_KEY", "")

    with pytest.raises(groq_whisper.ErrorTranscripcion):
        transcripcion.transcribir(b"audio", "a.webm")


def test_error_de_groq_no_expone_la_clave():
    with pytest.raises(groq_whisper.ErrorTranscripcion) as error:
        transcripcion.transcribir(b"audio", "a.webm", cliente_falso(500, {"error": "x"}))

    assert "clave-de-prueba" not in str(error.value)
