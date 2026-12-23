"""Datos que envía la pantalla de consentimiento."""

from pydantic import BaseModel


class Consentimiento(BaseModel):
    voz: bool
    camara: bool
