# ADR-0017: Puntaje del tono y de las señales de nervios

- **Estado:** propuesta
- **Fecha:** 2026-12-29
- **Carpeta(s) afectadas:** 1-monolito

## Contexto
El [ADR-0010](0010-pesos-de-la-nota.md) pide que cada análisis devuelva un `puntaje` de 0 a
100. El tono pesa el 10 % de la nota. `servicios/tono.py` ya mide la voz (ver
[tono y nervios](../../investigacion/tono-y-nervios.md)):
- el rango en semitonos, es decir, cuánto sube y baja;
- los saltos bruscos por minuto;
- el volumen;
- el temblor, con jitter y shimmer.

Falta decidir cómo pasar esas medidas a un puntaje y a un mensaje.

## Decisión

### 1. Categoría
Se revisa en este orden:

| Categoría | Cuándo | Mensaje |
|-----------|--------|---------|
| `sin_voz` | Menos de 5 s con voz | No detectamos voz suficiente para medir tu tono. |
| `nervioso` | Más de 10 saltos bruscos por minuto, temblor alto o rango de más de 12 semitonos | Se notan señales de nervios en tu voz. Respira hondo y habla con calma. |
| `monotono` | Rango de menos de 4 semitonos | Tu voz sonó un poco plana. Sube y baja el tono para remarcar las ideas importantes. |
| `estable` | Lo demás | Tu voz sonó segura y con buena entonación. |

El temblor es alto con jitter de más de 2 % o shimmer de más de 15 %.

### 2. Puntaje
- **Base, según el rango:**
  - de 4 a 12 semitonos: 100;
  - más de 12 (voz agitada): 70;
  - menos de 4 (voz monótona): 60.
- **Descuentos:**
  - saltos bruscos: 5 puntos con más de 5 por minuto, o 10 con más de 10;
  - temblor alto: 10 puntos.
- El puntaje nunca baja de 0.
- Con `sin_voz` no hay puntaje: el peso del tono se reparte entre los demás análisis (ADR-0010).

### 3. Consejos
Además del mensaje, el resultado trae consejos sueltos según lo que se midió: voz muy baja
(menos de -35 dB), voz quebrada, voz temblorosa y tono que cambia demasiado.

## Alternativas consideradas
- **Usar los umbrales clínicos del temblor** (jitter de 1,04 % y shimmer de 3,81 %): son para
  una vocal sostenida. Al hablar casi todo el mundo los supera; una voz sintética dio 1,39 % y
  10,7 %.
- **Comparar la altura con un promedio de hombres y mujeres:** castiga voces que son graves o
  agudas por naturaleza. Medimos el movimiento respecto a la voz de cada persona.
- **Puntuar el volumen:** depende del micrófono y de la ganancia automática del navegador. Solo
  da un consejo.

## Consecuencias
- Los umbrales son **una primera propuesta, sin fuente que los respalde para este caso**. Hay
  que ajustarlos con grabaciones reales del equipo, como los mínimos del
  [ADR-0016](0016-habla-minima.md). Son constantes al inicio de `servicios/tono.py`.
- Necesita el visto bueno del Product Owner antes de aceptarse.
- "Nervioso" es una señal, no un diagnóstico: el mensaje sugiere qué hacer y no juzga a la
  persona.
