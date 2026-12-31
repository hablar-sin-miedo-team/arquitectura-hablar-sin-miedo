"""Crear y reconocer al invitado por su cookie (contexto Identidad, ADR-0014).

La cookie lleva un token aleatorio; en la base solo se guarda su hash.
Así, quien lea la base no puede hacerse pasar por un invitado.
"""

import hashlib
import secrets
from dataclasses import dataclass
from uuid import UUID

from app.modulos.identidad import repositorios as repositorio


@dataclass(frozen=True)
class InvitadoNuevo:
    id: UUID
    token: str


def crear(version_consentimiento: str) -> InvitadoNuevo:
    """Crea un invitado que ya aceptó, con un token que nadie puede adivinar (32 bytes)."""
    token = secrets.token_urlsafe(32)
    invitado_id = repositorio.crear(hash_del_token(token), version_consentimiento)
    return InvitadoNuevo(id=invitado_id, token=token)


def reconocer(token: str | None) -> UUID | None:
    """El invitado de esa cookie, o None si no hay cookie, es inventada o ya venció."""
    if not token:
        return None
    return repositorio.buscar_vigente(hash_del_token(token))


def hash_del_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
