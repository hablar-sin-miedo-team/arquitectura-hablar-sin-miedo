"""La configuración debe encontrar el .env de la raíz del repositorio."""

from app.compartido import config


def test_la_raiz_del_repositorio_es_correcta():
    # Si el número de carpetas está mal, las claves quedan vacías sin avisar.
    assert (config.RAIZ_REPO / ".env.example").is_file()
