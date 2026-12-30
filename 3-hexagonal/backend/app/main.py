"""Punto de entrada: une cada puerto con su adaptador, crea la app y sirve el frontend.

Es el único archivo que conoce a la vez los casos de uso y los adaptadores.
"""

from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from psycopg import OperationalError
from psycopg_pool import PoolTimeout

from app.compartido import config, salud
from app.compartido.conexion import SinBaseDeDatos
from app.modulos.analisis.adaptadores.salida.groq_whisper import TranscriptorGroq
from app.modulos.analisis.adaptadores.salida.praat import MedidorPraat
from app.modulos.analisis.api import Analisis
from app.modulos.identidad.adaptadores.entrada import rutas as rutas_identidad
from app.modulos.identidad.adaptadores.salida import repositorios as repositorio_identidad
from app.modulos.identidad.api import Consentimientos
from app.modulos.identidad.aplicacion import limites
from app.modulos.practica.adaptadores.entrada import rutas as rutas_practica
from app.modulos.practica.adaptadores.salida import almacenamiento
from app.modulos.practica.adaptadores.salida import repositorios as repositorio_practica
from app.modulos.practica.aplicacion.grabaciones import Grabaciones

CARPETA_FRONTEND = Path(__file__).resolve().parents[2] / "frontend" / "dist"

limites.INVITADOS_POR_HORA = config.INVITADOS_POR_HORA
analisis = Analisis(TranscriptorGroq(), MedidorPraat())
identidad = Consentimientos(repositorio_identidad)
grabaciones = Grabaciones(repositorio_practica, almacenamiento, analisis, identidad)

app = FastAPI(title="Hablar sin miedo")


@app.exception_handler(OperationalError)
@app.exception_handler(PoolTimeout)
@app.exception_handler(SinBaseDeDatos)
def base_no_disponible(_: Request, error: Exception) -> JSONResponse:
    """Si la base no responde, 503 con un mensaje claro en vez de un 500."""
    return JSONResponse(status_code=503, content={"detail": "La base de datos no responde."})


# Rutas de la API (siempre bajo /api)
app.include_router(salud.router, prefix="/api")
app.include_router(rutas_identidad.crear_router(identidad), prefix="/api")
app.include_router(rutas_practica.crear_router(grabaciones), prefix="/api")

# Frontend compilado (npm run build). Se monta al final para no tapar /api.
if CARPETA_FRONTEND.is_dir():
    app.mount("/", StaticFiles(directory=CARPETA_FRONTEND, html=True), name="frontend")
