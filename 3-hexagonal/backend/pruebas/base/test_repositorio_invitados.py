"""El SQL de repositorios/invitados.py contra la base de verdad."""

import psycopg
import pytest

from app.modulos.identidad.adaptadores.salida import repositorios as invitados


def test_crear_un_invitado_con_sus_consentimientos(sql):
    nuevo = invitados.crear("prueba-1", "1.0")

    assert invitados.buscar_vigente("prueba-1") == nuevo
    assert invitados.buscar_vigente("prueba-no-existe") is None
    assert invitados.acepto(nuevo, "1.0") is True


def test_si_fallan_los_consentimientos_no_queda_el_invitado(sql):
    # Una versión vacía rompe una regla de la base: no debe quedar nada a medias.
    with pytest.raises(psycopg.errors.CheckViolation):
        invitados.crear("prueba-a-medias", "")

    assert invitados.buscar_vigente("prueba-a-medias") is None


def test_un_invitado_vencido_no_se_encuentra(sql):
    sql.execute(
        "insert into invitados (token_hash, creado_en, borrar_en)"
        " values ('prueba-vencido', now() - interval '25 hours', now() - interval '1 hour')"
    )

    assert invitados.buscar_vigente("prueba-vencido") is None


def test_aceptar_dos_veces_no_duplica(sql):
    nuevo = invitados.crear("prueba-2", "1.0")
    invitados.guardar_consentimientos(nuevo, "1.0")

    filas = sql.execute(
        "select tipo from consentimientos where invitado_id = %s order by tipo", (nuevo,)
    ).fetchall()
    assert filas == [("camara",), ("voz",)]


def test_acepto_solo_con_la_misma_version(sql):
    nuevo = invitados.crear("prueba-3", "1.0")

    assert invitados.acepto(nuevo, "1.0") is True
    assert invitados.acepto(nuevo, "2.0") is False
    invitados.guardar_consentimientos(nuevo, "2.0")
    assert invitados.acepto(nuevo, "2.0") is True
