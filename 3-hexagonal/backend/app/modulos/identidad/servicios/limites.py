"""Cuántos invitados nuevos se crean desde una misma conexión (RN-36, HSM-63, contexto Identidad).

Cada invitado puede subir un audio de 25 MB y gastar la cuota gratis de Groq: sin límite,
un script podría agotarla. El máximo por hora sale de config (INVITADOS_POR_HORA, 50 si
no se pone): alcanza para un salón entero que sale a internet con la misma IP.

Se cuenta en la memoria del servidor, sin base: alcanza con el único servidor de Render.
Si Render reinicia el servicio, la cuenta vuelve a cero.
"""

import threading
import time

from app.compartido import config

INVITADOS_POR_HORA = config.INVITADOS_POR_HORA
VENTANA_SEGUNDOS = 60 * 60
# Pasado este número de conexiones guardadas se olvidan las que ya no tienen invitados en
# la última hora, para que la memoria no crezca sin fin.
MAXIMO_DE_CONEXIONES = 10_000

_creados: dict[str, list[float]] = {}
_candado = threading.Lock()


class DemasiadosInvitados(Exception):
    """Esa conexión ya creó INVITADOS_POR_HORA invitados en la última hora."""


def reservar(conexion: str) -> float:
    """Aparta un lugar para un invitado nuevo de esa conexión y devuelve su marca.

    Comprobar y apartar van juntos bajo el candado: así, muchas peticiones a la vez no
    pueden pasar todas antes de que se cuente ninguna. Si ya no hay lugar, lanza
    DemasiadosInvitados.
    """
    ahora = time.monotonic()
    with _candado:
        marcas = _recientes(conexion, ahora)
        if len(marcas) >= INVITADOS_POR_HORA:
            raise DemasiadosInvitados(
                "Hiciste muchas pruebas seguidas. Inténtalo de nuevo en una hora."
            )
        marcas.append(ahora)
        if len(_creados) > MAXIMO_DE_CONEXIONES:
            for otra in [c for c, m in _creados.items() if not _vigentes(m, ahora)]:
                del _creados[otra]
    return ahora


def devolver(conexion: str, marca: float) -> None:
    """Libera el lugar apartado si al final no se creó el invitado (por ejemplo, falló la base)."""
    with _candado:
        marcas = _creados.get(conexion, [])
        if marca in marcas:
            marcas.remove(marca)


def _recientes(conexion: str, ahora: float) -> list[float]:
    """Las marcas de esa conexión en la última hora (quita las viejas)."""
    marcas = _vigentes(_creados.get(conexion, []), ahora)
    _creados[conexion] = marcas
    return marcas


def _vigentes(marcas: list[float], ahora: float) -> list[float]:
    return [m for m in marcas if m > ahora - VENTANA_SEGUNDOS]
