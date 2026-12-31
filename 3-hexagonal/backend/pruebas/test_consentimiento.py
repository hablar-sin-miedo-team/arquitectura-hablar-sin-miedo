"""Consentimiento del invitado, con un repositorio falso en memoria (sin base de datos).

El SQL de verdad se prueba en pruebas/base/test_repositorio_invitados.py.
"""

import threading
import time

import pytest
from fastapi.testclient import TestClient

from app.main import app, identidad
from app.modulos.identidad.adaptadores.salida import repositorios as repositorio
from app.modulos.identidad.aplicacion import limites
from app.modulos.identidad.dominio.invitado import (
    VERSION_VIGENTE,
    DemasiadosInvitados,
    hash_del_token,
)

cliente = TestClient(app)
DATOS = {"voz": True, "camara": True}


class RepositorioFalso:
    """Guarda invitados y consentimientos en memoria, como lo haría la base."""

    def __init__(self):
        self.invitados = {}  # token_hash -> id
        self.vencidos = set()
        self.consentimientos = set()  # (invitado_id, tipo, version)

    def crear(self, token_hash, version_consentimiento):
        self.invitados[token_hash] = f"id-{len(self.invitados) + 1}"
        self.guardar_consentimientos(self.invitados[token_hash], version_consentimiento)
        return self.invitados[token_hash]

    def buscar_vigente(self, token_hash):
        if token_hash in self.vencidos:
            return None
        return self.invitados.get(token_hash)

    def guardar_consentimientos(self, invitado_id, version):
        for tipo in repositorio.TIPOS_CONSENTIMIENTO:
            self.consentimientos.add((invitado_id, tipo, version))

    def acepto(self, invitado_id, version):
        return all((invitado_id, t, version) in self.consentimientos for t in ("voz", "camara"))


@pytest.fixture(autouse=True)
def falso(monkeypatch):
    repo = RepositorioFalso()
    for nombre in ("crear", "buscar_vigente", "guardar_consentimientos", "acepto"):
        monkeypatch.setattr(repositorio, nombre, getattr(repo, nombre))
    monkeypatch.setattr(limites, "_creados", {})  # cada prueba empieza sin invitados contados
    monkeypatch.setattr(limites, "INVITADOS_POR_HORA", 5)  # en producción, 50 (config)
    cliente.cookies.clear()
    return repo


def _aceptar(cookie=None, **otras):
    cliente.cookies.clear()
    cabeceras = {"cookie": f"invitado={cookie}"} if cookie else {}
    cabeceras.update(otras)
    return cliente.post("/api/consentimientos", json=DATOS, headers=cabeceras)


def _actual(cookie=None):
    cliente.cookies.clear()
    cabeceras = {"cookie": f"invitado={cookie}"} if cookie else {}
    return cliente.get("/api/consentimientos/actual", headers=cabeceras).json()


def test_con_los_dos_permisos_guarda_y_crea_la_cookie(falso):
    respuesta = _aceptar()

    assert respuesta.status_code == 200
    assert respuesta.json() == {"aceptado": True}
    cookie = respuesta.headers["set-cookie"]
    assert "invitado=" in cookie
    assert "HttpOnly" in cookie
    assert "Max-Age=86400" in cookie
    assert falso.consentimientos == {
        ("id-1", "voz", VERSION_VIGENTE),
        ("id-1", "camara", VERSION_VIGENTE),
    }


@pytest.mark.parametrize("voz, camara", [(False, True), (True, False), (False, False)])
def test_si_falta_un_permiso_no_guarda_ni_crea_la_cookie(falso, voz, camara):
    respuesta = cliente.post("/api/consentimientos", json={"voz": voz, "camara": camara})

    assert respuesta.status_code == 422
    assert "set-cookie" not in respuesta.headers
    assert not falso.invitados and not falso.consentimientos


def test_en_la_base_va_el_hash_y_nunca_el_token(falso):
    token = _aceptar().cookies["invitado"]

    assert list(falso.invitados) == [hash_del_token(token)]
    assert token not in falso.invitados


def test_cada_invitado_nuevo_recibe_un_token_distinto():
    assert _aceptar().cookies["invitado"] != _aceptar().cookies["invitado"]


def test_quien_ya_es_invitado_conserva_su_token_y_no_se_duplica(falso):
    token = _aceptar().cookies["invitado"]

    assert _aceptar(token).cookies["invitado"] == token
    assert len(falso.invitados) == 1
    assert len(falso.consentimientos) == 2


def test_una_cookie_inventada_crea_un_invitado_nuevo(falso):
    assert _aceptar("inventado").cookies["invitado"] != "inventado"
    assert len(falso.invitados) == 1


