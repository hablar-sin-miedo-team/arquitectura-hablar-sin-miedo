# Transcripción y muletillas (HSM-13, RISK-02)

## Decisión
- Whisper `large-v3-turbo` vía la API de Groq, en español y con la hora de cada palabra.
- Se envía como ayuda un texto de ejemplo con muletillas, porque Whisper tiende a borrarlas.

## Riesgo RISK-02: Whisper omite muletillas
**Estado: probado con audio real (2026-12-22). Con el texto de ejemplo, las muletillas se conservan.**

Prueba: 3 audios de unos 60 segundos en `.m4a`, de una sola persona, leyendo un guion.
"Dichas" son las del guion en la parte que alcanzó a grabarse; no se contaron de oído.
Se contaron "eh", "este", "o sea" y "mmm".

| Audio | Muletillas dichas | Con ejemplo | Sin ejemplo |
|-------|-------------------|-------------|-------------|
| 1 | 10 | 12 | 2 |
| 2 | 10 | 9 | 2 |
| 3 | 10 | 10 | 2 |
| Total | 30 | 31 | 6 |

## Conclusiones para HSM-35
- El texto de ejemplo es necesario: sin él solo sobrevivió "o sea".
- El total es útil, el tipo no: "mmm" a veces sale como "eh" y "este" como "ah".
  Conviene contar también "ah" (apareció 3 veces) y mostrar sobre todo el total.
- El texto de ejemplo no inventó muletillas: un audio 4 leído sin ellas dio 0 en 3 intentos
  con ejemplo y 0 sin ejemplo. Lo que el audio 1 tuvo de más probablemente se dijo al grabar.
- En el audio 3 se detectaron las 2 pausas largas hechas a propósito (más de 3 s).
