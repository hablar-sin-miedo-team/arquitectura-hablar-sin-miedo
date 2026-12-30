"""Rutas de grabaciones (HSM-32). Detalle en la página «Contrato de la API» de Confluence."""

from typing import Annotated

from fastapi import APIRouter, BackgroundTasks, Cookie, File, Form, HTTPException, UploadFile

from app.modulos.practica.aplicacion.grabaciones import Grabaciones
from app.modulos.practica.dominio.grabacion import (
    AudioDemasiadoGrande,
    AudioNoGuardado,
    DatosNoValidos,
    ErrorDeGrabacion,
    FormatoNoAdmitido,
    NoEncontrada,
    SinConsentimiento,
    SinSesion,
    SoloConCuenta,
    YaTieneGrabacion,
)

# Código HTTP de cada error del servicio.
CODIGOS = {
    SinSesion: 401,
    SinConsentimiento: 403,
    SoloConCuenta: 403,
    NoEncontrada: 404,
    YaTieneGrabacion: 409,
    AudioDemasiadoGrande: 413,
    FormatoNoAdmitido: 415,
    DatosNoValidos: 422,
    AudioNoGuardado: 503,
}


def crear_router(grabaciones: Grabaciones) -> APIRouter:
    router = APIRouter()

    @router.post("/grabaciones", status_code=202)
    def crear_grabacion(
        tareas: BackgroundTasks,
        audio: Annotated[UploadFile, File()],
        duracion_segundos: Annotated[int, Form()],
        datos_cuerpo: Annotated[str | None, Form()] = None,
        documento_id: Annotated[str | None, Form()] = None,
        invitado: Annotated[str | None, Cookie()] = None,
    ) -> dict[str, str]:
        """Recibe el audio, lo guarda y responde enseguida; el análisis sigue en segundo plano."""
        # Se lee un byte más del máximo: basta para saber si el audio se pasa de 25 MB.
        contenido = audio.file.read(grabaciones.tamano_maximo + 1)
        nombre = audio.filename or ""
        try:
            grabacion_id = grabaciones.crear(
                invitado, contenido, nombre, duracion_segundos, datos_cuerpo, documento_id
            )
        except ErrorDeGrabacion as error:
            raise HTTPException(status_code=CODIGOS[type(error)], detail=str(error)) from error
        tareas.add_task(grabaciones.analizar, grabacion_id, contenido, nombre)
        return {"id": str(grabacion_id), "estado": "procesando"}

    @router.get("/grabaciones/{grabacion_id}")
    def obtener_grabacion(
        grabacion_id: str,
        invitado: Annotated[str | None, Cookie()] = None,
    ) -> dict:
        """El navegador la consulta cada 2 segundos hasta que el estado sea listo o error."""
        try:
            return grabaciones.obtener(invitado, grabacion_id)
        except ErrorDeGrabacion as error:
            raise HTTPException(status_code=CODIGOS[type(error)], detail=str(error)) from error

    return router
