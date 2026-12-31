# 3-hexagonal

Tercera arquitectura de "Hablar sin miedo": **hexagonal** (puertos y adaptadores,
[ADR-0013](../docs/arquitectura/adr/0013-arquitectura-hexagonal.md)). Sigue siendo un solo
programa (Python 3.12 + FastAPI, que sirve la API en `/api` y la app React compilada) con los
módulos de [2-modular](../2-modular/README.md), y cada módulo separa sus reglas de la web, la
base de datos y los servicios externos.

```
3-hexagonal/
  backend/
    app/
      main.py           une cada puerto con su adaptador y crea la app
      compartido/       configuración, conexión a la base y salud
      modulos/
        practica/
          dominio/                reglas y errores, Python puro
          aplicacion/             casos de uso y puertos.py
          adaptadores/entrada/    rutas HTTP
          adaptadores/salida/     base de datos y almacenamiento
    pruebas/            pruebas con pytest
    requirements.txt
  frontend/             React + Vite + TypeScript + Tailwind
```

Los módulos son `identidad`, `practica`, `analisis` y `entrenamiento`. Cada uno tiene solo las
capas que necesita. Las reglas están en [AGENTS.md](AGENTS.md).

## Requisitos (Windows)
- [Python 3.12](https://www.python.org/downloads/) (marca "Add python.exe to PATH" al instalar)
- [Node.js 24 LTS](https://nodejs.org/) (trae `npm`)
- Git

Comprueba en PowerShell:
```powershell
py -3.12 --version
node --version
npm --version
```

## Docker y despliegue
`docker compose up` y Render usan todavía `1-monolito/`. Para correr esta carpeta, sigue los
pasos de abajo. De Docker solo se usa la base: `docker compose up -d db`.

## 1. Variables de entorno
Desde la raíz del repositorio:
```powershell
Copy-Item .env.example .env
```
Completa las claves en `.env` (pídelas a Joel por un canal privado). Para arrancar el
esqueleto no hace falta ninguna.

`.env` nunca se sube a GitHub. No pegues claves en el chat del grupo, en Jira ni en un PR.

| Variable | Para qué | Dónde se consigue |
|----------|----------|-------------------|
| `DATABASE_URL` | Base de datos | La local de Docker ya viene puesta; Supabase, ver abajo |
| `GROQ_API_KEY` | Voz a texto | [console.groq.com/keys](https://console.groq.com/keys), botón *Create API Key* |
| `GEMINI_API_KEY` | Texto y voz estándar | Google AI Studio |
| `HF_TOKEN` | Voz clonada | Hugging Face, en *Settings → Access Tokens* |

**Base de datos local:** con Docker Desktop abierto, `docker compose up -d db` desde la raíz crea
una base con todas las tablas. `.env.example` ya apunta a ella. Ver
[supabase/README.md](../supabase/README.md).

**Base de datos de Supabase:** en el proyecto de Supabase pulsa **Connect**, elige **Direct (Connection
string)**, marca **Session pooler** y copia la cadena. La conexión directa usa IPv6 y en
muchas redes falla. Cambia `[YOUR-DATABASE-PASSWORD]`, corchetes incluidos, por la
contraseña. Los símbolos se codifican (`@` es `%40`, `#` es `%23`).

## 2. Backend
```powershell
cd 3-hexagonal\backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
Si PowerShell no deja activar el entorno, ejecuta una vez:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

Correr las pruebas:
```powershell
pytest
```
Las pruebas de `pruebas/base/` usan la base local de Docker (`docker compose up -d db`). Si no
está levantada, o si `DATABASE_URL` no apunta a `localhost`, se saltan: así nunca escriben
datos de prueba en Supabase.

Arrancar el servidor:
```powershell
uvicorn app.main:app --reload
```
Abre http://localhost:8000/api/salud y debe responder `{"estado": "ok"}`.

## 3. Frontend
En otra terminal:
```powershell
cd 3-hexagonal\frontend
npm install
npm run dev
```
Abre http://localhost:5173. En desarrollo, Vite reenvía `/api` al backend (puerto 8000),
así que conviene tener los dos corriendo.

## 4. Todo junto (como en producción)
```powershell
cd 3-hexagonal\frontend
npm run build
cd ..\backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app
```
Abre http://localhost:8000: FastAPI sirve la app compilada (`frontend/dist`) y la API en
`/api`. Si cambias el frontend, vuelve a correr `npm run build`.
