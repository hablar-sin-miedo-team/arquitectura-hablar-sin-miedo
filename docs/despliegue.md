# Despliegue (HSM-31)

El monolito se publica en Render como un solo servicio por ambiente (FastAPI sirve la API y
la app React compilada). La base de datos y los archivos van en Supabase. Todo con planes
gratuitos.

## Ambientes
| Ambiente | Servicio en Render | Rama | Proyecto de Supabase | Para qué |
|----------|--------------------|------|----------------------|----------|
| dev | `hablar-sin-miedo` | `develop` | HSM Project | Lo que se va uniendo |
| prod | `hablar-sin-miedo-prod` | `main` | `hsm-prod` | La beta y la defensa |

Cada servicio usa las variables de **su propio** proyecto de Supabase.

## Una sola vez

### Supabase
En cada uno de los dos proyectos:

1. Crear un proyecto gratuito.
2. Copiar la cadena de conexión de la base (opción de conexión agrupada o "pooler"), la URL
   del proyecto y su clave secreta.
3. Crear un bucket **privado** llamado `audios` en Storage.

### Render
1. Entrar con GitHub y dar acceso al repositorio de la organización.
2. **New → Blueprint** y elegir este repositorio: Render lee `render.yaml`.
3. Escribir en el panel de cada servicio `DATABASE_URL`, `SUPABASE_URL`,
   `SUPABASE_SECRET_KEY`, `GROQ_API_KEY`, `GEMINI_API_KEY` y `HF_TOKEN`.
   Nunca se suben al repositorio.

## Qué se despliega
| Dato | Valor |
|------|-------|
| Rama | `develop` (dev) y `main` (prod) |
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

La tabla es del primer despliegue del ambiente dev.

**Pendiente:** `POST /api/consentimientos` guarda en la base, así que `DATABASE_URL` (la de
HSM Project en dev) debe estar puesta en Render antes de publicar ese cambio.
