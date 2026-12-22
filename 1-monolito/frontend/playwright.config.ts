import { defineConfig } from '@playwright/test'

const baseURL = 'http://127.0.0.1:5183'

export default defineConfig({
  testDir: './pruebas',
  outputDir: 'node_modules/.cache/pruebas',
  use: { baseURL, channel: process.env.PLAYWRIGHT_CHANNEL },
  webServer: {
    command: 'npm run build && npm run preview -- --host 127.0.0.1 --port 5183 --strictPort',
    url: baseURL,
  },
})
