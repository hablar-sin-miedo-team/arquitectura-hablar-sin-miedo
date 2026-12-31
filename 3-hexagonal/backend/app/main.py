"""Punto de entrada del monolito: crea la app FastAPI y sirve el frontend compilado."""

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from psycopg import OperationalError
from psycopg_pool import PoolTimeout

from app.compartido import salud
from app.compartido.conexion import SinBaseDeDatos
from app.modulos.identidad import rutas as consentimientos
from app.modulos.practica import rutas as grabaciones

CARPETA_FRONTEND = Path(__file__).resolve().parents[2] / "frontend" / "dist"

app = FastAPI(title="Hablar sin miedo")


@app.exception_handler(OperationalError)
@app.exception_handler(PoolTimeout)
@app.exception_handler(SinBaseDeDatos)
def base_no_disponible(_: Request, error: Exception) -> JSONResponse:
    """Si la base no responde, 503 con un mensaje claro en vez de un 500."""
    return JSONResponse(status_code=503, content={"detail": "La base de datos no responde."})


# Rutas de la API (siempre bajo /api)
app.include_router(salud.router, prefix="/api")
app.include_router(consentimientos.router, prefix="/api")
app.include_router(grabaciones.router, prefix="/api")

# Frontend compilado (npm run build). Se monta al final para no tapar /api.
if CARPETA_FRONTEND.is_dir():
    app.mount("/", StaticFiles(directory=CARPETA_FRONTEND, html=True), name="frontend")
