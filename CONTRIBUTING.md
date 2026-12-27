# Cómo contribuir

El detalle del modelo de ramas está en
[docs/arquitectura/modelo-de-ramas.md](docs/arquitectura/modelo-de-ramas.md).

## Ramas
- `main`: versión que se presenta. **Nadie sube directo.** Recibe PR desde `test`.
- `test`: integración y pruebas. Recibe PR desde `develop`.
- `develop`: trabajo diario (todas las carpetas de arquitectura, documentación y reglas).
- Ramas de trabajo: `HSM-XX-descripcion` (XX = número de la tarea en Jira), creadas desde
  `develop`.
  - Ejemplo: `HSM-13-detectar-muletillas`

## Commits
Formato: `tipo(HSM-n): descripción en español`, con la clave de la tarea de Jira entre paréntesis:
```
feat(HSM-13): detectar muletillas
```
Tipos: feat, fix, docs, refactor, test, chore, ci, build, perf, style.
Sin emojis y sin firma de ninguna IA en commits ni PR.

## Pull requests
1. Sube tu rama y abre un PR **hacia `develop`**.
   Título del PR: `HSM-n: descripción corta`.
2. Llena la plantilla (clave de Jira, rama destino y qué se hizo).
3. Se necesita **1 aprobación** de otro integrante para hacer merge.
4. `develop` pasa a `test` y `test` pasa a `main` solo mediante PR
   (por ejemplo, al cerrar un sprint o una entrega).
5. Cada PR debe ser pequeño y revisable: máximo 300–400 líneas cambiadas.

## Flujo rápido
```bash
git checkout develop && git pull
git checkout -b HSM-13-detectar-muletillas
# ...cambios...
git commit -m "feat(HSM-13): detectar muletillas"
git push -u origin HSM-13-detectar-muletillas
# abrir PR hacia develop
```

## Estados de Jira
Por hacer → En curso → En revisión → Listo.
- Al abrir el PR, la tarea pasa a **En revisión**.
- Pasa a **Listo** solo después del merge y con el CI en verde.

## Carpetas por arquitectura
- Cada arquitectura vive en su propia carpeta numerada: `1-monolito/`, `2-modular/`,
  `3-hexagonal/` y `4-microservicios/`. Se hacen una después de otra. Ver
  [ADR-0002](docs/arquitectura/adr/0002-carpeta-por-arquitectura.md) y
  [ADR-0015](docs/arquitectura/adr/0015-orden-de-las-arquitecturas.md).
- Cada carpeta tiene su `README.md`, su `AGENTS.md` y su propio `backend/` y `frontend/`.
- Antes de trabajar en una carpeta, lee su `AGENTS.md`. Un cambio de una arquitectura se
  hace solo dentro de su carpeta: no toques las demás.

## Arquitectura: DDD sobre capas
- El diseño del dominio sigue DDD (contextos, entidades y agregados), documentado en `docs/arquitectura`.
- En la versión monolito el código se ordena por capas: `rutas/` → `servicios/` → `repositorios/` → `modelos/`, y solo `integraciones/` llama a servicios externos. Las rutas nunca tocan la base.
- Un archivo por función dentro de cada capa (por ejemplo `servicios/velocidad.py`), para que pasar a monolito modular (`2-modular/`), a hexagonal (`3-hexagonal/`) y a microservicios (`4-microservicios/`) sea mover archivos.
