"""Rutas y reglas de las grabaciones, sin base, sin Storage y sin Groq (todo falso)."""

import json
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from psycopg import OperationalError

from app.main import app
from app.modulos.analisis import api as analisis
from app.modulos.analisis.integraciones import groq_whisper
from app.modulos.analisis.servicios import audio, tono, transcripcion, velocidad
from app.modulos.identidad import api as identidad
from app.modulos.practica import repositorios as repositorio
from app.modulos.practica.integraciones import almacenamiento
from pruebas.sonidos import como_archivo, voz

# Los de verdad, para la prueba con un audio real.
ABRIR_DE_VERDAD = audio.abrir
ANALIZAR_TONO_DE_VERDAD = tono.analizar_tono

SESIONES = {"token-ana": "invitado-ana", "token-beto": "invitado-beto"}
# 60 palabras en 30 segundos, sin silencios: 120 por minuto, ritmo ideal.
PALABRAS = [{"word": f"palabra{i}", "start": i * 0.5, "end": i * 0.5 + 0.4} for i in range(60)]


class Falsos:
    """Hace de repositorio de grabaciones, de Storage y de Groq."""

    def __init__(self):
        self.grabaciones: dict = {}
        self.audios: dict = {}
        self.aceptado = True
        self.error_de_transcripcion: Exception | None = None
        self.duracion_real: float | None = 30.2
        # El tono de verdad está en test_tono.py: aquí se finge su resultado.
        self.puntaje_tono: int | None = 100
        self.error_de_tono: Exception | None = None

    # --- repositorio ---
    def grabacion_de_invitado(self, invitado_id):
        for g in self.grabaciones.values():
            if g["invitado_id"] == invitado_id:
                return {
                    "id": g["id"],
                    "estado": g["estado"],
                    "ruta_audio": g["ruta_audio"],
                    "atascada": g.get("atascada", False),
                }
        return None

    def crear(
        self, grabacion_id, invitado_id, duracion, ruta, datos_cuerpo, etapas, reemplaza=None
    ):
        self.grabaciones.pop(reemplaza, None)
        if self.grabacion_de_invitado(invitado_id):
            raise repositorio.YaExiste
        self.grabaciones[grabacion_id] = {
            "id": grabacion_id,
            "invitado_id": invitado_id,
            "estado": "procesando",
            "duracion_segundos": duracion,
            "ruta_audio": ruta,
            "datos_cuerpo": datos_cuerpo,
            "creado_en": datetime(2026, 12, 27, 15, 4, 5, tzinfo=UTC),
            "etapas": {
                t: {"tipo": t, "estado": "pendiente", "puntaje": None, "resultado": None}
                for t in etapas
            },
        }

    def buscar_de_invitado(self, grabacion_id, invitado_id):
        grabacion = self.grabaciones.get(grabacion_id)
        if grabacion is None or grabacion["invitado_id"] != invitado_id:
            return None
        return {
            **grabacion,
            "atascada": grabacion.get("atascada", False),
            "etapas": [dict(e) for e in grabacion["etapas"].values()],
        }

    def empezar_etapa(self, grabacion_id, tipo):
        self.grabaciones[grabacion_id]["etapas"][tipo]["estado"] = "procesando"

    def terminar_etapa(self, grabacion_id, tipo, puntaje, resultado):
        # Ida y vuelta por JSON, como hace la columna jsonb.
        self.grabaciones[grabacion_id]["etapas"][tipo].update(
            estado="listo", puntaje=puntaje, resultado=json.loads(json.dumps(resultado))
        )

    def fallar_etapa(self, grabacion_id, tipo, error):
        self.grabaciones[grabacion_id]["etapas"][tipo].update(estado="error", error=error)

    def guardar_duracion(self, grabacion_id, duracion_segundos):
        self.grabaciones[grabacion_id]["duracion_segundos"] = duracion_segundos

    def terminar(self, grabacion_id, estado):
        if self.grabaciones[grabacion_id]["estado"] == "procesando":
            self.grabaciones[grabacion_id]["estado"] = estado

    def cerrar_atascada(self, grabacion_id):
        grabacion = self.grabaciones[grabacion_id]
        if grabacion.pop("atascada", False):
            grabacion["estado"] = "error"
            for etapa in grabacion["etapas"].values():
                if etapa["estado"] in ("pendiente", "procesando"):
                    etapa.update(estado="error", error=repositorio.MOTIVO_ATASCADA)

    # --- Storage y Groq ---
    def guardar(self, ruta, contenido, tipo_contenido):
        self.audios[ruta] = (contenido, tipo_contenido)

    def borrar(self, ruta):
        self.audios.pop(ruta, None)

    def transcribir(self, contenido, nombre):
        if self.error_de_transcripcion:
            raise self.error_de_transcripcion
        return transcripcion.Transcripcion(
            texto="Buenos días a todos.", palabras=PALABRAS, duracion=self.duracion_real
        )

    def analizar_tono(self, onda):
        if self.error_de_tono:
            raise self.error_de_tono
        categoria = tono.ESTABLE if self.puntaje_tono == 100 else tono.MONOTONO
        if self.puntaje_tono is None:
            categoria = tono.SIN_VOZ
        medidas = tono.Medidas(30.0, 150, 7.0, 0.0, -20.0, 4.0, 1.0, 8.0)
        return tono.ResultadoTono(
            categoria, tono.MENSAJES[categoria], medidas, [], self.puntaje_tono
        )


