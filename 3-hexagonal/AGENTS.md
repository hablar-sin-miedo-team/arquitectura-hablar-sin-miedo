# AGENTS.md — 3-hexagonal

Esta carpeta es la arquitectura **hexagonal** ([ADR-0013](../docs/arquitectura/adr/0013-arquitectura-hexagonal.md)):
un solo programa FastAPI y una sola base de datos, con los módulos del monolito modular y, dentro
de cada uno, puertos y adaptadores. También sirve el frontend React compilado (`frontend/dist`).

## Módulos (backend/app/modulos)
| Módulo | De qué se encarga |
|--------|-------------------|
| `identidad` | Invitados, consentimiento y límites de uso |
| `practica` | Grabaciones: recibirlas, guardar el audio y seguir su análisis |
| `analisis` | Audio, transcripción, velocidad, tono y nota |
| `entrenamiento` | Medallas y voz (solo dominio; todavía sin rutas) |

## Capas (las dependencias van hacia adentro)
| Carpeta | Qué tiene | Puede importar |
|---------|-----------|----------------|
| `dominio/` | Reglas, datos y errores. Python puro | Librería estándar y su propio dominio |
| `aplicacion/` | Casos de uso y `puertos.py` (lo que necesita de afuera) | Lo anterior, su aplicación y el `api.py` de otro módulo |
| `adaptadores/entrada/` | Rutas HTTP. Traducen peticiones y errores | Aplicación y dominio; **nunca** `adaptadores/salida` |
| `adaptadores/salida/` | Base de datos, Storage, Groq, Praat y PyAV | Lo que necesite para cumplir su puerto |

- Un caso de uso recibe sus puertos como parámetro; **nunca importa un adaptador**.
- `main.py` es el único que une cada puerto con su adaptador.
- Un adaptador nuevo (otra IA, otra base) se escribe sin tocar `dominio/` ni `aplicacion/`.
- Un módulo solo importa el `api.py` de otro, que solo expone su dominio y su aplicación.
- `compartido/` no importa ningún módulo. Solo `compartido/config.py` lee variables de entorno.
- `pruebas/test_capas_hexagonales.py` y `pruebas/test_limites_modulos.py` comprueban estas reglas.

## Pruebas
- Los casos de uso se prueban con adaptadores falsos (`pruebas/test_puertos.py`): sin Groq, sin
  Praat y sin base.

## Límites de la carpeta
- Trabaja solo dentro de `3-hexagonal/`. **No toques otras carpetas de arquitectura.**
- Nombres en español; términos técnicos comunes pueden ir en inglés.
- Sin secretos en el código: todo va en `.env` (raíz del repo).
- Antes de terminar: `pytest` y `ruff check .` en `backend/`, y `npm run build` en
  `frontend/`, deben pasar.
