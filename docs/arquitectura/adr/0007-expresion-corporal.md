# ADR-0007: Expresión corporal en el navegador

- **Estado:** propuesta (se prueba en el Sprint 2)
- **Fecha:** 2026-12-22
- **Origen:** documento de decisiones técnicas del Product Owner (ADR-07)

## Contexto
Hay que evaluar la expresión corporal sin subir el video (F11, F17).

## Decisión
- Plan A: YOLO pose nano en el navegador con ONNX Runtime Web.
- Plan B: MediaPipe Pose, si YOLO no corre fluido en un celular normal.

## Alternativas consideradas
- **Analizar en el servidor:** obliga a subir el video y a pagar capacidad.

## Consecuencias
- El video no sale del dispositivo.
- La velocidad depende del equipo de quien usa la app.
