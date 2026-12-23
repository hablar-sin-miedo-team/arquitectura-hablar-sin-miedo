# ADR-0009: Voz propia con plan B

- **Estado:** propuesta (se decide al cerrar el Sprint 3)
- **Fecha:** 2026-12-22
- **Origen:** documento de decisiones técnicas del Product Owner (ADR-09)

## Contexto
Se quiere que la persona escuche su discurso corregido con su voz (F21). Clonar necesita GPU. Ver la investigación en `docs/investigacion/voz-propia.md`.

## Decisión
- Plan A: modelo abierto de clonación en un Space de Hugging Face, si suena parecido y tarda menos de unos 30 segundos.
- Plan B: voz estándar leyendo el texto corregido.
- Solo con cuenta y con un permiso aparte para clonar.

## Alternativas consideradas
- **Servicio de pago:** fuera del presupuesto.

## Consecuencias
- Todavía no se probó ningún modelo.
- La función puede salir solo con voz estándar.
