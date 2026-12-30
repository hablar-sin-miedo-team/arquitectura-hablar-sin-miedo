# AGENTS.md — 2-modular

Esta carpeta es la arquitectura **monolito modular** ([ADR-0012](../docs/arquitectura/adr/0012-monolito-modular.md)):
un solo programa FastAPI y una sola base de datos, repartidos en módulos. También sirve el
frontend React compilado (`frontend/dist`).

## Módulos (backend/app/modulos)
| Módulo | De qué se encarga |
|--------|-------------------|
| `identidad` | Invitados, consentimiento y límites de uso |
| `practica` | Grabaciones: recibirlas, guardar el audio y seguir su análisis |
| `analisis` | Audio, transcripción, velocidad, tono y nota |
| `entrenamiento` | Medallas y voz (solo reglas; todavía sin rutas) |

El diseño DDD tiene además `contenido`. Un módulo se crea cuando tiene código.

## Límites entre módulos
- Un módulo solo importa el `api.py` de otro, **nunca sus archivos internos**.
- Si otro módulo necesita algo nuevo, se expone en el `api.py` del dueño: funciones y datos sueltos, no archivos enteros.
- `compartido/` (configuración, conexión, salud) no importa ningún módulo.
- `main.py` une los módulos: es el único que importa las rutas de todos.
- `pruebas/test_limites_modulos.py` comprueba estas reglas.

## Capas dentro de un módulo
- `rutas.py` solo recibe peticiones y llama a servicios. **Nunca toca la base.**
- `servicios/` tiene la lógica. Un archivo por función.
- `repositorios.py` es el único acceso a las tablas del módulo. No leas tablas de otro
  módulo: pídeselo a su `api.py`.
- `integraciones/` es lo único que llama a servicios externos (Groq, Supabase Storage).
- Solo `compartido/config.py` lee variables de entorno.

## Límites de la carpeta
- Trabaja solo dentro de `2-modular/`. **No toques otras carpetas de arquitectura.**
- Nombres en español; términos técnicos comunes pueden ir en inglés.
- Sin secretos en el código: todo va en `.env` (raíz del repo).
- Antes de terminar: `pytest` y `ruff check .` en `backend/`, y `npm run build` en
  `frontend/`, deben pasar.
