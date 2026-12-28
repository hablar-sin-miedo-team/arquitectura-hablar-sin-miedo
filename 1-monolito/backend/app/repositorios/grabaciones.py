"""SQL de las grabaciones con sus etapas de análisis (agregado Grabación, contexto Práctica).

Las etapas no tienen repositorio propio: se guardan siempre a través de su grabación.
"""

from uuid import UUID

from psycopg.errors import UniqueViolation
from psycopg.types.json import Jsonb

from app.repositorios.conexion import conexion

# Orden en que se muestran las etapas (el de la tabla etapas_analisis).
ORDEN_ETAPAS = [
    "transcripcion",
    "velocidad",
    "muletillas",
    "tono",
    "cuerpo",
    "coherencia",
    "preguntas",
]


# Una grabación que sigue en procesando después de esto se da por atascada: el análisis
# de 5 minutos de audio tarda menos de 1 (por ejemplo, Render reinició a la mitad).
MINUTOS_PARA_ATASCADA = 10
MOTIVO_ATASCADA = "Se interrumpió el análisis."
_ATASCADA = (
    "(estado = 'procesando' and actualizado_en < now() - make_interval(mins => %(minutos)s))"
)


class YaExiste(Exception):
    """El invitado ya tiene su grabación (RN-02)."""


def grabacion_de_invitado(invitado_id: UUID) -> dict | None:
    """La grabación del invitado (tiene una como mucho), con su estado y si está atascada."""
    with conexion() as con:
        return con.execute(
            f"select id, estado, ruta_audio, {_ATASCADA} as atascada"
            " from grabaciones where invitado_id = %(invitado)s",
            {"minutos": MINUTOS_PARA_ATASCADA, "invitado": invitado_id},
        ).fetchone()


def crear(
    grabacion_id: UUID,
    invitado_id: UUID,
    duracion_segundos: int,
    ruta_audio: str,
    datos_cuerpo: dict | None,
    etapas: list[str],
    reemplaza: UUID | None = None,
) -> None:
    """Crea la grabación, con el audio ya subido, y sus etapas pendientes. Todo o nada.

    Con reemplaza, en el mismo paso borra esa grabación anterior del invitado (y sus etapas).
    """
    try:
        with conexion() as con:
            if reemplaza is not None:
                con.execute(
                    "delete from grabaciones where id = %s and invitado_id = %s",
                    (reemplaza, invitado_id),
                )
            con.execute(
                "insert into grabaciones"
                " (id, invitado_id, estado, duracion_segundos, ruta_audio, datos_cuerpo)"
                " values (%s, %s, 'procesando', %s, %s, %s)",
                (
                    grabacion_id,
                    invitado_id,
                    duracion_segundos,
                    ruta_audio,
                    Jsonb(datos_cuerpo) if datos_cuerpo is not None else None,
                ),
            )
            con.cursor().executemany(
                "insert into etapas_analisis (grabacion_id, tipo) values (%s, %s)",
                [(grabacion_id, tipo) for tipo in etapas],
            )
    except UniqueViolation as error:
        raise YaExiste from error


def buscar_de_invitado(grabacion_id: UUID, invitado_id: UUID) -> dict | None:
    """La grabación con sus etapas, solo si es de ese invitado. Dice si está atascada."""
    with conexion() as con:
        grabacion = con.execute(
            f"select id, estado, duracion_segundos, creado_en, {_ATASCADA} as atascada"
            " from grabaciones where id = %(id)s and invitado_id = %(invitado)s",
            {"minutos": MINUTOS_PARA_ATASCADA, "id": grabacion_id, "invitado": invitado_id},
        ).fetchone()
        if grabacion is None:
            return None
        grabacion["etapas"] = con.execute(
            "select tipo, estado, puntaje, resultado, error from etapas_analisis"
            " where grabacion_id = %s order by array_position(%s::text[], tipo)",
            (grabacion_id, ORDEN_ETAPAS),
        ).fetchall()
    return grabacion


def empezar_etapa(grabacion_id: UUID, tipo: str) -> None:
    with conexion() as con:
        con.execute(
            "update etapas_analisis set estado = 'procesando', intentos = intentos + 1,"
            " error = null where grabacion_id = %s and tipo = %s",
            (grabacion_id, tipo),
        )


def terminar_etapa(grabacion_id: UUID, tipo: str, puntaje: int | None, resultado: dict) -> None:
    with conexion() as con:
        con.execute(
            "update etapas_analisis set estado = 'listo', puntaje = %s, resultado = %s,"
            " error = null where grabacion_id = %s and tipo = %s",
            (puntaje, Jsonb(resultado), grabacion_id, tipo),
        )


def fallar_etapa(grabacion_id: UUID, tipo: str, error: str) -> None:
    """El error se guarda para depurar; la pantalla solo ve el estado."""
    with conexion() as con:
        con.execute(
            "update etapas_analisis set estado = 'error', error = %s"
            " where grabacion_id = %s and tipo = %s",
            (error, grabacion_id, tipo),
        )


def guardar_duracion(grabacion_id: UUID, duracion_segundos: int) -> None:
    """Cambia la duración que mandó el navegador por la real del audio (RN-12)."""
    with conexion() as con:
        con.execute(
            "update grabaciones set duracion_segundos = %s where id = %s",
            (duracion_segundos, grabacion_id),
        )


def terminar(grabacion_id: UUID, estado: str) -> None:
    """Pone la grabación en listo o error cuando ya no queda ninguna etapa por hacer.

    Solo si sigue en procesando: un análisis que llega tarde no cambia una grabación que
    ya se cerró por atascada.
    """
    with conexion() as con:
        con.execute(
            "update grabaciones set estado = %s where id = %s and estado = 'procesando'",
            (estado, grabacion_id),
        )


def cerrar_atascada(grabacion_id: UUID) -> None:
    """Pasa a error la grabación atascada y sus etapas sin terminar, todo junto (RN-35).

    Si ya no está atascada (por ejemplo, otra petición la cerró antes), no hace nada.
    """
    with conexion() as con:
        cerrada = con.execute(
            f"update grabaciones set estado = 'error' where id = %(id)s and {_ATASCADA}"
            " returning id",
            {"minutos": MINUTOS_PARA_ATASCADA, "id": grabacion_id},
        ).fetchone()
        if cerrada is not None:
            con.execute(
                "update etapas_analisis set estado = 'error', error = %s"
                " where grabacion_id = %s and estado in ('pendiente', 'procesando')",
                (MOTIVO_ATASCADA, grabacion_id),
            )
