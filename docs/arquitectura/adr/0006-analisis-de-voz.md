# ADR-0006: Análisis de voz propio en Python

- **Estado:** propuesta
- **Fecha:** 2026-12-22
- **Origen:** documento de decisiones técnicas del Product Owner (ADR-06)

## Contexto
Hay que medir velocidad, pausas, muletillas, tono y nervios (F14 a F16).

## Decisión
- Velocidad, pausas y muletillas: cálculo propio con las horas de cada palabra.
- Tono y nervios: Parselmouth y librosa.

## Alternativas consideradas
- **Pedirlo a un modelo de IA:** gasta cuota y el resultado cambia entre llamadas.

## Consecuencias
- Son reglas que se prueban sin red.
- Hay que comprobar que el análisis de tono quepa en 512 MB.
