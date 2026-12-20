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

## 1. Variables de entorno
Desde la raíz del repositorio:
```powershell
Copy-Item .env.example .env
```
Completa las claves en `.env` (pídelas a Joel por un canal privado). Para arrancar el
esqueleto no hace falta ninguna.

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
