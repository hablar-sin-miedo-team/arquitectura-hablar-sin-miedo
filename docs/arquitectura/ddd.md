# Diseño del dominio (DDD)

Diseño de la v1 (`1-monolito/`). Parte de la base de datos y la API planteadas por el
Product Owner. Es el diseño objetivo: las tablas y los archivos se crean con cada historia.

## Contextos delimitados

```mermaid
flowchart LR
    ID[Identidad y privacidad]
    CO[Contenido]
    PR[Práctica]
    AN[Análisis]
    EN[Entrenamiento]

    ID -- quién graba y qué aceptó --> PR
    CO -- texto del documento --> AN
    PR -- audio y datos del cuerpo --> AN
    AN -- informe y preguntas --> EN
    ID -- solo con cuenta --> EN
```

| Contexto | Responsabilidad | Historias |
|----------|-----------------|-----------|
| Identidad y privacidad | Invitados, cuentas, consentimiento, límite mensual y borrado | HSM-32, 33, 37, 40, 43, 44 |
| Contenido | Subir el documento y extraer su texto | HSM-8, 9 |
| Práctica | Grabar, guardar el audio y seguir el estado | HSM-10, 11, 39 |
| Análisis (núcleo) | Transcripción, velocidad, muletillas, tono, cuerpo, coherencia y nota | HSM-12, 13, 14, 16, 34, 35, 36, 38 |
| Entrenamiento | Preguntas, Modo Profesor, voz propia y medallas | HSM-15, 17, 18, 41 |

**Análisis** es el dominio núcleo: es lo que diferencia a la app. Los demás lo alimentan o
usan su resultado.

## Lenguaje común

| Término | Significado |
|---------|-------------|
| Grabación | Una exposición grabada (audio y datos del cuerpo, nunca video) |
| Etapa | Un análisis de una grabación, con su propio estado |
| Informe | Resultado de todas las etapas, con la nota |
| Puntaje | Número de 0 a 100 que entrega cada análisis (ADR-0010) |
| Nota | Combinación de los puntajes según sus pesos |
| Práctica | Sesión del Modo Profesor con preguntas y respuestas |
| Exposición | Tema que una cuenta practica, con un título. Agrupa sus intentos (RN-33) |
| Intento | Cada grabación de una misma exposición; desde el segundo se compara con el anterior |

## Agregados

| Agregado (raíz) | Contiene | Reglas que protege |
|-----------------|----------|--------------------|
| Invitado | Consentimientos | 1 sola grabación; se borra a las 24 horas |
| Usuario | Consentimientos, medallas | Correo único; 10 grabaciones al mes |
| Documento | Texto extraído | PDF o Word de hasta 10 MB; un solo dueño |
| Grabación | Etapas | Máximo 5 minutos; de un usuario o de un invitado, nunca de ambos; sin consentimiento no se crea |
| Informe | Preguntas, nota | La nota se calcula al final; una etapa fallida no detiene a las demás |
| Práctica | Turnos | Solo con cuenta |

Los agregados se referencian entre sí por identificador. Estados de una grabación:
`subiendo` → `procesando` → `listo` o `error`. Cada etapa puede reintentarse sola.

## Cómo se traduce a capas

El monolito se ordena por capas, con **un archivo por función**. Así, pasar a `2-modular/`
consiste en agrupar esos archivos por contexto.

| Contexto | `rutas/` | `servicios/` | `repositorios/` | `integraciones/` |
|----------|----------|--------------|-----------------|------------------|
| Identidad | `auth`, `consentimientos` | `invitados`, `consentimiento`, `cuentas`, `limites`, `borrado` | `usuarios`, `invitados` | |
| Contenido | `documentos` | `documentos` | `documentos` | |
| Práctica | `grabaciones`, `historial` | `grabaciones` | `grabaciones` | `almacenamiento` |
| Análisis | | `transcripcion`, `velocidad`, `muletillas`, `tono`, `cuerpo`, `coherencia`, `nota` | `informes` | `groq_whisper`, LLM |
| Entrenamiento | `practicas`, `medallas` | `preguntas`, `voz`, `medallas` | `practicas` | LLM, voz |

Notas:
- Cada agregado se guarda con el repositorio de su raíz: los consentimientos con
  `repositorios/invitados` (o `usuarios`) y las etapas con `repositorios/grabaciones`.
- El invitado no tiene ruta propia: se crea al aceptar el consentimiento
  (`POST /api/consentimientos`). `servicios/invitados` crea su cookie y lo reconoce.
- Un contexto usa a otro por sus `servicios/`, nunca por sus `repositorios/`. Por ejemplo,
  `servicios/grabaciones` pregunta a `servicios/consentimiento`. Así, en `2-modular/` esa
  llamada pasa a ser el `api.py` del otro módulo.
- `repositorios/conexion.py` no es de ningún contexto: en `2-modular/` va a `compartido/`.
- Acceso a la base con SQL y psycopg, sin ORM: las tablas se definen en
  `supabase/migrations/` (ADR-0011: sin patrones que no hagan falta).
