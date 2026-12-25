"""Acepta el consentimiento de un invitado (HSM-32).

Todavía no se guarda en la base: falta la tabla CONSENTIMIENTO.
"""

from uuid import UUID, uuid4


class ConsentimientoIncompleto(ValueError):
    """La persona no aceptó el uso de la voz y de la cámara."""


def aceptar(voz: bool, camara: bool, invitado: str | None = None) -> str:
    """Devuelve el identificador del invitado.

    Reglas:
    1. Si falta el permiso de voz o el de cámara, lanza ConsentimientoIncompleto.
    2. Si ya trae un identificador válido, se conserva.
    3. Si no, devuelve uno nuevo que nadie pueda adivinar.
    """
    if not (voz and camara):
        raise ConsentimientoIncompleto("Falta aceptar el uso de la voz y de la cámara.")
    if invitado and _es_uuid(invitado):
        return invitado
    return str(uuid4())


def _es_uuid(texto: str) -> bool:
    try:
        UUID(texto)
    except ValueError:
        return False
    return True
