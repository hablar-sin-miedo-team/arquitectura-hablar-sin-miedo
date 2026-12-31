"""La grabación y sus errores (contexto Práctica). Python puro."""

# Motivo con que se cierra una grabación que se quedó a medias (RN-35).
MOTIVO_ATASCADA = "Se interrumpió el análisis."


class YaExiste(Exception):
    """El invitado ya tiene su grabación (RN-02)."""


class AlmacenamientoNoDisponible(Exception):
    """No se pudo guardar o borrar el audio."""


# --- Errores: la ruta convierte cada uno en su código HTTP (ver el contrato de la API). ---
class ErrorDeGrabacion(Exception):
    """Algo impide crear o ver la grabación. El mensaje es para la persona."""


class SinSesion(ErrorDeGrabacion):
    pass


class SinConsentimiento(ErrorDeGrabacion):
    pass


class SoloConCuenta(ErrorDeGrabacion):
    pass


class YaTieneGrabacion(ErrorDeGrabacion):
    pass


class AudioDemasiadoGrande(ErrorDeGrabacion):
    pass


class FormatoNoAdmitido(ErrorDeGrabacion):
    pass


class DatosNoValidos(ErrorDeGrabacion):
    pass


class NoEncontrada(ErrorDeGrabacion):
    pass


class AudioNoGuardado(ErrorDeGrabacion):
    pass
