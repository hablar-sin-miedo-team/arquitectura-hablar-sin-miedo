import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  worker: { format: 'es' },
  server: {
    // En desarrollo, las llamadas a /api van al backend de FastAPI.
    // Con docker compose, el backend está en http://backend:8000.
    proxy: { '/api': process.env.API_URL ?? 'http://127.0.0.1:8000' },
    // En Docker sobre Windows los cambios de archivos no llegan como aviso: se revisan cada poco.
    watch: process.env.VITE_SONDEO ? { usePolling: true, interval: 300 } : undefined,
  },
})
