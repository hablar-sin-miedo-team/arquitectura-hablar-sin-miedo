# Cómo contribuir

El detalle del modelo de ramas está en
[docs/arquitectura/modelo-de-ramas.md](docs/arquitectura/modelo-de-ramas.md).

## Ramas
- `main`: versión que se presenta. **Nadie sube directo.** Recibe PR desde `test`.
- `test`: integración y pruebas. Recibe PR desde `develop`.
- `develop`: trabajo diario y base común (frontend, documentación, reglas).
- `arch/monolito`, `arch/modular`, `arch/microservicios`: una rama larga por arquitectura.
- Ramas de trabajo: `HSM-XX-descripcion` (XX = número de la tarea en Jira), creadas desde la
  rama donde se va a trabajar (`develop` o la `arch/*` que toque).
  - Ejemplo: `HSM-13-detectar-muletillas`

## Commits
Cada commit empieza con la clave de Jira, luego el tipo y la descripción:
```
HSM-13 feat: detectar muletillas
```
Tipos: feat, fix, docs, refactor, test, chore, ci, build, perf, style.

## Pull requests
1. Sube tu rama y abre un PR **hacia la rama de la que saliste** (`develop` o una `arch/*`).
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
git commit -m "HSM-13 feat: detectar muletillas"
git push -u origin HSM-13-detectar-muletillas
# abrir PR hacia develop
```
