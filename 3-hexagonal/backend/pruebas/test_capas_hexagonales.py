"""Capas de la arquitectura hexagonal (ADR-0013). Las dependencias van hacia adentro.

1. `dominio/` es Python puro: solo la librería estándar y el dominio de su módulo.
2. `aplicacion/` usa además su propia capa y el `api.py` de otro módulo.
3. Los adaptadores de entrada no usan los de salida: los une `main.py`.
4. `api.py` solo expone el dominio y la aplicación de su módulo.
"""

import sys
from pathlib import Path

import pytest

from pruebas.test_limites_modulos import _importados

APP = Path(__file__).resolve().parents[1] / "app"
# Son de la librería estándar, pero hablan con el exterior.
PROHIBIDOS = {"sqlite3", "socket", "http", "urllib", "os"}
CAPAS_PERMITIDAS = {
    "dominio": {"dominio"},
    "aplicacion": {"dominio", "aplicacion"},
    "api.py": {"dominio", "aplicacion"},
}


def _permitido(nombre: str, modulo: str, capa: str) -> bool:
    trozos = nombre.split(".")
    if trozos[0] != "app":
        return trozos[0] in sys.stdlib_module_names and trozos[0] not in PROHIBIDOS
    if trozos[:2] != ["app", "modulos"] or len(trozos) < 4:
        return False
    if trozos[2] == modulo:
        return trozos[3] in CAPAS_PERMITIDAS[capa]
    return capa == "aplicacion" and trozos[3] == "api"


def faltas(app: Path) -> list[str]:
    encontradas = []
    for archivo in sorted(app.glob("modulos/*/**/*.py")):
        partes = archivo.relative_to(app).parts
        modulo, capa = partes[1], partes[2]
        for nombre in _importados(archivo, app):
            if capa in CAPAS_PERMITIDAS:
                mal = not _permitido(nombre, modulo, capa)
            else:
                mal = partes[2:4] == ("adaptadores", "entrada") and ".adaptadores.salida" in nombre
            if mal:
                encontradas.append(f"{'/'.join(partes)} importa {nombre}")
    return encontradas


def test_las_capas_solo_dependen_hacia_adentro():
    assert list(APP.glob("modulos/*/dominio/*.py")), "No hay dominio que revisar"
    assert faltas(APP) == []


@pytest.mark.parametrize(
    "ruta, codigo, permitido",
    [
        ("dominio/a.py", "from datetime import datetime", True),
        ("dominio/a.py", "from app.modulos.analisis.dominio import nota", True),
        ("dominio/a.py", "import httpx2", False),
        ("dominio/a.py", "import sqlite3", False),
        ("dominio/a.py", "from app.compartido import config", False),
        ("dominio/a.py", "from ..aplicacion import puertos", False),
        ("aplicacion/a.py", "from app.modulos.analisis.aplicacion import puertos", True),
        ("aplicacion/a.py", "from app.modulos.practica.api import grabacion", True),
        ("aplicacion/a.py", "from fastapi import APIRouter", False),
        ("aplicacion/a.py", "from ..adaptadores.salida import groq_whisper", False),
        ("api.py", "from app.modulos.analisis.aplicacion.analisis import Analisis", True),
        ("api.py", "from app.modulos.analisis.adaptadores.salida import praat", False),
        ("adaptadores/entrada/a.py", "from fastapi import APIRouter", True),
        ("adaptadores/salida/a.py", "import httpx2", True),
        ("adaptadores/entrada/a.py", "from ..salida import groq_whisper", False),
        (
            "adaptadores/entrada/a.py",
            "from app.modulos.analisis.adaptadores.salida import groq_whisper",
            False,
        ),
    ],
)
def test_la_regla_detecta_los_imports(tmp_path, ruta, codigo, permitido):
    archivo = tmp_path / "modulos" / "analisis" / ruta
    archivo.parent.mkdir(parents=True)
    archivo.write_text(codigo, encoding="utf-8")

    assert (faltas(tmp_path) == []) is permitido
