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
    assert "Max-Age=86400" in cookie


@pytest.mark.parametrize("voz, camara", [(False, True), (True, False), (False, False)])
def test_si_falta_un_permiso_no_crea_la_cookie(voz, camara):
    respuesta = cliente.post("/api/consentimientos", json={"voz": voz, "camara": camara})

    assert respuesta.status_code == 422
    assert "set-cookie" not in respuesta.headers


def _aceptar(cookie: str | None = None) -> str:
    cliente.cookies.clear()
    cabeceras = {"cookie": f"invitado={cookie}"} if cookie else {}
    datos = {"voz": True, "camara": True}
    respuesta = cliente.post("/api/consentimientos", json=datos, headers=cabeceras)
    return respuesta.cookies["invitado"]


def test_cada_invitado_nuevo_recibe_un_identificador_distinto():
    assert _aceptar() != _aceptar()


def test_quien_ya_es_invitado_conserva_su_identificador():
    primero = _aceptar()

    assert _aceptar(primero) == primero


def test_una_cookie_que_no_es_uuid_se_reemplaza():
    assert _aceptar("inventado") != "inventado"
