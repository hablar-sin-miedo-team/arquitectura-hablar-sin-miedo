"""El pool de repositorios/conexion.py contra la base de verdad."""

from app.repositorios.conexion import conexion


def test_si_la_base_corta_las_conexiones_el_pool_abre_otras(sql):
    with conexion() as con:
        con.execute("select 1")

    # Como cuando Render o Supabase cierran las conexiones que llevaban rato sin usarse:
    # se cortan todas las de la app (todas menos la de esta prueba) y se espera a que cierren.
    sql.execute(
        "select pg_terminate_backend(pid, 5000) from pg_stat_activity"
        " where datname = current_database() and usename = current_user"
        " and pid <> pg_backend_pid()"
    )

    with conexion() as con:
        assert con.execute("select 1 as uno").fetchone()["uno"] == 1
