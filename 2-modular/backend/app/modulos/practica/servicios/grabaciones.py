"""Grabar una exposición y seguir su análisis (HSM-32, contexto Práctica).

Sprint 1: solo invitados; las cuentas llegan con HSM-37. Análisis: transcripción, velocidad,
muletillas (HSM-35) y tono (HSM-36). Los demás se suman a ETAPAS cuando estén listos.
"""

import json
import logging
import uuid
from dataclasses import asdict
from datetime import UTC
from pathlib import Path
from uuid import UUID

from app.modulos.analisis import api as analisis
from app.modulos.identidad import api as identidad
from app.modulos.practica import repositorios as repositorio
from app.modulos.practica.integraciones import almacenamiento

registro = logging.getLogger(__name__)

DURACION_MAXIMA = 300  # segundos (RN-12)
# Lo que se tolera de más en la duración real: el navegador corta a los 05:00, pero el
# audio puede durar unas décimas más.
MARGEN_DE_DURACION = 5
MOTIVO_DEMASIADO_LARGA = "La grabación dura más de 5 minutos."
MOTIVO_SIN_VOZ = "No detectamos tu voz. Revisa el micrófono y graba de nuevo."
# Los únicos errores que ve la persona, para que sepa qué cambiar. Los demás (por ejemplo,
# el texto de error de Groq) se guardan solo para depurar.
MOTIVOS_PARA_LA_PERSONA = {
    MOTIVO_DEMASIADO_LARGA,
    MOTIVO_SIN_VOZ,
    repositorio.MOTIVO_ATASCADA,
}
ETAPAS = ["transcripcion", "velocidad", "muletillas", "tono"]
# Para depurar: estos análisis no se hacen si la grabación ya terminó en error.
SIN_MEDIR = "No se midió: la grabación terminó en error."
OPCIONALES = ["muletillas", "tono"]
# Tipo de cada formato, el mismo que acepta el bucket audios (migración 0001).
TIPOS_DE_AUDIO = {
    ".webm": "audio/webm",
    ".ogg": "audio/ogg",
    ".mp3": "audio/mpeg",
    ".mpeg": "audio/mpeg",
    ".mpga": "audio/mpeg",
    ".mp4": "audio/mp4",
    ".m4a": "audio/x-m4a",
    ".wav": "audio/wav",
    ".flac": "audio/flac",
}


# --- Errores: la ruta convierte cada uno en su código HTTP (ver el contrato de la API). ---
class ErrorDeGrabacion(Exception):
    """Algo impide crear o ver la grabación. El mensaje es para la persona."""


class SinSesion(ErrorDeGrabacion):
    pass


class SinConsentimiento(ErrorDeGrabacion):
    pass


class SoloConCuenta(ErrorDeGrabacion):
    pass


class YaTieneGrabacion(ErrorDeGrabacion):
    pass


class AudioDemasiadoGrande(ErrorDeGrabacion):
    pass


class FormatoNoAdmitido(ErrorDeGrabacion):
    pass


class DatosNoValidos(ErrorDeGrabacion):
    pass


class NoEncontrada(ErrorDeGrabacion):
    pass


class AudioNoGuardado(ErrorDeGrabacion):
    pass


def crear(
    token: str | None,
    contenido: bytes,
    nombre: str,
    duracion_segundos: int,
    datos_cuerpo: str | None = None,
    documento_id: str | None = None,
) -> UUID:
    """Guarda el audio y crea la grabación en estado procesando. El análisis va aparte.

    Reglas:
    1. Hace falta la cookie de invitado (401) y haber aceptado el aviso vigente (403, RN-08).
    2. Un invitado no puede comparar con un documento (403) y graba una sola vez (409, RN-02).
       Si su análisis falló o se quedó atascado, puede repetirla: la nueva reemplaza a la otra.
    3. El audio pesa hasta 25 MB (413), en un formato que acepta Groq (415).
    4. La duración va de 1 a 300 segundos (422, RN-12). Nunca se guarda video (RN-10).
    5. Si algo falla después de subir el audio, el audio se borra: no queda nada a medias.
    """
    invitado_id = identidad.reconocer(token)
    if invitado_id is None:
        raise SinSesion("Acepta el aviso de voz y cámara para empezar.")
    if not identidad.acepto(token):
        raise SinConsentimiento("Falta aceptar el uso de la voz y de la cámara.")
    if documento_id:
        raise SoloConCuenta("Para comparar con un documento necesitas una cuenta.")
    extension = _validar_audio(contenido, nombre)
    if not 1 <= duracion_segundos <= DURACION_MAXIMA:
        raise DatosNoValidos("La grabación debe durar entre 1 segundo y 5 minutos.")
    cuerpo = _leer_datos_cuerpo(datos_cuerpo)
    anterior = repositorio.grabacion_de_invitado(invitado_id)
    if anterior is not None and not _se_puede_repetir(anterior):
        raise YaTieneGrabacion(
            "Como invitado puedes hacer una sola grabación. Crea una cuenta para seguir."
        )

    grabacion_id = uuid.uuid4()
    ruta = f"grabaciones/{grabacion_id}/audio{extension}"
    try:
        almacenamiento.guardar(ruta, contenido, TIPOS_DE_AUDIO[extension])
    except almacenamiento.AlmacenamientoNoDisponible as error:
        raise AudioNoGuardado("No pudimos guardar el audio. Inténtalo de nuevo.") from error
    try:
        repositorio.crear(
            grabacion_id,
            invitado_id,
            duracion_segundos,
            ruta,
            cuerpo,
            ETAPAS,
            reemplaza=anterior["id"] if anterior else None,
        )
    except repositorio.YaExiste as error:
        _borrar_audio(ruta)
        raise YaTieneGrabacion(
            "Como invitado puedes hacer una sola grabación. Crea una cuenta para seguir."
        ) from error
    except Exception:
        _borrar_audio(ruta)
        raise
    if anterior is not None and anterior["ruta_audio"]:
        _borrar_audio(anterior["ruta_audio"])
    return grabacion_id


