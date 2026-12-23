from fastapi import APIRouter, HTTPException, Response

from app.modelos.consentimiento import Consentimiento
from app.servicios import consentimiento

router = APIRouter()


@router.post("/consentimientos")
def crear_consentimiento(datos: Consentimiento, respuesta: Response) -> dict[str, bool]:
    try:
        invitado = consentimiento.aceptar(datos.voz, datos.camara)
    except consentimiento.ConsentimientoIncompleto as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    respuesta.set_cookie("invitado", invitado, httponly=True, secure=True, samesite="lax")
    return {"aceptado": True}
