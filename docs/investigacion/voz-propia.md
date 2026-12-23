# Audio corregido con la voz del usuario (HSM-15, F21, ADR-09)

Investigación del 2026-12-22. **Todavía no se probó ningún modelo**: falta medir parecido y tiempo.

## Modelos candidatos

| Modelo | Licencia | Español | Muestra de voz | Observación |
|--------|----------|---------|----------------|-------------|
| [Chatterbox Multilingual](https://huggingface.co/ResembleAI/chatterbox) | MIT | Sí, con ajuste latinoamericano | no indicada | Marca cada audio con una señal inaudible |
| [Qwen3-TTS Base 1.7B](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-Base) | Apache 2.0 | Sí | 3 s | No indica cuánta memoria de video necesita |
| [XTTS-v2](https://huggingface.co/coqui/XTTS-v2) | Coqui Public Model License | Sí | 6 s | Solo uso no comercial |

**Propuesta:** probar Chatterbox y Qwen3-TTS y descartar XTTS-v2, porque su licencia impediría
los planes de pago previstos a futuro.

## Dónde correrlo ([ZeroGPU](https://huggingface.co/docs/hub/en/spaces-zerogpu))
- Cuenta gratis: 5 minutos de GPU al día. PRO: 40.
- Una cuenta gratis puede alojar hasta 2 Spaces ZeroGPU si tiene el correo verificado y **más
  de 30 días de antigüedad**. Solo funcionan con Gradio.
- **Sin confirmar:** qué cuota se gasta al llamar un Space desde el backend. Si es la del token
  del servidor, todos los usuarios compartirían esos 5 minutos.
- Alternativa: la PC del Coordinador (GTX 1650). No se sabe si le alcanza la memoria.

## Plan B: voz estándar
[Gemini TTS](https://aistudio.google.com/docs/speech-generation) (`gemini-3.8-flash-tts`) habla
español y devuelve WAV de 24 kHz. Tiene plan gratuito, pero en ese plan
[Google usa el contenido para mejorar sus productos](https://aistudio.google.com/docs/pricing).
Se enviaría el texto corregido, no la voz; hay que avisarlo al usuario.
Groq no sirve para esto: no encontramos voces en español.

## Privacidad
La voz identifica a una persona. Propuesta para el Product Owner:
- Pedir un permiso aparte para clonar la voz (el aviso actual solo habla del análisis).
- No mandar voces de usuarios a Spaces públicos de terceros; en las pruebas usar solo la del equipo.
- Borrar la muestra y el audio generado junto con la práctica.

## Cómo probar
1. Con la misma muestra de 10 s y el mismo párrafo, generar con cada modelo.
2. Anotar segundos de espera y que 3 personas puntúen el parecido de 1 a 5.
3. Sigue el plan A si suena parecida y tarda menos de 30 s (ADR-09).
