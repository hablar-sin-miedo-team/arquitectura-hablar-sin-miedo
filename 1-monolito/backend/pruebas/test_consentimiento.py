import pytest
from fastapi.testclient import TestClient

from app.main import app

cliente = TestClient(app)


def test_con_los_dos_permisos_acepta_y_crea_la_cookie():
    respuesta = cliente.post("/api/consentimientos", json={"voz": True, "camara": True})

    assert respuesta.status_code == 200
    assert respuesta.json() == {"aceptado": True}
    cookie = respuesta.headers["set-cookie"]
    assert "invitado=" in cookie
    assert "HttpOnly" in cookie


@pytest.mark.parametrize("voz, camara", [(False, True), (True, False), (False, False)])
def test_si_falta_un_permiso_no_crea_la_cookie(voz, camara):
    respuesta = cliente.post("/api/consentimientos", json={"voz": voz, "camara": camara})

    assert respuesta.status_code == 422
    assert "set-cookie" not in respuesta.headers


def test_cada_invitado_recibe_un_identificador_distinto():
    datos = {"voz": True, "camara": True}

    primero = cliente.post("/api/consentimientos", json=datos).headers["set-cookie"]
    segundo = cliente.post("/api/consentimientos", json=datos).headers["set-cookie"]

    assert primero != segundo
