# ADR-0003: Backend con FastAPI

- **Estado:** aceptada
- **Fecha:** 2026-12-22
- **Origen:** documento de decisiones técnicas del Product Owner (ADR-03)

## Contexto
Hace falta un backend que se pueda ordenar por capas, luego por módulos y luego en servicios, con librerías de audio e IA.

## Decisión
- FastAPI con Python 3.12.
- El análisis corre como tarea de fondo dentro del mismo programa, sin colas en la v1.

## Alternativas consideradas
- **Otro lenguaje o framework:** habría que llamar a Python aparte para el audio y la IA.

## Consecuencias
- Si el servicio se reinicia, una tarea de fondo a medias se pierde y hay que reintentarla.