def analizar(grabacion_id: UUID, contenido: bytes, nombre: str) -> None:
    """Corre después de responder 202. Si un análisis falla, queda en error (RN-25)."""
    try:
        palabras = _transcribir(grabacion_id, contenido, nombre)
        if palabras is None:
            repositorio.fallar_etapa(
                grabacion_id, "velocidad", "Sin transcripción no hay velocidad."
            )
            _saltar_opcionales(grabacion_id)
            repositorio.terminar(grabacion_id, "error")
            return
        estado = _medir_velocidad(grabacion_id, palabras)
        if estado == "listo":
            _medir(grabacion_id, "muletillas", lambda: analisis.analizar_muletillas(palabras))
            _medir_tono(grabacion_id, contenido)
        else:
            # Sin voz suficiente: el invitado vuelve a grabar, medir lo demás no sirve.
            _saltar_opcionales(grabacion_id)
        repositorio.terminar(grabacion_id, estado)
    except Exception:
        # Por ejemplo, la base dejó de responder a mitad del análisis.
        registro.exception("Falló el análisis de la grabación %s", grabacion_id)
        try:
            repositorio.terminar(grabacion_id, "error")
        except Exception:
            registro.exception("No se pudo marcar en error la grabación %s", grabacion_id)


def obtener(token: str | None, grabacion_id: str) -> dict:
    """Estado, análisis e informe de una grabación del invitado de esa cookie."""
    invitado_id = identidad.reconocer(token)
    if invitado_id is None:
        raise SinSesion("Acepta el aviso de voz y cámara para empezar.")
    try:
        grabacion = repositorio.buscar_de_invitado(UUID(grabacion_id), invitado_id)
    except ValueError:
        grabacion = None
    if grabacion is not None and grabacion["atascada"]:
        # El análisis se cortó (por ejemplo, Render reinició): sin esto la pantalla
        # esperaría para siempre. Se cierra en error y el invitado puede repetir (RN-35).
        repositorio.cerrar_atascada(grabacion["id"])
        # Puede volver vacía: si justo la reemplazó desde otra pestaña, ya no existe.
        grabacion = repositorio.buscar_de_invitado(grabacion["id"], invitado_id)
    if grabacion is None:
        # Igual si no existe o si es de otra persona, para no revelar grabaciones ajenas.
        raise NoEncontrada("No encontramos esa grabación.")
    return {
        "id": str(grabacion["id"]),
        "estado": grabacion["estado"],
        "duracion_segundos": grabacion["duracion_segundos"],
        "creado_en": grabacion["creado_en"].astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "etapas": [
            {campo: valor for campo, valor in etapa.items() if campo != "error"}
            for etapa in grabacion["etapas"]
        ],
        "motivo": _motivo(grabacion),
        "informe": _informe(grabacion) if grabacion["estado"] == "listo" else None,
    }


def _motivo(grabacion: dict) -> str | None:
    """Por qué terminó en error, si es algo que la persona puede entender o corregir."""
    if grabacion["estado"] != "error":
        return None
    for etapa in grabacion["etapas"]:
        if etapa.get("error") in MOTIVOS_PARA_LA_PERSONA:
            return etapa["error"]
    return None


def _se_puede_repetir(anterior: dict) -> bool:
    """El invitado no pierde su único intento por un fallo nuestro o de Groq."""
    return anterior["estado"] == "error" or anterior["atascada"]


def _validar_audio(contenido: bytes, nombre: str) -> str:
    extension = Path(nombre or "").suffix.lower()
    if extension not in TIPOS_DE_AUDIO:
        raise FormatoNoAdmitido("Formato de audio no admitido.")
    if len(contenido) > analisis.TAMANO_MAXIMO:
        raise AudioDemasiadoGrande("El audio pesa más de 25 MB.")
    if not contenido:
        raise DatosNoValidos("El audio está vacío.")
    return extension


