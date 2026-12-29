# ADR-0006: Análisis de voz propio en Python

- **Estado:** propuesta
- **Fecha:** 2026-12-22
- **Origen:** documento de decisiones técnicas del Product Owner (ADR-06)

## Contexto
Hay que medir velocidad, pausas, muletillas, tono y nervios (F14 a F16).

## Decisión
- Velocidad, pausas y muletillas: cálculo propio con las horas de cada palabra.
- Tono y nervios: Parselmouth (Praat) para medir la voz, y PyAV para abrir el audio del
  navegador (webm con Opus). Sin librosa: ver
  [tono y nervios](../../investigacion/tono-y-nervios.md).

## Alternativas consideradas
- **Pedirlo a un modelo de IA:** gasta cuota y el resultado cambia entre llamadas.

## Consecuencias
- Son reglas que se prueban sin red.
- El análisis de tono de 5 minutos tarda 1,8 s con un pico de 216 MB, así que cabe en los
  512 MB de Render. librosa sumaba 237 MB y tardaba 84 s la primera vez (HSM-36).
- El puntaje del tono está en el [ADR-0017](0017-puntaje-del-tono.md).
