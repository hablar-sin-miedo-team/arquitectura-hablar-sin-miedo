"""El SQL de repositorios/grabaciones.py contra la base de verdad."""

import uuid

import pytest

from app.repositorios import grabaciones, invitados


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
    # Sin el trigger (rol de réplica), para poder fingir que lleva 11 minutos procesando.
    sql.execute("set session_replication_role = replica")
    sql.execute(
        "update grabaciones set actualizado_en = now() - interval '11 minutes' where id = %s",
        (anterior,),
    )
    sql.execute("set session_replication_role = default")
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
