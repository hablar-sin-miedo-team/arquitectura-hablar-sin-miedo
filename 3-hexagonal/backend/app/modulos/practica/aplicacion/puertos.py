"""Lo que Práctica necesita de afuera. Lo cumplen los adaptadores de salida."""

from typing import Protocol
from uuid import UUID


class RepositorioGrabaciones(Protocol):
    def grabacion_de_invitado(self, invitado_id: UUID) -> dict | None: ...

    def crear(
        self,
        grabacion_id: UUID,
        invitado_id: UUID,
        duracion_segundos: int,
        ruta_audio: str,
        datos_cuerpo: dict | None,
        etapas: list[str],
        reemplaza: UUID | None = None,
    ) -> None:
        """Si el invitado ya tiene su grabación, lanza YaExiste."""

    def buscar_de_invitado(self, grabacion_id: UUID, invitado_id: UUID) -> dict | None: ...

    def empezar_etapa(self, grabacion_id: UUID, tipo: str) -> None: ...

    def terminar_etapa(
        self, grabacion_id: UUID, tipo: str, puntaje: int | None, resultado: dict
    ) -> None: ...

    def fallar_etapa(self, grabacion_id: UUID, tipo: str, error: str) -> None: ...

    def guardar_duracion(self, grabacion_id: UUID, duracion_segundos: int) -> None: ...

    def terminar(self, grabacion_id: UUID, estado: str) -> None: ...

    def cerrar_atascada(self, grabacion_id: UUID) -> None: ...


class Almacenamiento(Protocol):
    def guardar(self, ruta: str, contenido: bytes, tipo_contenido: str) -> None:
        """Si no se puede guardar, lanza AlmacenamientoNoDisponible."""

    def borrar(self, ruta: str) -> None:
        """Si no se puede borrar, lanza AlmacenamientoNoDisponible."""
