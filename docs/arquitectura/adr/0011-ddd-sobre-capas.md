# ADR-0011: Diseño de dominio (DDD) sobre un monolito por capas

- **Estado:** propuesta
- **Fecha:** 2026-12-22
- **Carpeta(s) afectadas:** 1-monolito

## Contexto
La v1 debe ser un monolito sencillo para llegar a la beta del 4 de enero de 2027, y después
migrar a monolito modular y microservicios.

## Decisión
Organizar el código por capas y diseñar el dominio con los contextos y agregados de
[ddd.md](../ddd.md). Cada archivo pertenece a un solo contexto. No se añaden patrones
tácticos (eventos de dominio, repositorios genéricos) mientras no hagan falta.

## Alternativas consideradas
- **Carpetas por contexto desde la v1:** es la etapa 2 (`2-modular/`); hacerlo ya quitaría
  la comparación entre arquitecturas.
- **Capas sin modelo de dominio:** más rápido al inicio, pero al migrar no habría límites.

## Consecuencias
- Migrar es agrupar archivos por contexto.
- Dentro del monolito los límites no se comprueban solos: el CI solo impide que `rutas/`
  use la base.
