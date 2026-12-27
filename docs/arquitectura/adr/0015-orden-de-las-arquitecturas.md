# ADR-0015: Orden y numeración de las arquitecturas

- **Estado:** propuesta
- **Fecha:** 2026-12-25
- **Carpeta(s) afectadas:** 1-monolito / 2-modular / 3-hexagonal / 4-microservicios / docs

## Contexto
[ADR-0002](0002-carpeta-por-arquitectura.md) preveía `3-microservicios/` y una cuarta por
definir, con las migraciones después de la beta del 4 de enero. El curso pide tener la
arquitectura modular y la hexagonal en esa fecha. El
[plan de migraciones](../plan-migraciones.md), aprobado el 22 de diciembre, cambia el orden.

## Decisión
- Las carpetas son `1-monolito/`, `2-modular/`, `3-hexagonal/` y `4-microservicios/`.
- Se migra antes de la beta, con poco código.
- Las funciones nuevas se escriben solo en `3-hexagonal/`, y de ahí sale la beta.
- Si el 30 de diciembre `3-hexagonal/` no está en verde, la beta sale de `2-modular/`.
- `4-microservicios/` queda para después de la beta.

Del ADR-0002 sigue vigente todo lo demás: un repositorio, una carpeta por arquitectura con
su `README.md`, su `AGENTS.md`, su `backend/` y su `frontend/`, y sin ramas `arch/*`.

## Alternativas consideradas
- **Mantener el orden del ADR-0002:** la beta saldría del monolito, sin modular ni hexagonal
  para la fecha que pide el curso.
- **Una sola carpeta modular con puertos:** menos trabajo, pero no deja comparar las dos.

## Consecuencias
- Se pueden comparar las dos arquitecturas en la defensa.
- Hay código repetido entre carpetas y el CI revisa cada una.
- Antes de publicar la beta, `render.yaml` debe apuntar a la carpeta de donde salga.
