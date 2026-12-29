import { expect, test } from '@playwright/test'

const ruta = '**/api/consentimientos'

test.beforeEach(async ({ page }) => {
  await page.route('**/api/consentimientos/actual', r => r.fulfill({ json: { aceptado: false } }))
})

test('no repite el aviso a quien ya aceptó', async ({ page }) => {
  await page.route('**/api/consentimientos/actual', r => r.fulfill({ json: { aceptado: true, version: '1.0' } }))
  await page.goto('/')
  await expect(page.getByRole('button', { name: 'Iniciar grabación' })).toBeVisible()
  await expect(page.getByRole('checkbox')).toHaveCount(0)
})

test('muestra el mensaje de error que manda la API', async ({ page }) => {
  await page.route(ruta, r => r.fulfill({ status: 429, json: { detail: 'Demasiados invitados. Inténtalo más tarde.' } }))
  await page.goto('/')
  await page.getByRole('checkbox').check()
  await page.getByRole('button').click()
  await expect(page.getByRole('alert')).toHaveText('Demasiados invitados. Inténtalo más tarde.')
})

test('requiere aceptación explícita y permite desmarcarla con el teclado', async ({ page }) => {
  await page.route(ruta, () => { throw new Error('Envío sin consentimiento') })
  await page.goto('/')
  const boton = page.getByRole('button', { name: 'Aceptar y continuar' })
  await expect(boton).toBeDisabled()
  await page.keyboard.press('Tab')
  await expect(page.getByRole('checkbox')).toBeFocused()
  await page.keyboard.press('Space')
  await expect(boton).toBeEnabled()
  await page.keyboard.press('Space')
  await expect(boton).toBeDisabled()
  await page.evaluate(() => document.forms[0].requestSubmit())
  await expect(page.getByRole('checkbox')).not.toBeChecked()
})

test('envía una sola aceptación y espera la respuesta antes de avanzar', async ({ page }) => {
  const espera = Promise.withResolvers<void>()
  const envios: string[] = []
  page.on('request', req => { if (req.method() === 'POST') envios.push(req.url()) })
  await page.route(ruta, r => espera.promise.then(() => r.fulfill({ json: { aceptado: true } })))
  await page.goto('/')
  await page.getByRole('checkbox').check()
  const peticion = page.waitForRequest(ruta)
  await page.getByRole('button').click()
  const solicitud = await peticion
  expect(solicitud.method()).toBe('POST')
  expect(solicitud.postDataJSON()).toEqual({ voz: true, camara: true })
  await expect(page.getByRole('button', { name: 'Guardando…' })).toBeDisabled()
  await page.evaluate(() => document.forms[0].requestSubmit())
  espera.resolve()
  await expect(page.getByRole('button', { name: 'Iniciar grabación' })).toBeVisible()
  expect(envios).toHaveLength(1)
})

test('en móvil permite reintentar y rechaza respuestas sin confirmación', async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 640 })
  const respuestas = [{ status: 503 }, { json: { aceptado: false } }, { json: { aceptado: true } }]
  await page.route(ruta, r => r.fulfill(respuestas.shift()))
  await page.goto('/')
  await page.getByRole('checkbox').check()
  for (let i = 0; i < 2; i++) {
    await page.getByRole('button').click()
    await expect(page.getByRole('alert')).toBeVisible()
    await expect(page.getByRole('button')).toHaveText('Reintentar')
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(320)
  }
  await page.getByRole('button').click()
  await expect(page.getByRole('button', { name: 'Iniciar grabación' })).toBeVisible()
})
