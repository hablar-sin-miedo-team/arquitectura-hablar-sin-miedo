# ADR-0010: Pesos de la nota general

- **Estado:** aceptada
- **Fecha:** 2026-12-20
- **Decidido por:** Jostin (Product Owner)
- **Carpeta(s) afectadas:** 1-monolito

> **Nota sobre el número:** se numera 0010 para coincidir con la referencia "ADR-10" de
> Jira (HSM-38). Los números 0003 a 0009 corresponden a decisiones técnicas que se subirán
> después.

## Contexto
- Después de cada práctica la app muestra una **nota general** que resume varios análisis:
  la voz, el cuerpo y, si el usuario subió un documento, el contenido.
- Cada análisis lo hace una persona distinta del equipo, así que hace falta un contrato
  común para que la nota los pueda combinar sin depender de cómo funciona cada uno por dentro.
- El documento es opcional: quien no lo sube no debe sacar menos nota por eso.
- La app busca quitar los nervios al hablar en público, así que la forma de mostrar la nota
  también tiene que animar.
- Esta decisión se necesita antes de empezar el Sprint 2 (tarea HSM-38).

## Decisión

### 1. Contrato: cada análisis devuelve su "puntaje"
Cada análisis devuelve su propio `puntaje`, un número **entero de 0 a 100**. El servicio de
la nota (`servicios/nota.py`, HSM-38) solo combina esos puntajes con los pesos; **no recalcula
nada** de los análisis.

| Análisis | Tarea | Responsable |
|----------|-------|-------------|
| Velocidad y pausas | HSM-34 | Jostin |
| Muletillas | HSM-35 | Erick |
| Tono y nervios | HSM-36 | Esteban |
| Expresión corporal | HSM-12 | Erick |
| Coherencia con el documento | HSM-16 | Esteban (solo si subió documento) |

### 2. Pesos

**Con documento:**

| Grupo | Peso | Análisis | Peso |
|-------|------|----------|------|
| Voz | 40 % | Velocidad y pausas | 15 % |
| | | Muletillas | 15 % |
| | | Tono y nervios | 10 % |
| Cuerpo | 30 % | Expresión corporal | 30 % |
| Contenido | 30 % | Coherencia con el documento | 30 % |

**Sin documento:** Voz 57 % y Cuerpo 43 %. El peso del contenido se reparte en la misma
proporción entre los demás, para no castigar a quien no sube documento.

Dentro de Voz la proporción es siempre la misma: velocidad y pausas 37,5 %, muletillas
37,5 %, tono y nervios 25 %.

**Regla general:**
- Si falta cualquier análisis (por ejemplo, no hay documento o falló uno), su peso se reparte
  entre los que sí existen, en proporción a sus pesos. Es decir:
  `nota = Σ (puntaje × peso) / Σ (pesos de los análisis que sí existen)`.
- Si no hay ningún análisis, no hay nota.
- La nota final se redondea a un número entero.

El caso "sin documento" es solo una aplicación de esta regla: 40/70 ≈ 57 % y 30/70 ≈ 43 %.

### 3. Puntaje de velocidad y pausas (HSM-34, versión 2)

**Velocidad** (palabras por minuto, ppm):

| Velocidad | Puntaje |
|-----------|---------|
| Ideal (100–150 ppm) | 100 |
| Algo rápido (151–170 ppm) o lento (menos de 100 ppm) | 70 |
| Muy rápido (más de 170 ppm) | 40 |
| Sin datos (categoría `sin_datos`, no hay palabras) | todo el análisis de velocidad y pausas queda sin puntaje |

**Pausas:** empieza en 100; −5 por cada pausa larga y −10 por cada pausa muy larga; mínimo 0.

**Puntaje de velocidad y pausas** = promedio simple de los dos.

Si la velocidad es `sin_datos`, el análisis completo de velocidad y pausas no tiene puntaje
(tampoco se calculan las pausas, porque sin palabras no tiene sentido medirlas) y su peso se
reparte entre los demás según la regla general.

### 4. Niveles para mostrar la nota
Los colores son los del sistema de diseño en Figma (HSM-28).

| Nota | Mensaje | Color |
|------|---------|-------|
| 90–100 | ¡Excelente! | verde |
| 75–89 | Muy bien | verde claro |
| 60–74 | Bien, vas mejorando | ámbar |
| 40–59 | Por mejorar | naranja |
| 0–39 | Sigue practicando | coral |

Nunca se usa "reprobado" ni el color rojo: la app busca quitar los nervios y los mensajes
siempre animan.

### Justificación
- **La voz pesa más (40 %)** porque es el centro de la app y donde más se notan los nervios;
  por eso tiene 3 análisis.
- **El cuerpo pesa 30 %** porque el ingeniero pidió evaluar la expresión corporal.
- **El contenido (30 %) es opcional:** solo cuenta si el usuario sube un documento.

## Alternativas consideradas
- **Pesos iguales (33/33/33):** es simple, pero castiga a quien no sube documento y le da a
  la voz el mismo peso que a los demás aunque es el centro de la app.
- **Nota sin contenido:** evita el caso opcional, pero se pierde la función de coherencia
  con el documento.
- **Puntaje continuo para la velocidad:** sería más preciso, pero es más difícil de explicar
  al usuario que tres franjas claras.

## Consecuencias
- Cada responsable debe exponer `puntaje` (entero de 0 a 100) en su análisis.
- La nota no depende de cómo se calcula cada análisis por dentro: si uno cambia su forma de
  calcular, la nota no se toca.
- Si un análisis falla, la práctica igual tiene nota con los análisis que sí existen.
- Cambiar los pesos es una decisión del Product Owner y se registra en un ADR nuevo.
