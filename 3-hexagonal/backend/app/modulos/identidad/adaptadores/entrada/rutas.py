from typing import Annotated

from fastapi import APIRouter, Cookie, HTTPException, Request, Response
from pydantic import BaseModel

from app.modulos.identidad.api import Consentimientos
from app.modulos.identidad.dominio.invitado import (
    VERSION_VIGENTE,
    ConsentimientoIncompleto,
    DemasiadosInvitados,
)

UN_DIA = 24 * 60 * 60


class Consentimiento(BaseModel):
    """Datos que envía la pantalla de consentimiento."""

    voz: bool
    camara: bool


def crear_router(consentimientos: Consentimientos) -> APIRouter:
    router = APIRouter()

    @router.post("/consentimientos")
    def crear_consentimiento(
        datos: Consentimiento,
        peticion: Request,
        respuesta: Response,
        invitado: Annotated[str | None, Cookie()] = None,
    ) -> dict[str, bool]:
        try:
            token = consentimientos.aceptar(
                datos.voz, datos.camara, invitado, _ip_del_visitante(peticion)
            )
        except ConsentimientoIncompleto as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        except DemasiadosInvitados as error:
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
        if consentimientos.acepto(invitado):
            return {"aceptado": True, "version": VERSION_VIGENTE}
        return {"aceptado": False}

    return router


def _ip_del_visitante(peticion: Request) -> str:
    """La IP de quien visita, no la del proxy de Render (RN-36).

    Delante de Render está Cloudflare, que pone CF-Connecting-IP y no deja que el visitante
    la cambie. Si no viene (en local no hay Cloudflare), vale la IP de la conexión.
    X-Forwarded-For no se usa: el visitante puede inventar sus primeros valores y saltarse
    el límite (revisión de Jostin y Erick en el #41).
    """
    if ip := peticion.headers.get("cf-connecting-ip"):
        return ip.strip()
    return peticion.client.host if peticion.client else ""
