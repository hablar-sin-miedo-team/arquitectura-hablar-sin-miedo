import { expect, test } from '@playwright/test'

test.use({
  permissions: ['camera', 'microphone'],
  launchOptions: { args: ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream'] },
})

test('envía solo audio y consulta el informe de la exposición', async ({ page }) => {
  await page.route('**/api/consentimientos/actual', route => route.fulfill({ json: { aceptado: true } }))
  await page.route('**/api/grabaciones', route => route.fulfill({
    status: 202, json: { id: 'prueba-1', estado: 'procesando' },
  }))
  await page.route('**/api/grabaciones/prueba-1', route => route.fulfill({
    json: { id: 'prueba-1', estado: 'listo', informe: { nota_general: 82, recomendaciones: ['Haz pausas breves.'] } },
  }))
  await page.goto('/')
  await page.getByRole('button', { name: 'Iniciar grabación' }).click()
  await expect(page.getByRole('status')).toHaveText('Grabando')
  await expect(page.getByRole('timer')).toHaveText(/00:0[1-9] \/ 05:00/)
  await page.getByRole('button', { name: 'Finalizar' }).click()
  const enviar = page.getByRole('button', { name: 'Enviar audio para analizar' })
  await expect(enviar).toBeEnabled()
  const solicitud = page.waitForRequest(request => request.url().endsWith('/api/grabaciones') && request.method() === 'POST')
  await enviar.click()
  const request = await solicitud
  const cuerpo = request.postDataBuffer()?.toString('latin1') ?? ''
  expect(request.headers()['content-type']).toContain('multipart/form-data')
  expect(cuerpo).toContain('name="audio"')
  expect(cuerpo).toContain('name="duracion_segundos"')
  expect(cuerpo).not.toContain('video/webm')
  await expect(page.getByText('Nota general: 82')).toBeVisible()
  await expect(page.getByText('Haz pausas breves.')).toBeVisible()
})

test('permite reintentar la consulta sin reenviar el audio', async ({ page }) => {
  await page.route('**/api/consentimientos/actual', route => route.fulfill({ json: { aceptado: true } }))
  let envios = 0
  let consultas = 0
  await page.route('**/api/grabaciones', route => {
    envios++
    return route.fulfill({ status: 202, json: { id: 'prueba-2', estado: 'procesando' } })
  })
  await page.route('**/api/grabaciones/prueba-2', route => {
    consultas++
    return consultas === 1 ? route.fulfill({ status: 503, json: { detail: 'Temporal' } })
      : route.fulfill({ json: { id: 'prueba-2', estado: 'listo' } })
  })
  await page.goto('/')
  await page.getByRole('button', { name: 'Iniciar grabación' }).click()
  await expect(page.getByRole('status')).toHaveText('Grabando')
  await expect(page.getByRole('timer')).toHaveText(/00:0[1-9] \/ 05:00/)
  await page.getByRole('button', { name: 'Finalizar' }).click()
  await page.getByRole('button', { name: 'Enviar audio para analizar' }).click()
  await page.getByRole('button', { name: 'Reintentar consulta' }).click()
  await expect(page.getByText('Análisis finalizado.')).toBeVisible()
  expect(envios).toBe(1)
  expect(consultas).toBe(2)
})