@pytest.fixture
def falsos(monkeypatch):
    f = Falsos()
    for nombre in (
        "grabacion_de_invitado",
        "crear",
        "buscar_de_invitado",
        "empezar_etapa",
        "terminar_etapa",
        "fallar_etapa",
        "terminar",
        "guardar_duracion",
        "cerrar_atascada",
    ):
        monkeypatch.setattr(repositorio, nombre, getattr(f, nombre))
    monkeypatch.setattr(almacenamiento, "guardar", f.guardar)
    monkeypatch.setattr(almacenamiento, "borrar", f.borrar)
    monkeypatch.setattr(analisis, "transcribir", f.transcribir)
    monkeypatch.setattr(analisis, "abrir", lambda contenido: None)
    monkeypatch.setattr(analisis, "analizar_tono", f.analizar_tono)
    monkeypatch.setattr(identidad, "reconocer", SESIONES.get)
    monkeypatch.setattr(identidad, "acepto", lambda token: f.aceptado and token in SESIONES)
    return f


SIN_MULETILLAS = "¡Muy bien! Casi no usaste muletillas."


def etapa_de(informe: dict, tipo: str) -> dict:
    return next(e for e in informe["etapas"] if e["tipo"] == tipo)


def cliente(token: str | None = "token-ana") -> TestClient:
    return TestClient(app, cookies={"invitado": token} if token else None)


def subir(c: TestClient, contenido=b"audio-de-prueba", nombre="expo.webm", **campos):
    datos = {"duracion_segundos": "30", **campos}
    return c.post(
        "/api/grabaciones", files={"audio": (nombre, contenido, "audio/webm")}, data=datos
    )


def test_guarda_el_audio_y_responde_202(falsos):
    respuesta = subir(cliente())

    assert respuesta.status_code == 202
    cuerpo = respuesta.json()
    assert cuerpo["estado"] == "procesando"
    assert falsos.audios == {
        f"grabaciones/{cuerpo['id']}/audio.webm": (b"audio-de-prueba", "audio/webm")
    }


def test_analiza_transcripcion_velocidad_muletillas_y_tono(falsos):
    c = cliente()
    grabacion_id = subir(c).json()["id"]

    respuesta = c.get(f"/api/grabaciones/{grabacion_id}")

    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["estado"] == "listo"
    assert cuerpo["duracion_segundos"] == 30
    assert cuerpo["creado_en"] == "2026-12-27T15:04:05Z"
    transcrito, ritmo, muleta, voz = cuerpo["etapas"]
    assert muleta["tipo"] == "muletillas" and muleta["puntaje"] == 100
    assert transcrito["tipo"] == "transcripcion" and transcrito["estado"] == "listo"
    assert transcrito["puntaje"] is None
    assert transcrito["resultado"]["texto"] == "Buenos días a todos."
    assert ritmo["tipo"] == "velocidad" and ritmo["estado"] == "listo"
    assert ritmo["resultado"]["categoria"] == "ideal"
    assert ritmo["puntaje"] == 100
    assert voz["tipo"] == "tono" and voz["estado"] == "listo"
    assert voz["resultado"]["categoria"] == "estable"
    assert voz["puntaje"] == 100
    assert cuerpo["informe"] == {
        "nota_general": 100,
        "recomendaciones": [
            velocidad.MENSAJES["ideal"],
            SIN_MULETILLAS,
            tono.MENSAJES["estable"],
        ],
    }


