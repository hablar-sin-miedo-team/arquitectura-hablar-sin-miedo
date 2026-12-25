# Velocidad al hablar y pausas (HSM-34, versión 2)

Rangos que usa `1-monolito/backend/app/servicios/velocidad.py`. Son constantes al inicio
del archivo, así que se pueden ajustar sin tocar la lógica.

## Rangos elegidos (decisión del Product Owner)

### Velocidad (palabras por minuto, ppm)

| Categoría     | Rango          | Mensaje para el usuario                                            |
|---------------|----------------|--------------------------------------------------------------------|
| `lento`       | menos de 100   | Puedes darle un poco más de ritmo a tu exposición.                 |
| `ideal`       | 100 a 150      | ¡Buen ritmo! Tu público te puede seguir sin problema.              |
| `algo_rapido` | 151 a 170      | Vas un poco rápido; baja un poco la velocidad.                     |
| `muy_rapido`  | más de 170     | Hablas muy rápido, quizás por los nervios. Respira y haz pausas.   |

- ppm = palabras / duración × 60, redondeado a 1 decimal. La duración va desde el inicio
  de la primera palabra hasta el fin de la última.
- Los límites son "hasta 150" e "hasta 170": un valor como 150.4 ya cuenta como `algo_rapido`.
- Si no hay palabras con texto, la categoría es `sin_datos`.

### Pausas (silencio entre el fin de una palabra y el inicio de la siguiente)

| Tipo        | Duración                 |
|-------------|--------------------------|
| (no cuenta) | menos de 0.5 s           |
| `normal`    | 0.5 a 2 s                |
| `larga`     | más de 2 s y hasta 3 s   |
| `muy_larga` | más de 3 s               |

## Puntaje

El análisis devuelve `puntaje`, un entero de 0 a 100, para la nota general. Las reglas están en el
[ADR-0010](../arquitectura/adr/0010-pesos-de-la-nota.md). El medio punto sube: 97.5 da 98.
Con la categoría `sin_datos` no hay puntaje.

## Fuentes

- **Velocidad promedio del habla en español:** unas 130 ppm (Omni Calculator, calculadora
  de palabras por minuto).
- **Ritmo normal de adultos:** 120 a 150 ppm; un discurso suele ir algo por debajo de 120
  (Macmillan, *A Speaker's Guide*, capítulo "Adjust Your Speaking Rate").
- **Hablar en público:** conviene algo más lento, unas 100 a 120 ppm (Teleprompter.com,
  "Why Your Pace of Speech Matters").
- **Presentadores nerviosos:** 180 a 200 ppm o más (VocalImage).
- **Clasificación de pausas:** normal 300–1350 ms, larga 1350–2200 ms, muy larga
  2200–2800 ms, extremadamente larga desde 2800 ms (artículo de la Universidad Masaryk sobre
  pausas en el habla).

## Por qué estos límites

- **Velocidad:** el rango `ideal` (100–150) cubre desde el ritmo recomendado para hablar en
  público hasta el ritmo normal de un adulto. Por encima de 170 nos acercamos al ritmo de un
  presentador nervioso.
- **Pausas:** redondeamos los límites del artículo de Masaryk a 2 s y 3 s. En una exposición,
  las pausas de 1 a 2 s dan énfasis y ayudan al público, así que no deben castigarse como
  "largas". Por la misma razón, los silencios de menos de 0.5 s no cuentan: son la respiración
  y el ritmo natural entre palabras.

## Limitaciones

- La hora de cada palabra que devuelve Whisper (vía Groq) es **aproximada**: los bordes de
  palabra pueden moverse algunas décimas y a veces se solapan. El código ordena las palabras,
  ignora las de solo puntuación y no cuenta pausas negativas, pero los rangos **hay que
  validarlos con una grabación real** cuando exista la transcripción (HSM-13).
