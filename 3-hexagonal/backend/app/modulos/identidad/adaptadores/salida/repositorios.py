"""Invitados y sus consentimientos (agregado Invitado, contexto Identidad).

Adaptador de salida. Solo SQL: las reglas están en dominio/, aplicacion/ y la migración 0001.
"""

from uuid import UUID

from app.compartido.conexion import conexion
from app.modulos.identidad.dominio.invitado import TIPOS_CONSENTIMIENTO


def crear(token_hash: str, version_consentimiento: str) -> UUID:
    """Crea el invitado con sus consentimientos en un solo paso: se guarda todo o nada.

    Un invitado solo existe después de aceptar. La base pone borrar_en a 24 horas (RN-04).
    """
    with conexion() as con:
        fila = con.execute(
            "insert into invitados (token_hash) values (%s) returning id", (token_hash,)
        ).fetchone()
        _insertar_consentimientos(con, fila["id"], version_consentimiento)
    return fila["id"]


def buscar_vigente(token_hash: str) -> UUID | None:
    """El invitado con ese hash, si todavía no venció."""
    with conexion() as con:
        fila = con.execute(
            "select id from invitados where token_hash = %s and borrar_en > now()",
            (token_hash,),
        ).fetchone()
    return fila["id"] if fila else None


def guardar_consentimientos(invitado_id: UUID, version: str) -> None:
    """Guarda voz y cámara de un invitado que ya existe."""
    with conexion() as con:
        _insertar_consentimientos(con, invitado_id, version)


def _insertar_consentimientos(con, invitado_id: UUID, version: str) -> None:
    """Si ya los aceptó en esa versión, no crea otra fila."""
    con.cursor().executemany(
        "insert into consentimientos (invitado_id, tipo, version_texto) values (%s, %s, %s)"
        " on conflict (invitado_id, tipo, version_texto) do nothing",
        [(invitado_id, tipo, version) for tipo in TIPOS_CONSENTIMIENTO],
    )


def acepto(invitado_id: UUID, version: str) -> bool:
    """True si aceptó voz y cámara en esa versión del texto."""
    with conexion() as con:
        fila = con.execute(
            "select count(distinct tipo) as tipos from consentimientos"
            " where invitado_id = %s and version_texto = %s",
            (invitado_id, version),
        ).fetchone()
    return fila["tipos"] == len(TIPOS_CONSENTIMIENTO)
