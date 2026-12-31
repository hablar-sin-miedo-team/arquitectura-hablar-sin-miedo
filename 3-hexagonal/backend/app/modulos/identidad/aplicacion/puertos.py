"""Lo que Identidad necesita de afuera. Lo cumple el adaptador de la base."""

from typing import Protocol
from uuid import UUID


class RepositorioInvitados(Protocol):
    def crear(self, token_hash: str, version_consentimiento: str) -> UUID: ...

    def buscar_vigente(self, token_hash: str) -> UUID | None: ...

    def guardar_consentimientos(self, invitado_id: UUID, version: str) -> None: ...

    def acepto(self, invitado_id: UUID, version: str) -> bool: ...
