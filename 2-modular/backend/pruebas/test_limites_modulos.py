"""Límites del monolito modular (ADR-0012).

1. Un módulo solo puede importar el archivo `api.py` de otro módulo.
2. `compartido/` no importa ningún módulo.
"""

import ast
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