def test_si_falla_la_transcripcion_la_grabacion_queda_en_error(falsos):
    falsos.error_de_transcripcion = groq_whisper.ErrorTranscripcion("Groq no respondió")
    c = cliente()
    grabacion_id = subir(c).json()["id"]

    cuerpo = c.get(f"/api/grabaciones/{grabacion_id}").json()

    assert cuerpo["estado"] == "error"
    assert [e["estado"] for e in cuerpo["etapas"]] == ["error"] * 4
    assert cuerpo["informe"] is None
    # El texto de error de Groq es para depurar: no llega a la pantalla.
    assert cuerpo["motivo"] is None
    assert all("error" not in e for e in cuerpo["etapas"])


@pytest.mark.parametrize("token", [None, "token-inventado"])
def test_sin_sesion_responde_401(falsos, token):
    assert subir(cliente(token)).status_code == 401
    assert cliente(token).get("/api/grabaciones/cualquiera").status_code == 401


def test_sin_consentimiento_vigente_responde_403(falsos):
    falsos.aceptado = False

    respuesta = subir(cliente())

    assert respuesta.status_code == 403
    assert respuesta.json()["detail"] == "Falta aceptar el uso de la voz y de la cámara."


def test_si_el_analisis_fallo_puede_volver_a_grabar(falsos):
    falsos.error_de_transcripcion = groq_whisper.ErrorTranscripcion("Groq no respondió")
    c = cliente()
    primera = subir(c).json()["id"]
    falsos.error_de_transcripcion = None

    respuesta = subir(c)

    assert respuesta.status_code == 202
    nueva = respuesta.json()["id"]
    # La nueva reemplaza a la fallida: sigue habiendo una sola grabación y un solo audio.
    assert nueva != primera
    assert [str(g) for g in falsos.grabaciones] == [nueva]
    assert list(falsos.audios) == [f"grabaciones/{nueva}/audio.webm"]
    assert c.get(f"/api/grabaciones/{primera}").status_code == 404


def test_si_quedo_atascada_en_procesando_puede_volver_a_grabar(falsos):
    c = cliente()
    subir(c)
    grabacion = next(iter(falsos.grabaciones.values()))
    grabacion.update(estado="procesando", atascada=True)

    assert subir(c).status_code == 202
    assert len(falsos.grabaciones) == 1


@pytest.mark.parametrize(("real", "guardada"), [(30.2, 30), (302.4, 300), (None, 45)])
def test_vale_la_duracion_real_del_audio(falsos, real, guardada):
    falsos.duracion_real = real
    c = cliente()
    grabacion_id = subir(c, duracion_segundos="45").json()["id"]

    cuerpo = c.get(f"/api/grabaciones/{grabacion_id}").json()

    # Sin la duración de Groq (None) se queda la que mandó el navegador.
    assert cuerpo["estado"] == "listo"
    assert cuerpo["motivo"] is None
    assert cuerpo["duracion_segundos"] == guardada


def test_si_el_audio_dura_mas_de_5_minutos_termina_en_error(falsos):
    # El navegador dice 30 segundos, pero el audio dura 8 minutos.
    falsos.duracion_real = 480.0
    c = cliente()
    grabacion_id = subir(c).json()["id"]

    cuerpo = c.get(f"/api/grabaciones/{grabacion_id}").json()

    assert cuerpo["estado"] == "error"
    assert cuerpo["motivo"] == "La grabación dura más de 5 minutos."
    assert cuerpo["duracion_segundos"] == 30
    assert {e["tipo"]: e["estado"] for e in cuerpo["etapas"]} == {
        "transcripcion": "error",
        "velocidad": "error",
        "muletillas": "error",
        "tono": "error",
    }


