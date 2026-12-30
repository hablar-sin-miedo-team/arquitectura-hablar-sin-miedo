"""El SQL de repositorios/grabaciones.py contra la base de verdad."""

import uuid

import pytest

from app.modulos.identidad.adaptadores.salida import repositorios as invitados
from app.modulos.practica.adaptadores.salida import repositorios as grabaciones


@pytest.fixture
def invitado(sql):
    return invitados.crear(f"prueba-grabacion-{uuid.uuid4().hex}", "1.0")


def nueva_grabacion(invitado_id) -> uuid.UUID:
    grabacion_id = uuid.uuid4()
    grabaciones.crear(
        grabacion_id,
        invitado_id,
        30,
        f"grabaciones/{grabacion_id}/audio.webm",
        {"postura": 80},
        ["velocidad", "transcripcion"],  # al revés a propósito: deben salir en orden
    )
    return grabacion_id


def atascar(sql, grabacion_id) -> None:
    """Finge que lleva 11 minutos procesando (sin el trigger, con el rol de réplica)."""
    sql.execute("set session_replication_role = replica")
    sql.execute(
        "update grabaciones set actualizado_en = now() - interval '11 minutes' where id = %s",
        (grabacion_id,),
    )
    sql.execute("set session_replication_role = default")


def test_crea_la_grabacion_con_sus_etapas_pendientes(sql, invitado):
    assert grabaciones.grabacion_de_invitado(invitado) is None
    grabacion_id = nueva_grabacion(invitado)

    grabacion = grabaciones.buscar_de_invitado(grabacion_id, invitado)

    assert grabacion["estado"] == "procesando"
    assert grabacion["duracion_segundos"] == 30
    assert [e["tipo"] for e in grabacion["etapas"]] == ["transcripcion", "velocidad"]
    assert {e["estado"] for e in grabacion["etapas"]} == {"pendiente"}
    assert grabaciones.grabacion_de_invitado(invitado)["estado"] == "procesando"
    fila = sql.execute(
        "select datos_cuerpo from grabaciones where id = %s", (grabacion_id,)
    ).fetchone()
    assert fila[0] == {"postura": 80}


def test_guarda_la_duracion_real(sql, invitado):
    grabacion_id = nueva_grabacion(invitado)

    grabaciones.guardar_duracion(grabacion_id, 287)

    assert grabaciones.buscar_de_invitado(grabacion_id, invitado)["duracion_segundos"] == 287


def test_un_invitado_no_tiene_dos_grabaciones(sql, invitado):
    nueva_grabacion(invitado)

    with pytest.raises(grabaciones.YaExiste):
        nueva_grabacion(invitado)

    (total,) = sql.execute(
        "select count(*) from grabaciones where invitado_id = %s", (invitado,)
    ).fetchone()
    assert total == 1


def test_reemplaza_la_grabacion_anterior_y_sabe_si_esta_atascada(sql, invitado):
    anterior = nueva_grabacion(invitado)
    assert grabaciones.grabacion_de_invitado(invitado)["atascada"] is False
    atascar(sql, anterior)
    assert grabaciones.grabacion_de_invitado(invitado)["atascada"] is True

    nueva = uuid.uuid4()
    grabaciones.crear(
        nueva,
        invitado,
        20,
        f"grabaciones/{nueva}/audio.webm",
        None,
        ["transcripcion"],
        reemplaza=anterior,
    )

    assert grabaciones.grabacion_de_invitado(invitado)["id"] == nueva
    (etapas_viejas,) = sql.execute(
        "select count(*) from etapas_analisis where grabacion_id = %s", (anterior,)
    ).fetchone()
    assert etapas_viejas == 0


def test_cierra_en_error_la_grabacion_atascada_y_no_la_reabre(sql, invitado):
    grabacion_id = nueva_grabacion(invitado)
    grabaciones.empezar_etapa(grabacion_id, "transcripcion")
    grabaciones.cerrar_atascada(grabacion_id)  # aún no está atascada: no hace nada
    assert grabaciones.buscar_de_invitado(grabacion_id, invitado)["estado"] == "procesando"

    atascar(sql, grabacion_id)
    assert grabaciones.buscar_de_invitado(grabacion_id, invitado)["atascada"] is True
    grabaciones.cerrar_atascada(grabacion_id)
    # El análisis que se había cortado termina tarde: no debe volver a listo.
    grabaciones.terminar(grabacion_id, "listo")

    grabacion = grabaciones.buscar_de_invitado(grabacion_id, invitado)
    assert grabacion["estado"] == "error" and grabacion["atascada"] is False
    assert {e["error"] for e in grabacion["etapas"]} == {grabaciones.MOTIVO_ATASCADA}
    etapas = sql.execute(
        "select estado, error from etapas_analisis where grabacion_id = %s", (grabacion_id,)
    ).fetchall()
    assert etapas == [("error", grabaciones.MOTIVO_ATASCADA)] * 2
