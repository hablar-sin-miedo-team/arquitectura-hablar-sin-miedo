# AGENTS.md — 1-monolito

Esta carpeta es la arquitectura **monolito por capas**: un solo programa FastAPI que
también sirve el frontend React compilado (`frontend/dist`).

## Reglas de capas (backend/app)
- `rutas/` solo recibe peticiones y llama a `servicios/`. **Nunca toca la base.**
- `servicios/` tiene la lógica. Un archivo por función (`velocidad.py`, `nota.py`, ...).
- `repositorios/` es el único acceso a la base de datos.
- `modelos/` define tablas y esquemas.
- `integraciones/` es lo único que llama a servicios externos (Groq, Gemini, Hugging Face).
- `config.py` es lo único que lee variables de entorno.
- Dirección permitida: rutas → servicios → repositorios / integraciones → modelos.

## Límites
- Trabaja solo dentro de `1-monolito/`. **No toques otras carpetas de arquitectura.**
- Nombres en español; términos técnicos comunes pueden ir en inglés.
- Sin secretos en el código: todo va en `.env` (raíz del repo).
- Antes de terminar: `pytest` en `backend/` y `npm run build` en `frontend/` deben pasar.
