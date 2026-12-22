# Transcripción y muletillas (HSM-13, RISK-02)

## Decisión
- Whisper `large-v3-turbo` vía la API de Groq, en español y con la hora de cada palabra.
- Se envía como ayuda un texto de ejemplo con muletillas, porque Whisper tiende a borrarlas.

## Riesgo RISK-02: Whisper omite muletillas
**Estado: sin probar con audio real.** Falta la clave de Groq y las grabaciones.

Cómo hacer la prueba:
1. Grabar 3 audios de 1 minuto diciendo muletillas a propósito y contarlas a mano.
2. Transcribirlos con `servicios/transcripcion.py`, con y sin el texto de ejemplo.
3. Anotar aquí cuántas muletillas se conservaron en cada caso.

| Audio | Muletillas dichas | Con ejemplo | Sin ejemplo |
|-------|-------------------|-------------|-------------|
| 1 | pendiente | pendiente | pendiente |

Si se conservan menos del 70 %, avisar al equipo antes de HSM-35 (muletillas).
