"""Casos de uso: grabar una exposición y seguir su análisis (HSM-32, contexto Práctica).

Sprint 1: solo invitados; las cuentas llegan con HSM-37. Análisis: transcripción, velocidad
y tono (HSM-36). Los demás se suman a ETAPAS cuando estén listos.
"""

import json
import logging
import uuid
from dataclasses import asdict
from datetime import UTC
from pathlib import Path
from uuid import UUID

from app.modulos.analisis.api import Analisis
from app.modulos.identidad.api import Consentimientos
from app.modulos.practica.aplicacion.puertos import Almacenamiento, RepositorioGrabaciones
from app.modulos.practica.dominio.grabacion import (
    MOTIVO_ATASCADA,
    AlmacenamientoNoDisponible,
    AudioDemasiadoGrande,
    AudioNoGuardado,
    DatosNoValidos,
    FormatoNoAdmitido,
    NoEncontrada,
    SinConsentimiento,
    SinSesion,
    SoloConCuenta,
    YaExiste,
    YaTieneGrabacion,
)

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
    MOTIVO_ATASCADA,
}
ETAPAS = ["transcripcion", "velocidad", "tono"]
# Para depurar: el tono no se mide si la grabación ya terminó en error.
TONO_SIN_MEDIR = "No se midió el tono: la grabación terminó en error."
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


