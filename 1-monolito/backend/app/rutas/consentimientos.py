from typing import Annotated

from fastapi import APIRouter, Cookie, HTTPException, Response
from pydantic import BaseModel

from app.servicios import consentimiento

router = APIRouter()

UN_DIA = 24 * 60 * 60


class Consentimiento(BaseModel):
    """Datos que envía la pantalla de consentimiento."""

    voz: bool
    camara: bool


@router.post("/consentimientos")
def crear_consentimiento(
    datos: Consentimiento,
    respuesta: Response,
    invitado: Annotated[str | None, Cookie()] = None,
) -> dict[str, bool]:
    try:
        token = consentimiento.aceptar(datos.voz, datos.camara, invitado)
    except consentimiento.ConsentimientoIncompleto as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    respuesta.set_cookie(
        "invitado", token, max_age=UN_DIA, httponly=True, secure=True, samesite="lax"
    )
    return {"aceptado": True}


@router.get("/consentimientos/actual")
def consentimiento_actual(
    invitado: Annotated[str | None, Cookie()] = None,
) -> dict[str, bool | str]:
    """Si ya aceptó la versión vigente, la pantalla no vuelve a mostrar el aviso."""
    if consentimiento.acepto(invitado):
        return {"aceptado": True, "version": consentimiento.VERSION_VIGENTE}
    return {"aceptado": False}
