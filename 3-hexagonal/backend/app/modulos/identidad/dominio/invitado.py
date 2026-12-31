"""El invitado y su consentimiento (contexto Identidad). Python puro."""

import hashlib

# Versión del texto del aviso. Cambia cuando HSM-51 publique el texto oficial.
VERSION_VIGENTE = "1.0"
TIPOS_CONSENTIMIENTO = ("voz", "camara")


class ConsentimientoIncompleto(ValueError):
    """La persona no aceptó el uso de la voz y de la cámara."""


class DemasiadosInvitados(Exception):
    """Esa conexión ya creó demasiados invitados en la última hora (RN-36)."""


def hash_del_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
