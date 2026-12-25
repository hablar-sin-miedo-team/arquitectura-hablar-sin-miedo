# Despliegue (HSM-31)

El monolito se publica como **un solo servicio** en Render (FastAPI sirve la API y la app
React compilada). La base de datos y los archivos van en Supabase. Todo con planes gratuitos.

## Una sola vez

### Supabase
1. Crear un proyecto gratuito.
2. Copiar la cadena de conexión de la base (opción de conexión agrupada o "pooler").
3. Crear un bucket **privado** llamado `audios` en Storage.

### Render
1. Entrar con GitHub y dar acceso al repositorio de la organización.
2. **New → Blueprint** y elegir este repositorio: Render lee `render.yaml`.
3. Escribir en el panel `DATABASE_URL`, `GROQ_API_KEY`, `GEMINI_API_KEY` y `HF_TOKEN`.
   Nunca se suben al repositorio.

## Qué se despliega
| Dato | Valor |
|------|-------|
| Rama | `develop` |
| Cuándo | Al hacer merge, solo si el CI está en verde |
| Commit publicado | Panel de Render → Events |
| Comprobación | `https://<servicio>.onrender.com/api/salud` responde `{"estado": "ok"}` |

## Limitaciones del plan gratuito
- El servicio se duerme tras un rato sin visitas y la primera petición tarda cerca de un
  minuto. Antes de la exposición hay que abrir la app para despertarla.
- El disco no es permanente: los audios se guardan en Supabase, no en el servidor.

## Publicado
| Dato | Valor |
|------|-------|
| Dirección | https://hablar-sin-miedo.onrender.com |
| Primer despliegue | 22 de diciembre de 2026, rama `develop`, commit `ba316a7` |
| Comprobado | La página carga y `/api/salud` responde `{"estado":"ok"}` |
| Claves cargadas | `DATABASE_URL` y `GROQ_API_KEY`; las otras dos están vacías |

**Pendiente:** aceptar el aviso falla porque falta `POST /api/consentimientos` (HSM-32).
