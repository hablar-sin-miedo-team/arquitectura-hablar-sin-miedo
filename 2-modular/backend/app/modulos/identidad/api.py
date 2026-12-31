"""Lo único que otros módulos pueden usar de Identidad (ADR-0012)."""

from app.modulos.identidad.servicios.consentimiento import acepto
from app.modulos.identidad.servicios.invitados import reconocer

__all__ = ["acepto", "reconocer"]
