# Plan: arquitectura modular y hexagonal (HSM-47 y HSM-48)

**Estado:** propuesta para revisión del equipo. **Fecha límite:** 4 de enero de 2027.
Cambia el orden del [ADR-0002](adr/0002-carpeta-por-arquitectura.md), que dejaba las
migraciones para después de la beta.

## Enfoque

| Opción | A favor | En contra |
|--------|---------|-----------|
| **A. Dos carpetas: modular y luego hexagonal** (recomendada) | Se pueden comparar en la defensa | Dos migraciones |
| B. Una sola carpeta modular con puertos | La mitad de trabajo | No queda evidencia de la modular |

Carpetas propuestas: `1-monolito/`, `2-modular/`, `3-hexagonal/`, `4-microservicios/`.
Se migra **pronto**, con poco código, y las funciones nuevas se escriben solo en
`3-hexagonal/`. La beta del 4 de enero saldría de esa carpeta (el ADR-0002 dice que sale del
monolito: hay que cambiarlo). El frontend se copia igual:
estas arquitecturas cambian el backend.

## Módulos (del diseño DDD, HSM-21)
`identidad`, `contenido`, `practica`, `analisis`, `entrenamiento`.

| Archivo de hoy | Módulo |
|----------------|--------|
| `velocidad.py`, `transcripcion.py`, `groq_whisper.py` | `analisis` |
| `voz.py` | `entrenamiento` |
| `config.py`, `salud.py` | `compartido` |

Un módulo se crea cuando tiene código; no se hacen carpetas vacías.

## 2-modular
```
backend/app/
  main.py
  compartido/            config, salud
  modulos/analisis/
    api.py               lo único que otros módulos pueden importar
    rutas.py
    servicios/
    repositorios.py
    integraciones/
```
**Regla:** un módulo solo importa `api.py` de otro, nunca sus archivos internos.

## 3-hexagonal
```
backend/app/
  main.py                une cada puerto con su adaptador
  compartido/
  modulos/analisis/
    dominio/             velocidad, nota: Python puro
    aplicacion/          casos de uso y puertos.py
    adaptadores/
      entrada/           rutas HTTP
      salida/            Groq, base de datos
```
**Regla:** `dominio/` y `aplicacion/` no importan FastAPI, la base ni clientes de IA.

Ejemplo: `aplicacion/puertos.py` declara `Transcriptor`; `adaptadores/salida/groq.py` lo
cumple; las pruebas usan un transcriptor falso, sin internet.

## Qué se rompe al copiar y mover
- **Regla de capas del CI:** busca en `app/rutas`. Si esa carpeta ya no existe, el paso sale
  en verde sin revisar nada. Cada carpeta necesita su propia regla, probada con un import
  prohibido.
- **`config.py`:** halla el `.env` contando carpetas (`parents[3]`). Al pasarlo a
  `compartido/` debe ser `parents[4]`; si no, las claves quedan vacías sin avisar.
- **`README.md` y `AGENTS.md`:** cada carpeta nueva necesita los suyos (ADR-0002). La copia
  trae los del monolito: se reescriben en el PR siguiente.
- **Documentos con la numeración vieja:** `README.md`, `CONTRIBUTING.md`, el índice y el
  modelo de ramas de `docs/arquitectura/`, la plantilla de ADR y el ADR-0011 (PR 11).

## Pasos y fechas

| Fecha | Paso | Listo cuando |
|-------|------|--------------|
| 23-27 dic | Aprobar y fusionar los PR abiertos; no crear carpetas nuevas de código | `develop` al día |
| 28 dic | Copiar `1-monolito/` a `2-modular/` y ampliar el CI | CI verde en las dos |
| 29 dic | Mover el código a módulos y probar la regla | Pruebas iguales y en verde |
| 30 dic | Copiar a `3-hexagonal/` y separar dominio, puertos y adaptadores | Pruebas verdes |
| 31 dic | ADR de cada arquitectura, ADR que actualiza el 0002 y diagramas | Aprobados |
| 1-3 ene | Funciones de la beta en `3-hexagonal/` | Recorrido completo probado |
| 4 ene | Beta | Publicada desde `3-hexagonal/` (ver condición) |

Cada paso es un PR. Los que **copian** una carpeta superan las 400 líneas: se propone esa
excepción, con el PR de copia sin ningún otro cambio.

**Condición:** si el 30 de diciembre `3-hexagonal/` no está en verde, la beta sale de
`2-modular/`: sus funciones se escriben allí y la hexagonal se termina después del 4 de enero.

## Riesgos
- Hay 3 días (1 al 3 de enero) para funciones, en feriado. **Plan B:** recortar la beta a
  grabar, transcribir y medir velocidad.
- Del 28 al 30 de diciembre `3-hexagonal/` aún no existe: no se empiezan funciones de
  backend esos días.
- Cada paso necesita 1 aprobación; una revisión que tarde un día mueve todo lo que sigue.
- El CI y `render.yaml` (PR 13) apuntan a `1-monolito/`: hay que cambiarlos en los pasos de copia y
  antes de publicar.
- Los PR que sigan abiertos el 28 dic habrá que rehacerlos sobre la carpeta nueva. El PR 9
  (pantalla de grabación) tiene conflictos y cambios pedidos.

## Por decidir
1. ¿Se aprueba la opción A y este orden? (todo el equipo)
2. ¿Qué funciones entran en la beta? (Jostin)
3. ¿Quién programa cada función en `3-hexagonal/`? (Scrum Master con el equipo)
