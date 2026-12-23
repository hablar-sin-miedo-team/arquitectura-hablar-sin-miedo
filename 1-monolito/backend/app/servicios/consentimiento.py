"""Acepta el consentimiento de un invitado (HSM-32).

Todavía no se guarda en la base: falta la tabla CONSENTIMIENTO.
"""

from uuid import uuid4


class ConsentimientoIncompleto(ValueError):
    """La persona no aceptó el uso de la voz y de la cámara."""


def aceptar(voz: bool, camara: bool) -> str:
    """Devuelve el identificador de un invitado nuevo.

    Reglas:
    1. Si falta el permiso de voz o el de cámara, lanza ConsentimientoIncompleto.
    2. Si están los dos, devuelve un identificador que nadie pueda adivinar.
    """
    if not (voz and camara):
        raise ConsentimientoIncompleto("Falta aceptar el uso de la voz y de la cámara.")
    return str(uuid4())
