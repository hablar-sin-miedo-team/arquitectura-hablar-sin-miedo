# ADR-0008: IA de texto por una sola integración

- **Estado:** propuesta
- **Fecha:** 2026-12-22
- **Origen:** documento de decisiones técnicas del Product Owner (ADR-08)

## Contexto
Coherencia, preguntas, práctica y recomendaciones necesitan un modelo de lenguaje (F12, F18, F19, F22).

## Decisión
- Groq como proveedor principal y Gemini de respaldo, detrás de `integraciones/ia_texto.py`.
- Documentos: `pypdf` para PDF y `python-docx` para Word.

## Alternativas consideradas
- **Llamar a cada proveedor desde cada servicio:** cambiarlo obligaría a tocar muchos archivos.

## Consecuencias
- El plan gratuito de Gemini usa el contenido para mejorar sus productos: hay que avisarlo.