def _leer_datos_cuerpo(texto: str | None) -> dict | None:
    """Los datos de movimiento que calcula el navegador, como objeto JSON. Nunca video."""
    if not texto:
        return None
    try:
        datos = json.loads(texto)
    except ValueError:
        datos = None
    if not isinstance(datos, dict):
        raise DatosNoValidos("datos_cuerpo debe ser un objeto JSON.")
    return datos


def _transcribir(grabacion_id: UUID, contenido: bytes, nombre: str) -> list[dict] | None:
    repositorio.empezar_etapa(grabacion_id, "transcripcion")
    try:
        resultado = analisis.transcribir(contenido, nombre)
    except Exception as error:
        registro.warning("Transcripción fallida en %s: %s", grabacion_id, error)
        repositorio.fallar_etapa(grabacion_id, "transcripcion", str(error))
        return None
    if resultado.duracion is not None:
        # La duración que manda el navegador no es de fiar: vale la del audio (RN-12).
        if resultado.duracion > DURACION_MAXIMA + MARGEN_DE_DURACION:
            registro.warning("Audio de %s s en %s", resultado.duracion, grabacion_id)
            repositorio.fallar_etapa(grabacion_id, "transcripcion", MOTIVO_DEMASIADO_LARGA)
            return None
        real = min(max(round(resultado.duracion), 1), DURACION_MAXIMA)
        repositorio.guardar_duracion(grabacion_id, real)
    repositorio.terminar_etapa(
        grabacion_id,
        "transcripcion",
        None,
        {"texto": resultado.texto, "palabras": resultado.palabras},
    )
    return resultado.palabras


def _medir_velocidad(grabacion_id: UUID, palabras: list[dict]) -> str:
    """Devuelve el estado en que queda la grabación.

    Sin habla suficiente queda en error y no en listo, para que el invitado pueda
    volver a grabar. Si el análisis falla por otra causa, queda en listo (RN-25).
    """
    repositorio.empezar_etapa(grabacion_id, "velocidad")
    try:
        resultado = analisis.analizar_velocidad(palabras)
    except Exception as error:
        registro.warning("Velocidad fallida en %s: %s", grabacion_id, error)
        repositorio.fallar_etapa(grabacion_id, "velocidad", str(error))
        return "listo"
    if resultado.puntaje is None:
        repositorio.fallar_etapa(grabacion_id, "velocidad", MOTIVO_SIN_VOZ)
        return "error"
    repositorio.terminar_etapa(grabacion_id, "velocidad", resultado.puntaje, asdict(resultado))
    return "listo"


def _medir_tono(grabacion_id: UUID, contenido: bytes) -> None:
    """Tono y señales de nervios con el mismo audio, que sigue en memoria.

    Si falla, la grabación queda en listo sin el tono y su peso se reparte (RN-25).
    """
    repositorio.empezar_etapa(grabacion_id, "tono")
    try:
        resultado = analisis.analizar_tono(analisis.abrir(contenido))
    except Exception as error:
        registro.warning("Tono fallido en %s: %s", grabacion_id, error)
        repositorio.fallar_etapa(grabacion_id, "tono", str(error))
        return
    if resultado.puntaje is None:
        repositorio.fallar_etapa(grabacion_id, "tono", resultado.mensaje)
        return
    repositorio.terminar_etapa(grabacion_id, "tono", resultado.puntaje, asdict(resultado))


def _medir(grabacion_id: UUID, tipo: str, analizador) -> None:
    """Un análisis que puede faltar: si falla, su peso se reparte en la nota (RN-25)."""
    repositorio.empezar_etapa(grabacion_id, tipo)
    try:
        resultado = analizador()
    except Exception as error:
        registro.warning("Análisis de %s fallido en %s: %s", tipo, grabacion_id, error)
        repositorio.fallar_etapa(grabacion_id, tipo, str(error))
        return
    if resultado.puntaje is None:
        repositorio.fallar_etapa(grabacion_id, tipo, resultado.mensaje)
        return
    repositorio.terminar_etapa(grabacion_id, tipo, resultado.puntaje, asdict(resultado))


def _saltar_opcionales(grabacion_id: UUID) -> None:
    for tipo in OPCIONALES:
        repositorio.fallar_etapa(grabacion_id, tipo, SIN_MEDIR)


def _informe(grabacion: dict) -> dict | None:
    """Nota general con los análisis que tienen puntaje (HSM-38) y sus mensajes."""
    etapas = [e for e in grabacion["etapas"] if e["estado"] == "listo"]
    nota_general = analisis.calcular_nota({e["tipo"]: e["puntaje"] for e in etapas})
    if nota_general is None:
        return None
    recomendaciones = [
        e["resultado"]["mensaje"] for e in etapas if (e["resultado"] or {}).get("mensaje")
    ]
    return {"nota_general": nota_general, "recomendaciones": recomendaciones}


def _borrar_audio(ruta: str) -> None:
    try:
        almacenamiento.borrar(ruta)
    except almacenamiento.AlmacenamientoNoDisponible:
        registro.exception("Quedó un audio sin grabación: %s", ruta)