def test_un_invitado_vencido_recibe_uno_nuevo(falso):
    token = _aceptar().cookies["invitado"]
    falso.vencidos.add(hash_del_token(token))

    assert _aceptar(token).cookies["invitado"] != token


def test_actual_sin_cookie_no_acepto():
    assert _actual() == {"aceptado": False}


def test_actual_despues_de_aceptar():
    token = _aceptar().cookies["invitado"]

    assert _actual(token) == {"aceptado": True, "version": VERSION_VIGENTE}


def test_actual_con_cookie_inventada_no_acepto():
    assert _actual("inventado") == {"aceptado": False}


def test_si_la_base_no_responde_contesta_503(monkeypatch):
    from psycopg import OperationalError

    def sin_base(_):
        raise OperationalError("sin conexión")

    monkeypatch.setattr(repositorio, "buscar_vigente", sin_base)
    respuesta = _aceptar("cualquiera")

    assert respuesta.status_code == 503
    assert respuesta.json() == {"detail": "La base de datos no responde."}


def test_desde_una_conexion_hay_un_maximo_de_invitados_por_hora(falso):
    for _ in range(limites.INVITADOS_POR_HORA):
        assert _aceptar().status_code == 200

    respuesta = _aceptar()

    assert respuesta.status_code == 429
    assert respuesta.json()["detail"].startswith("Hiciste muchas pruebas seguidas.")
    assert len(falso.invitados) == limites.INVITADOS_POR_HORA
    assert "set-cookie" not in respuesta.headers


def test_volver_con_la_misma_cookie_no_gasta_el_cupo(falso):
    for _ in range(limites.INVITADOS_POR_HORA):
        token = _aceptar().cookies["invitado"]

    assert _aceptar(token).status_code == 200
    assert _aceptar().status_code == 429


def test_pasada_una_hora_se_puede_crear_otro(falso, monkeypatch):
    for _ in range(limites.INVITADOS_POR_HORA):
        _aceptar()
    hora = limites.time.monotonic() + limites.VENTANA_SEGUNDOS + 1
    monkeypatch.setattr(limites.time, "monotonic", lambda: hora)

    assert _aceptar().status_code == 200


def test_cuenta_la_ip_que_manda_cloudflare(falso):
    # Detrás de Render todas las peticiones llegan del mismo proxy: cuenta la del visitante.
    for _ in range(limites.INVITADOS_POR_HORA):
        _aceptar(**{"cf-connecting-ip": "1.1.1.1"})
    assert _aceptar(**{"cf-connecting-ip": "1.1.1.1"}).status_code == 429
    assert _aceptar(**{"cf-connecting-ip": "2.2.2.2"}).status_code == 200


def test_inventar_x_forwarded_for_no_salta_el_limite(falso):
    # Sin CF-Connecting-IP vale la IP de la conexión, aunque cada petición traiga otra
    # IP inventada en X-Forwarded-For (el caso de Jostin en el #41).
    for i in range(limites.INVITADOS_POR_HORA):
        assert _aceptar(**{"x-forwarded-for": f"1.2.3.{i}, 8.8.8.8"}).status_code == 200

    assert _aceptar(**{"x-forwarded-for": "9.9.9.9, 8.8.8.8"}).status_code == 429


def test_si_falla_la_base_no_gasta_el_cupo(falso, monkeypatch):
    from psycopg import OperationalError

    def sin_base(*_):
        raise OperationalError("sin conexión")

    monkeypatch.setattr(repositorio, "crear", sin_base)
    for _ in range(limites.INVITADOS_POR_HORA + 1):
        assert _aceptar().status_code == 503
    monkeypatch.setattr(repositorio, "crear", falso.crear)

    assert _aceptar().status_code == 200


def test_muchas_peticiones_a_la_vez_no_se_saltan_el_limite(falso, monkeypatch):
    crear_de_verdad = falso.crear

    def crear_lento(*argumentos):
        time.sleep(0.05)  # como la base: mientras tanto llegan las demás peticiones
        return crear_de_verdad(*argumentos)

    monkeypatch.setattr(repositorio, "crear", crear_lento)
    resultados = []

    def aceptar():
        try:
            identidad.aceptar(True, True, None, "1.1.1.1")
            resultados.append("creado")
        except DemasiadosInvitados:
            resultados.append("429")

    hilos = [threading.Thread(target=aceptar) for _ in range(30)]
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join()

    assert resultados.count("creado") == limites.INVITADOS_POR_HORA
    assert len(falso.invitados) == limites.INVITADOS_POR_HORA
