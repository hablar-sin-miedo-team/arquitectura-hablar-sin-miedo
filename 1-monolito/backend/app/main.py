"""Punto de entrada del monolito: crea la app FastAPI y sirve el frontend compilado."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.rutas import consentimientos, salud

CARPETA_FRONTEND = Path(__file__).resolve().parents[2] / "frontend" / "dist"

app = FastAPI(title="Hablar sin miedo")

# Rutas de la API (siempre bajo /api)
app.include_router(salud.router, prefix="/api")
app.include_router(consentimientos.router, prefix="/api")

# Frontend compilado (npm run build). Se monta al final para no tapar /api.
if CARPETA_FRONTEND.is_dir():
    app.mount("/", StaticFiles(directory=CARPETA_FRONTEND, html=True), name="frontend")
