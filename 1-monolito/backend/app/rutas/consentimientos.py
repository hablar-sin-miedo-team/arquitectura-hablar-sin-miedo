from fastapi import APIRouter, HTTPException, Response
from pydantic import BaseModel

from app.servicios import consentimiento

router = APIRouter()


class Consentimiento(BaseModel):
    """Datos que envía la pantalla de consentimiento."""

    voz: bool
    camara: bool


@router.post("/consentimientos")
def crear_consentimiento(datos: Consentimiento, respuesta: Response) -> dict[str, bool]:
    try:
        invitado = consentimiento.aceptar(datos.voz, datos.camara)
    except consentimiento.ConsentimientoIncompleto as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    respuesta.set_cookie("invitado", invitado, httponly=True, secure=True, samesite="lax")
    return {"aceptado": True}
