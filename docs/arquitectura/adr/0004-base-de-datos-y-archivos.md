# ADR-0004: PostgreSQL y archivos en Supabase

- **Estado:** aceptada
- **Fecha:** 2026-12-22
- **Origen:** documento de decisiones técnicas del Product Owner (ADR-04)

## Contexto
Se guardan datos de usuarios y grabaciones, y el disco de Render no es permanente.

## Decisión
- Una sola base PostgreSQL en Supabase.
- Audios y documentos en Storage; en la base solo va su ubicación.
- El video no se sube.

## Alternativas consideradas
- **Archivos dentro de la base:** la vuelve lenta y pesada.
- **Disco del servidor:** se pierde al reiniciar.

## Consecuencias
- El plan gratuito no incluye respaldos automáticos y pausa el proyecto tras una semana sin uso.
