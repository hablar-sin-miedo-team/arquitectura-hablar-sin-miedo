# 1-monolito

Primera arquitectura de "Hablar sin miedo": un **monolito por capas**. El backend
(Python 3.12 + FastAPI) sirve la API en `/api` y también la app React ya compilada,
así que en producción es un solo programa.

```
1-monolito/
  backend/
    app/
      main.py           crea la app, monta /api y sirve frontend/dist
      config.py         lee variables de entorno (.env de la raíz)
      rutas/            recibe peticiones (nunca toca la base)
      servicios/        lógica de la app
      repositorios/     acceso a la base de datos
      modelos/          tablas y esquemas
      integraciones/    llamadas a Groq, Gemini, Hugging Face
    pruebas/            pruebas con pytest
    requirements.txt
  frontend/             React + Vite + TypeScript + Tailwind
```

Reglas de capas: ver [AGENTS.md](AGENTS.md) y [CONTRIBUTING.md](../CONTRIBUTING.md).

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

## Todo con un comando (Docker)
Si solo quieres usar la app, no hace falta instalar Python ni Node: basta Docker Desktop.
Desde la raíz del repositorio, con Docker Desktop abierto:
```powershell
docker compose up
```
Levanta la base, el backend y el frontend. Abre http://localhost:5173. La primera vez tarda
unos minutos porque descarga las imágenes e instala las dependencias.

- Las claves se leen del `.env` de la raíz (paso 1). La base es siempre la local de Docker.
- Al guardar un cambio en el código, el backend se reinicia y la página se actualiza sola.
- `Ctrl + C` lo detiene. `docker compose down` lo apaga y conserva los datos; `down -v` los borra.
- Si cambias `requirements.txt`, vuelve a construir el backend: `docker compose up --build`.

Para correr las pruebas o el linter, sigue instalando el backend y el frontend como abajo.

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
cd 1-monolito\backend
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
cd 1-monolito\frontend
npm install
npm run dev
```
Abre http://localhost:5173. En desarrollo, Vite reenvía `/api` al backend (puerto 8000),
así que conviene tener los dos corriendo.

## 4. Todo junto (como en producción)
```powershell
cd 1-monolito\frontend
npm run build
cd ..\backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app
```
Abre http://localhost:8000: FastAPI sirve la app compilada (`frontend/dist`) y la API en
`/api`. Si cambias el frontend, vuelve a correr `npm run build`.
