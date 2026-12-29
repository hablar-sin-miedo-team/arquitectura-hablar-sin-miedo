# Frontend del monolito

## Desarrollo local

Desde esta carpeta, ejecutar `npm ci` y `npm run dev`. El servidor de Vite utiliza `http://localhost:5173` y reenvía `/api` al backend en `http://127.0.0.1:8000`. El backend debe estar iniciado para confirmar el consentimiento.

Para comprobar los cambios, ejecutar `npm run lint`, `npm run build` y `npm run test:e2e`. Playwright requiere instalar Chromium con `npx playwright install chromium`.

## API que usa la pantalla (HSM-10)

| Método y ruta | Para qué |
|---|---|
| `GET /api/consentimientos/actual` | Saber si el invitado ya aceptó, para no repetir el aviso |
| `POST /api/consentimientos` | Guardar la aceptación; responde con la cookie `invitado` |
| `POST /api/grabaciones` | Enviar **solo el audio** y `duracion_segundos`; responde 202 |
| `GET /api/grabaciones/{id}` | Consultar cada 2 segundos hasta `listo` o `error` |

Estas rutas necesitan `DATABASE_URL` en el `.env` (ver `supabase/README.md`). Sin base responden 503.
El análisis de voz necesita además `GROQ_API_KEY`. La cookie es `Secure`: probar en `localhost` o con HTTPS.

Las pruebas de Playwright simulan estas rutas; no sustituyen una prueba con el backend real ni con un celular.
