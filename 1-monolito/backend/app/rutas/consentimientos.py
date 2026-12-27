from typing import Annotated

from fastapi import APIRouter, Cookie, HTTPException, Request, Response
from pydantic import BaseModel

from app.servicios import consentimiento, limites

router = APIRouter()

UN_DIA = 24 * 60 * 60


class Consentimiento(BaseModel):
    """Datos que envía la pantalla de consentimiento."""

    voz: bool
    camara: bool


@router.post("/consentimientos")
def crear_consentimiento(
    datos: Consentimiento,
    peticion: Request,
    respuesta: Response,
    invitado: Annotated[str | None, Cookie()] = None,
) -> dict[str, bool]:
    try:
        token = consentimiento.aceptar(
            datos.voz, datos.camara, invitado, _ip_del_visitante(peticion)
        )
    except consentimiento.ConsentimientoIncompleto as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except limites.DemasiadosInvitados as error:
        raise HTTPException(status_code=429, detail=str(error)) from error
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


def _ip_del_visitante(peticion: Request) -> str:
    """La IP de quien visita, no la del proxy de Render (RN-36).

    Delante de Render está Cloudflare, que pone CF-Connecting-IP y no deja que el visitante
    la cambie. Si no viene, Render pone la IP real al principio de X-Forwarded-For.
    En local no hay proxy y vale la de la conexión.
    """
    cabeceras = peticion.headers
    if ip := cabeceras.get("cf-connecting-ip"):
        return ip.strip()
    if reenviada := cabeceras.get("x-forwarded-for"):
        return reenviada.split(",")[0].strip()
    return peticion.client.host if peticion.client else ""
