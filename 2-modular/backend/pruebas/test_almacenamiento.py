"""Guardar y borrar audios: en la carpeta local o en Supabase Storage (con respuestas falsas)."""

import httpx2
import pytest

from app.modulos.practica.integraciones import almacenamiento

RUTA = "grabaciones/123/audio.webm"


@pytest.fixture
def local(monkeypatch, tmp_path):
    monkeypatch.setattr(almacenamiento.config, "SUPABASE_URL", "")
    monkeypatch.setattr(almacenamiento.config, "SUPABASE_SECRET_KEY", "")
    monkeypatch.setattr(almacenamiento, "CARPETA_LOCAL", tmp_path)
    return tmp_path


@pytest.fixture
def supabase(monkeypatch):
    monkeypatch.setattr(almacenamiento.config, "SUPABASE_URL", "https://abc.supabase.co/")
    monkeypatch.setattr(almacenamiento.config, "SUPABASE_SECRET_KEY", "sb_secret_de_prueba")


def cliente_falso(vistas: list, estado: int = 200) -> httpx2.Client:
    def responder(peticion: httpx2.Request) -> httpx2.Response:
        vistas.append(peticion)
        return httpx2.Response(estado, json={})

    return httpx2.Client(transport=httpx2.MockTransport(responder))


def test_sin_supabase_guarda_y_borra_en_la_carpeta_local(local):
    almacenamiento.guardar(RUTA, b"audio", "audio/webm")
    assert (local / RUTA).read_bytes() == b"audio"

    almacenamiento.borrar(RUTA)
    assert not (local / RUTA).exists()
    almacenamiento.borrar(RUTA)  # borrar dos veces no falla


def test_con_supabase_sube_al_bucket_audios(supabase):
    vistas = []

    almacenamiento.guardar(RUTA, b"audio", "audio/webm", cliente_falso(vistas))

    (peticion,) = vistas
    assert peticion.method == "POST"
    assert str(peticion.url) == f"https://abc.supabase.co/storage/v1/object/audios/{RUTA}"
    assert peticion.headers["apikey"] == "sb_secret_de_prueba"
    assert peticion.headers["content-type"] == "audio/webm"
    assert peticion.headers["x-upsert"] == "false"
    assert peticion.content == b"audio"