def test_si_quedo_atascada_al_consultarla_pasa_a_error(falsos):
    c = cliente()
    grabacion_id = subir(c).json()["id"]
    grabacion = next(iter(falsos.grabaciones.values()))
    grabacion.update(estado="procesando", atascada=True)
    # Se cortó midiendo la velocidad: el tono todavía no había empezado.
    grabacion["etapas"]["velocidad"]["estado"] = "procesando"
    for tipo in ("muletillas", "tono"):
        grabacion["etapas"][tipo].update(estado="pendiente", puntaje=None, resultado=None)

    cuerpo = c.get(f"/api/grabaciones/{grabacion_id}").json()

    # La pantalla deja de esperar: la grabación y la etapa cortada quedan en error,
    # y la transcripción que ya había terminado se conserva.
    assert cuerpo["estado"] == "error"
    assert cuerpo["motivo"] == "Se interrumpió el análisis."
    assert {e["tipo"]: e["estado"] for e in cuerpo["etapas"]} == {
        "transcripcion": "listo",
        "velocidad": "error",
        "muletillas": "error",
        "tono": "error",
    }


def test_si_la_reemplazan_mientras_se_cierra_responde_404(falsos, monkeypatch):
    # Caso de Erick en el #40: el invitado la reemplaza desde otra pestaña justo cuando
    # esta petición la cierra por atascada; al volver a buscarla ya no existe.
    c = cliente()
    grabacion_id = subir(c).json()["id"]
    next(iter(falsos.grabaciones.values())).update(estado="procesando", atascada=True)
    monkeypatch.setattr(
        repositorio, "cerrar_atascada", lambda gid: falsos.grabaciones.pop(gid, None)
    )

    respuesta = c.get(f"/api/grabaciones/{grabacion_id}")

    assert respuesta.status_code == 404
    assert respuesta.json()["detail"] == "No encontramos esa grabación."


def test_un_invitado_graba_una_sola_vez(falsos):
    c = cliente()
    subir(c)

    respuesta = subir(c)

    assert respuesta.status_code == 409
    assert len(falsos.grabaciones) == 1 and len(falsos.audios) == 1


@pytest.mark.parametrize(
    ("contenido", "nombre", "campos", "codigo"),
    [
        (b"x" * 11, "expo.webm", {}, 413),
        (b"audio", "expo.txt", {}, 415),
        (b"audio", "expo.webm", {"duracion_segundos": "301"}, 422),
        (b"audio", "expo.webm", {"datos_cuerpo": "no es json"}, 422),
    ],
)
def test_rechaza_lo_que_no_cumple_las_reglas(
    falsos, monkeypatch, contenido, nombre, campos, codigo
):
    monkeypatch.setattr(analisis, "TAMANO_MAXIMO", 10)

    assert subir(cliente(), contenido, nombre, **campos).status_code == codigo
    assert falsos.grabaciones == {} and falsos.audios == {}


def test_si_storage_falla_responde_503_y_no_crea_nada(falsos, monkeypatch):
    def fallar(*_, **__):
        raise almacenamiento.AlmacenamientoNoDisponible("caído")

    monkeypatch.setattr(almacenamiento, "guardar", fallar)

    respuesta = subir(cliente())

    assert respuesta.status_code == 503
    assert falsos.grabaciones == {}


@pytest.mark.parametrize(
    ("error", "codigo"), [(repositorio.YaExiste(), 409), (OperationalError("caída"), 503)]
)
def test_si_la_base_falla_al_crear_se_borra_el_audio(falsos, monkeypatch, error, codigo):
    def fallar(*_, **__):
        raise error

    monkeypatch.setattr(repositorio, "crear", fallar)

    assert subir(cliente()).status_code == codigo
    assert falsos.audios == {}


def test_no_se_ve_la_grabacion_de_otro_invitado(falsos):
    grabacion_id = subir(cliente("token-beto")).json()["id"]

    respuesta = cliente("token-ana").get(f"/api/grabaciones/{grabacion_id}")

    assert respuesta.status_code == 404
    assert respuesta.json()["detail"] == "No encontramos esa grabación."


@pytest.mark.parametrize(
    "palabras",
    [
        # Un tono de 3 segundos sin voz: Whisper devolvió solo "Música".
        [{"word": "Música", "start": 0.0, "end": 0.5}],
        # Silencio total: ninguna palabra.
        [],
        # Cuatro palabras en 2 segundos: no alcanza para medir el ritmo.
        [{"word": "Hola", "start": i * 0.5, "end": i * 0.5 + 0.4} for i in range(4)],
    ],
)
def test_sin_habla_suficiente_no_hay_puntaje_ni_nota(falsos, monkeypatch, palabras):
    def transcribir(contenido, nombre):
        return transcripcion.Transcripcion(texto="", palabras=palabras, duracion=3.0)

    monkeypatch.setattr(analisis, "transcribir", transcribir)
    c = cliente()
    grabacion_id = subir(c).json()["id"]

    cuerpo = c.get(f"/api/grabaciones/{grabacion_id}").json()

    ritmo = cuerpo["etapas"][1]
    assert ritmo["puntaje"] is None
    assert cuerpo["informe"] is None
    assert cuerpo["estado"] == "error"
    assert cuerpo["motivo"] == "No detectamos tu voz. Revisa el micrófono y graba de nuevo."
    # No pierde su único intento: puede volver a grabar.
    assert subir(c).status_code == 202


