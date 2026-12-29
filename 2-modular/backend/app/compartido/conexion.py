"""Conexión a PostgreSQL: Supabase o la base local de Docker (DATABASE_URL).

La comparten todos los repositorios. En 2-modular irá a app/compartido/.
El pool se abre la primera vez que se usa, así que las pruebas sin base no lo necesitan.
"""

from collections.abc import Iterator
from contextlib import contextmanager

import psycopg
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.compartido import config

_pool: ConnectionPool | None = None


class SinBaseDeDatos(RuntimeError):
    """No hay DATABASE_URL en el .env."""


def _obtener_pool() -> ConnectionPool:
    global _pool
    if _pool is None:
        if not config.DATABASE_URL:
            raise SinBaseDeDatos("Falta DATABASE_URL en el .env (ver supabase/README.md).")
        _pool = ConnectionPool(
            config.DATABASE_URL,
            min_size=1,
            max_size=5,
            # Si la base no responde en 5 s, la API contesta 503 (ver main.py).
            timeout=5,
            # Render y Supabase cortan las conexiones inactivas: antes de prestar una,
            # el pool la prueba y, si está rota, abre otra en vez de responder 503.
            check=ConnectionPool.check_connection,
            kwargs={"row_factory": dict_row},
            open=True,
        )
    return _pool


@contextmanager
def conexion() -> Iterator[psycopg.Connection]:
    """Una conexión con su transacción: guarda al salir y deshace todo si hay un error."""
    with _obtener_pool().connection() as con:
        yield con
