# ADR-0005: Voz a texto con Whisper en Groq

- **Estado:** propuesta
- **Fecha:** 2026-12-22
- **Origen:** documento de decisiones técnicas del Product Owner (ADR-05)

## Contexto
El análisis necesita el texto y la hora de cada palabra (F13). Ya está implementado y probado (HSM-13).

## Decisión
- Whisper large-v3-turbo por la API de Groq, en español y con la hora de cada palabra.

## Alternativas consideradas
- **faster-whisper propio:** queda como plan B; exige más memoria de la que da el plan gratuito.

## Consecuencias
- Cada audio puede pesar hasta 25 MB.
- El audio sale a un tercero: el aviso de consentimiento debe decirlo.