# --- Tono (HSM-36) ---


def test_el_tono_entra_en_la_nota_con_su_peso(falsos):
    falsos.puntaje_tono = 60
    c = cliente()
    grabacion_id = subir(c).json()["id"]

    cuerpo = c.get(f"/api/grabaciones/{grabacion_id}").json()

    # Velocidad y muletillas 100 (peso 15 cada una) y tono 60 (peso 10): 3600 / 40 = 90.
    assert cuerpo["informe"] == {
        "nota_general": 90,
        "recomendaciones": [
            velocidad.MENSAJES["ideal"],
            SIN_MULETILLAS,
            tono.MENSAJES["monotono"],
        ],
    }


@pytest.mark.parametrize(
    "fallo", [audio.AudioIlegible("No se pudo leer el audio."), RuntimeError("Praat falló")]
)
def test_si_falla_el_tono_la_grabacion_queda_lista_sin_el(falsos, fallo):
    falsos.error_de_tono = fallo
    c = cliente()
    grabacion_id = subir(c).json()["id"]

    cuerpo = c.get(f"/api/grabaciones/{grabacion_id}").json()

    # RN-25: se muestra lo que sí se analizó y el peso del tono se reparte.
    assert cuerpo["estado"] == "listo"
    assert etapa_de(cuerpo, "tono") == {
        "tipo": "tono",
        "estado": "error",
        "puntaje": None,
        "resultado": None,
    }
    assert cuerpo["informe"]["nota_general"] == 100
    assert cuerpo["motivo"] is None


def test_si_no_hay_voz_para_el_tono_no_cuenta_en_la_nota(falsos):
    falsos.puntaje_tono = None
    c = cliente()
    grabacion_id = subir(c).json()["id"]

    cuerpo = c.get(f"/api/grabaciones/{grabacion_id}").json()

    assert cuerpo["estado"] == "listo"
    assert etapa_de(cuerpo, "tono")["estado"] == "error"
    assert cuerpo["informe"]["recomendaciones"] == [velocidad.MENSAJES["ideal"], SIN_MULETILLAS]


def test_sin_habla_suficiente_el_tono_no_se_mide(falsos, monkeypatch):
    pocas = [{"word": "Música", "start": 0.0, "end": 0.5}]
    monkeypatch.setattr(
        analisis,
        "transcribir",
        lambda contenido, nombre: transcripcion.Transcripcion("", pocas, 3.0),
    )
    llamadas = []
    monkeypatch.setattr(analisis, "analizar_tono", lambda onda: llamadas.append(onda))
    c = cliente()
    grabacion_id = subir(c).json()["id"]

    cuerpo = c.get(f"/api/grabaciones/{grabacion_id}").json()

    assert cuerpo["estado"] == "error"
    assert etapa_de(cuerpo, "tono")["estado"] == "error"
    assert llamadas == []


def test_mide_el_tono_de_un_audio_de_verdad(falsos, monkeypatch):
    monkeypatch.setattr(analisis, "abrir", ABRIR_DE_VERDAD)
    monkeypatch.setattr(analisis, "analizar_tono", ANALIZAR_TONO_DE_VERDAD)
    c = cliente()
    # Un webm con Opus como el del navegador: 10 s de una voz plana a 150 Hz.
    grabacion_id = subir(c, contenido=como_archivo(voz(150, 10))).json()["id"]

    cuerpo = c.get(f"/api/grabaciones/{grabacion_id}").json()

    etapa = etapa_de(cuerpo, "tono")
    assert etapa["estado"] == "listo"
    assert etapa["resultado"]["categoria"] == "monotono"
    assert etapa["resultado"]["medidas"]["altura_habitual_hz"] == pytest.approx(150, abs=2)
    assert etapa["puntaje"] == 60
