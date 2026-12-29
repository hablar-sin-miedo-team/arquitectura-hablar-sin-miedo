"""Lo único que otros módulos pueden usar de Identidad (ADR-0012)."""

from app.modulos.identidad.servicios import consentimiento, invitados

__all__ = ["consentimiento", "invitados"]
