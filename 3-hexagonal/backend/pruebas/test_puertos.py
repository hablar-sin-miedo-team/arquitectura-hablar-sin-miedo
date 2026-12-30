"""Los casos de uso funcionan con adaptadores falsos: sin Groq y sin Praat (ADR-0013)."""

import pytest

from app.modulos.analisis.aplicacion.tono import analizar_tono
from app.modulos.analisis.aplicacion.transcripcion import transcribir
from app.modulos.analisis.dominio import tono
from app.modulos.analisis.dominio.transcripcion import AudioNoValido, Transcripcion


class MedidorFalso:
    def medir(self, contenido: bytes) -> tono.Medidas:
        return tono.Medidas(30.0, 150, 7.0, 0.0, -20.0, 4.0, 1.0, 8.0)


class TranscriptorFalso:
    def __init__(self):
        self.llamadas = 0

    def transcribir(self, contenido: bytes, nombre: str) -> Transcripcion:
        self.llamadas += 1
        return Transcripcion("Hola a todos.")


def test_el_tono_se_puntua_con_las_medidas_del_medidor():
    resultado = analizar_tono(b"audio", MedidorFalso())

    assert resultado.categoria == tono.ESTABLE
    assert resultado.puntaje == 100


def test_transcribe_con_el_transcriptor_que_le_pasen():
    assert transcribir(b"audio", "a.webm", TranscriptorFalso()).texto == "Hola a todos."


def test_un_audio_no_valido_no_llega_al_transcriptor():
    transcriptor = TranscriptorFalso()

    with pytest.raises(AudioNoValido):
        transcribir(b"", "a.webm", transcriptor)
    assert transcriptor.llamadas == 0