class Grabaciones:
    def __init__(
        self,
        repositorio: RepositorioGrabaciones,
        almacenamiento: Almacenamiento,
        analisis: Analisis,
        identidad: Consentimientos,
    ):
        self._repositorio = repositorio
        self._almacenamiento = almacenamiento
        self._analisis = analisis
        self._identidad = identidad

    @property
    def tamano_maximo(self) -> int:
        return self._analisis.TAMANO_MAXIMO

    def crear(
        self,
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
        invitado_id = self._identidad.reconocer(token)
        if invitado_id is None:
            raise SinSesion("Acepta el aviso de voz y cámara para empezar.")
        if not self._identidad.acepto(token):
            raise SinConsentimiento("Falta aceptar el uso de la voz y de la cámara.")
        if documento_id:
            raise SoloConCuenta("Para comparar con un documento necesitas una cuenta.")
        extension = self._validar_audio(contenido, nombre)
        if not 1 <= duracion_segundos <= DURACION_MAXIMA:
            raise DatosNoValidos("La grabación debe durar entre 1 segundo y 5 minutos.")
        cuerpo = _leer_datos_cuerpo(datos_cuerpo)
        anterior = self._repositorio.grabacion_de_invitado(invitado_id)
        if anterior is not None and not _se_puede_repetir(anterior):
            raise YaTieneGrabacion(
                "Como invitado puedes hacer una sola grabación. Crea una cuenta para seguir."
            )

        grabacion_id = uuid.uuid4()
        ruta = f"grabaciones/{grabacion_id}/audio{extension}"
        try:
            self._almacenamiento.guardar(ruta, contenido, TIPOS_DE_AUDIO[extension])
        except AlmacenamientoNoDisponible as error:
            raise AudioNoGuardado("No pudimos guardar el audio. Inténtalo de nuevo.") from error
        try:
            self._repositorio.crear(
                grabacion_id,
                invitado_id,
                duracion_segundos,
                ruta,
                cuerpo,
                ETAPAS,
                reemplaza=anterior["id"] if anterior else None,
            )
        except YaExiste as error:
            self._borrar_audio(ruta)
            raise YaTieneGrabacion(
                "Como invitado puedes hacer una sola grabación. Crea una cuenta para seguir."
            ) from error
        except Exception:
            self._borrar_audio(ruta)
            raise
        if anterior is not None and anterior["ruta_audio"]:
            self._borrar_audio(anterior["ruta_audio"])
        return grabacion_id

    def analizar(self, grabacion_id: UUID, contenido: bytes, nombre: str) -> None:
        """Corre después de responder 202. Si un análisis falla, queda en error (RN-25)."""
        try:
            palabras = self._transcribir(grabacion_id, contenido, nombre)
            if palabras is None:
                self._repositorio.fallar_etapa(
                    grabacion_id, "velocidad", "Sin transcripción no hay velocidad."
                )
                self._repositorio.fallar_etapa(grabacion_id, "tono", TONO_SIN_MEDIR)
                self._repositorio.terminar(grabacion_id, "error")
                return
            estado = self._medir_velocidad(grabacion_id, palabras)
            if estado == "listo":
                self._medir_tono(grabacion_id, contenido)
            else:
                # Sin voz suficiente: el invitado vuelve a grabar, medir el tono no sirve.
                self._repositorio.fallar_etapa(grabacion_id, "tono", TONO_SIN_MEDIR)
            self._repositorio.terminar(grabacion_id, estado)
        except Exception:
            # Por ejemplo, la base dejó de responder a mitad del análisis.
            registro.exception("Falló el análisis de la grabación %s", grabacion_id)
            try:
                self._repositorio.terminar(grabacion_id, "error")
            except Exception:
                registro.exception("No se pudo marcar en error la grabación %s", grabacion_id)

    def obtener(self, token: str | None, grabacion_id: str) -> dict:
        """Estado, análisis e informe de una grabación del invitado de esa cookie."""
        invitado_id = self._identidad.reconocer(token)
        if invitado_id is None:
            raise SinSesion("Acepta el aviso de voz y cámara para empezar.")
        try:
            grabacion = self._repositorio.buscar_de_invitado(UUID(grabacion_id), invitado_id)
        except ValueError:
            grabacion = None
        if grabacion is not None and grabacion["atascada"]:
            # El análisis se cortó (por ejemplo, Render reinició): sin esto la pantalla
            # esperaría para siempre. Se cierra en error y el invitado puede repetir (RN-35).
            self._repositorio.cerrar_atascada(grabacion["id"])
            # Puede volver vacía: si justo la reemplazó desde otra pestaña, ya no existe.
            grabacion = self._repositorio.buscar_de_invitado(grabacion["id"], invitado_id)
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
            "informe": self._informe(grabacion) if grabacion["estado"] == "listo" else None,
        }

    def _validar_audio(self, contenido: bytes, nombre: str) -> str:
        extension = Path(nombre or "").suffix.lower()
        if extension not in TIPOS_DE_AUDIO:
            raise FormatoNoAdmitido("Formato de audio no admitido.")
        if len(contenido) > self._analisis.TAMANO_MAXIMO:
            raise AudioDemasiadoGrande("El audio pesa más de 25 MB.")
        if not contenido:
            raise DatosNoValidos("El audio está vacío.")
        return extension

    def _transcribir(self, grabacion_id: UUID, contenido: bytes, nombre: str) -> list[dict] | None:
        self._repositorio.empezar_etapa(grabacion_id, "transcripcion")
        try:
            resultado = self._analisis.transcribir(contenido, nombre)
        except Exception as error:
            registro.warning("Transcripción fallida en %s: %s", grabacion_id, error)
            self._repositorio.fallar_etapa(grabacion_id, "transcripcion", str(error))
            return None
        if resultado.duracion is not None:
            # La duración que manda el navegador no es de fiar: vale la del audio (RN-12).
            if resultado.duracion > DURACION_MAXIMA + MARGEN_DE_DURACION:
                registro.warning("Audio de %s s en %s", resultado.duracion, grabacion_id)
                self._repositorio.fallar_etapa(
                    grabacion_id, "transcripcion", MOTIVO_DEMASIADO_LARGA
                )
                return None
            real = min(max(round(resultado.duracion), 1), DURACION_MAXIMA)
            self._repositorio.guardar_duracion(grabacion_id, real)
        self._repositorio.terminar_etapa(
            grabacion_id,
            "transcripcion",
            None,
            {"texto": resultado.texto, "palabras": resultado.palabras},
        )
        return resultado.palabras

    def _medir_velocidad(self, grabacion_id: UUID, palabras: list[dict]) -> str:
        """Devuelve el estado en que queda la grabación.

        Sin habla suficiente queda en error y no en listo, para que el invitado pueda
        volver a grabar. Si el análisis falla por otra causa, queda en listo (RN-25).
        """
        self._repositorio.empezar_etapa(grabacion_id, "velocidad")
        try:
            resultado = self._analisis.analizar_velocidad(palabras)
        except Exception as error:
            registro.warning("Velocidad fallida en %s: %s", grabacion_id, error)
            self._repositorio.fallar_etapa(grabacion_id, "velocidad", str(error))
            return "listo"
        if resultado.puntaje is None:
            self._repositorio.fallar_etapa(grabacion_id, "velocidad", MOTIVO_SIN_VOZ)
            return "error"
        self._repositorio.terminar_etapa(
            grabacion_id, "velocidad", resultado.puntaje, asdict(resultado)
        )
        return "listo"

    def _medir_tono(self, grabacion_id: UUID, contenido: bytes) -> None:
        """Tono y señales de nervios con el mismo audio, que sigue en memoria.

        Si falla, la grabación queda en listo sin el tono y su peso se reparte (RN-25).
        """
        self._repositorio.empezar_etapa(grabacion_id, "tono")
        try:
            resultado = self._analisis.analizar_tono(contenido)
        except Exception as error:
            registro.warning("Tono fallido en %s: %s", grabacion_id, error)
            self._repositorio.fallar_etapa(grabacion_id, "tono", str(error))
            return
        if resultado.puntaje is None:
            self._repositorio.fallar_etapa(grabacion_id, "tono", resultado.mensaje)
            return
        self._repositorio.terminar_etapa(grabacion_id, "tono", resultado.puntaje, asdict(resultado))

    def _informe(self, grabacion: dict) -> dict | None:
        """Nota general con los análisis que tienen puntaje (HSM-38) y sus mensajes."""
        etapas = [e for e in grabacion["etapas"] if e["estado"] == "listo"]
        nota_general = self._analisis.calcular_nota({e["tipo"]: e["puntaje"] for e in etapas})
        if nota_general is None:
            return None
        recomendaciones = [
            e["resultado"]["mensaje"] for e in etapas if (e["resultado"] or {}).get("mensaje")
        ]
        return {"nota_general": nota_general, "recomendaciones": recomendaciones}

    def _borrar_audio(self, ruta: str) -> None:
        try:
            self._almacenamiento.borrar(ruta)
        except AlmacenamientoNoDisponible:
            registro.exception("Quedó un audio sin grabación: %s", ruta)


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
