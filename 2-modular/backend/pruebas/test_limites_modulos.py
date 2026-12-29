"""Límites del monolito modular (ADR-0012).

1. Un módulo solo puede importar el archivo `api.py` de otro módulo.
2. `compartido/` no importa ningún módulo.
3. Ningún `rutas.py` importa `repositorios` ni `modelos`: pasa por un servicio.
4. Un `api.py` ofrece funciones y datos sueltos, nunca archivos enteros.
"""

import ast
import importlib
import inspect
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parents[1] / "app"


def _importados(archivo: Path, app: Path) -> list[str]:
    """Nombres completos que importa un archivo, también los relativos."""
    paquete = ["app", *archivo.relative_to(app).parent.parts]
    nombres = []
    for nodo in ast.walk(ast.parse(archivo.read_text(encoding="utf-8"))):
        if isinstance(nodo, ast.Import):
            nombres += [alias.name for alias in nodo.names]
        elif isinstance(nodo, ast.ImportFrom):
            base = paquete[: len(paquete) - nodo.level + 1] if nodo.level else []
            origen = ".".join(base + ([nodo.module] if nodo.module else []))
            nombres += [f"{origen}.{alias.name}" for alias in nodo.names]
    return nombres


def faltas(app: Path) -> list[str]:
    encontradas = []
    for archivo in sorted(app.rglob("*.py")):
        partes = archivo.relative_to(app).parts
        propio = partes[1] if partes[0] == "modulos" and len(partes) > 2 else None
        if propio is None and partes[0] != "compartido":
            continue  # main.py une los módulos: puede importar sus rutas
        for nombre in _importados(archivo, app):
            trozos = nombre.split(".")
            if trozos[:2] != ["app", "modulos"] or len(trozos) < 3 or trozos[2] == propio:
                continue
            if propio is None or trozos[3:4] != ["api"]:
                encontradas.append(f"{'/'.join(partes)} importa {nombre}")
    return encontradas


def faltas_de_capas(app: Path) -> list[str]:
    """Lee el árbol del código, así da igual cómo esté escrito el import."""
    return [
        f"{archivo.relative_to(app).as_posix()} importa {nombre}"
        for archivo in sorted(app.rglob("rutas.py"))
        for nombre in _importados(archivo, app)
        if {"repositorios", "modelos"} & set(nombre.split("."))
    ]


def test_los_modulos_respetan_sus_limites():
    assert (APP / "modulos").is_dir(), "No hay módulos que revisar"
    assert faltas(APP) == []


@pytest.mark.parametrize(
    "ruta, codigo, permitido",
    [
        ("modulos/practica/a.py", "from app.modulos.analisis import api", True),
        ("modulos/practica/a.py", "from app.modulos.analisis.api import medir", True),
        ("modulos/practica/a.py", "from app.modulos.practica.rutas import router", True),
        ("modulos/practica/a.py", "from app.modulos.analisis import servicios", False),
        ("modulos/practica/a.py", "import app.modulos.analisis.repositorios", False),
        ("modulos/practica/a.py", "from ..analisis.servicios import velocidad", False),
        ("compartido/a.py", "from app.modulos.analisis import api", False),
    ],
)
def test_la_regla_detecta_los_imports(tmp_path, ruta, codigo, permitido):
    archivo = tmp_path / ruta
    archivo.parent.mkdir(parents=True)
    archivo.write_text(codigo, encoding="utf-8")

    assert (faltas(tmp_path) == []) is permitido


def test_las_rutas_no_tocan_la_base():
    assert list(APP.rglob("rutas.py")), "No hay rutas que revisar"
    assert faltas_de_capas(APP) == []


@pytest.mark.parametrize(
    "codigo, permitido",
    [
        ("from app.modulos.practica.servicios import grabaciones", True),
        ("from app.modulos.practica import repositorios", False),
        ("from app.modulos.practica import (\n    repositorios,\n)", False),
        ("from . import repositorios as repo", False),
        ("import app.modulos.practica.modelos", False),
    ],
)
def test_la_regla_de_capas_detecta_los_imports(tmp_path, codigo, permitido):
    archivo = tmp_path / "modulos/practica/rutas.py"
    archivo.parent.mkdir(parents=True)
    archivo.write_text(codigo, encoding="utf-8")

    assert (faltas_de_capas(tmp_path) == []) is permitido


@pytest.mark.parametrize(
    "modulo", sorted(api.parent.name for api in APP.glob("modulos/*/api.py"))
)
def test_la_api_de_un_modulo_no_expone_archivos_enteros(modulo):
    api = importlib.import_module(f"app.modulos.{modulo}.api")

    assert [nombre for nombre, valor in vars(api).items() if inspect.ismodule(valor)] == []
