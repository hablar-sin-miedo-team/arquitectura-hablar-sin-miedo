"""Pruebas contra una base PostgreSQL de verdad: la de Docker (docker compose up -d).

Por seguridad solo corren si DATABASE_URL apunta a este equipo, para no escribir datos
de prueba en Supabase. Sin base se saltan; con HSM_EXIGIR_BASE=1 (el CI) fallan.
"""

import os
from urllib.parse import urlparse

import psycopg
import pytest

from app.compartido import config

EQUIPO_LOCAL = {"localhost", "127.0.0.1", "db"}


@pytest.fixture(scope="session", autouse=True)
def base_local():
    exigir = os.getenv("HSM_EXIGIR_BASE") == "1"
    host = urlparse(config.DATABASE_URL).hostname if config.DATABASE_URL else None
    if host not in EQUIPO_LOCAL:
        motivo = f"DATABASE_URL no apunta a la base local de Docker (host: {host})"
        pytest.fail(motivo) if exigir else pytest.skip(motivo)
    try:
        psycopg.connect(config.DATABASE_URL, connect_timeout=3).close()
    except psycopg.OperationalError as error:
        motivo = f"La base local no responde: levántala con docker compose up -d ({error})"
        pytest.fail(motivo) if exigir else pytest.skip(motivo)


@pytest.fixture
def sql():
    """Una conexión para preparar y limpiar datos. Borra los invitados de prueba al final."""
    with psycopg.connect(config.DATABASE_URL, autocommit=True) as con:
        yield con
        con.execute("delete from invitados where token_hash like 'prueba-%'")
