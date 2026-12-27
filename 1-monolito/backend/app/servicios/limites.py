"""Cuántos invitados nuevos se crean desde una misma conexión (RN-36, HSM-63, contexto Identidad).

Cada invitado puede subir un audio de 25 MB y gastar la cuota gratis de Groq: sin límite,
un script podría agotarla. Se cuenta en la memoria del servidor, sin base: alcanza con el
único servidor de Render. Si Render reinicia el servicio, la cuenta vuelve a cero.
"""

import threading
import time

INVITADOS_POR_HORA = 5
VENTANA_SEGUNDOS = 60 * 60
# Pasado este número de conexiones guardadas se olvidan las que ya no tienen invitados en
# la última hora, para que la memoria no crezca sin fin.
MAXIMO_DE_CONEXIONES = 10_000

_creados: dict[str, list[float]] = {}
_candado = threading.Lock()


class DemasiadosInvitados(Exception):
    """Esa conexión ya creó INVITADOS_POR_HORA invitados en la última hora."""


def comprobar(conexion: str) -> None:
    """Lanza DemasiadosInvitados si esa conexión ya llegó al máximo de la última hora."""
    with _candado:
        if len(_recientes(conexion, time.monotonic())) >= INVITADOS_POR_HORA:
            raise DemasiadosInvitados(
                "Hiciste muchas pruebas seguidas. Inténtalo de nuevo en una hora."
            )


def contar(conexion: str) -> None:
    """Anota un invitado nuevo de esa conexión. Se llama solo si se creó de verdad."""
    ahora = time.monotonic()
    with _candado:
        _recientes(conexion, ahora).append(ahora)
        if len(_creados) > MAXIMO_DE_CONEXIONES:
            for otra in [c for c, marcas in _creados.items() if not _vigentes(marcas, ahora)]:
                del _creados[otra]


def _recientes(conexion: str, ahora: float) -> list[float]:
    """Las horas de los invitados de esa conexión en la última hora (quita las viejas)."""
    marcas = _vigentes(_creados.get(conexion, []), ahora)
    _creados[conexion] = marcas
    return marcas


def _vigentes(marcas: list[float], ahora: float) -> list[float]:
    return [m for m in marcas if m > ahora - VENTANA_SEGUNDOS]
