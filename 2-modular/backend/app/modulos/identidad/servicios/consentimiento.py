"""Consentimiento de voz y cámara del invitado (contexto Identidad, HSM-32 y HSM-33)."""

from app.modulos.identidad import repositorios as repositorio
from app.modulos.identidad.servicios import invitados, limites

# Versión del texto del aviso. Cambia cuando HSM-51 publique el texto oficial.
VERSION_VIGENTE = "1.0"


class ConsentimientoIncompleto(ValueError):
    """La persona no aceptó el uso de la voz y de la cámara."""


def aceptar(voz: bool, camara: bool, token: str | None = None, conexion: str = "") -> str:
    """Guarda el consentimiento y devuelve el token para la cookie del invitado.

    Reglas:
    1. Si falta el permiso de voz o el de cámara, lanza ConsentimientoIncompleto.
    2. Si la cookie es de un invitado que no venció, se conserva el mismo invitado y token.
    3. Si no, se crea un invitado nuevo con sus consentimientos, en un solo paso.
    4. Aceptar dos veces la misma versión no crea otra fila (lo hace la base).
    5. Desde una misma conexión se crean como mucho limites.INVITADOS_POR_HORA invitados
       por hora (RN-36): si no, lanza limites.DemasiadosInvitados. Volver con la cookie
       vigente no cuenta, y si falla la creación el lugar se devuelve.
    """
    if not (voz and camara):
        raise ConsentimientoIncompleto("Falta aceptar el uso de la voz y de la cámara.")
    invitado_id = invitados.reconocer(token)
    if invitado_id is None:
        marca = limites.reservar(conexion)
        try:
            # Invitado y consentimientos se crean juntos: nunca queda uno sin aceptar.
            return invitados.crear(VERSION_VIGENTE).token
        except Exception:
            limites.devolver(conexion, marca)
            raise
    repositorio.guardar_consentimientos(invitado_id, VERSION_VIGENTE)
    return token


def acepto(token: str | None) -> bool:
    """True si el invitado de esa cookie aceptó la versión vigente (RN-08)."""
    invitado_id = invitados.reconocer(token)
    return invitado_id is not None and repositorio.acepto(invitado_id, VERSION_VIGENTE)
