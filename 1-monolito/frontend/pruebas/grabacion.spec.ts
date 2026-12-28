import { expect, test } from '@playwright/test'

test.use({
  permissions: ['camera', 'microphone'],
  launchOptions: { args: ['--use-fake-device-for-media-stream', '--use-fake-ui-for-media-stream'] },
})

test('El invitado controla la grabación y puede finalizar desde la pausa', async ({ page }) => {
  await page.route('**/api/consentimientos/actual', route => route.fulfill({ json: { aceptado: false } }))
  await page.route('**/api/consentimientos', route => route.fulfill({ json: { aceptado: true } }))
  await page.clock.install()
  await page.goto('/')
  const accept = page.getByRole('button', { name: /Aceptar y continuar/ })
  await expect(accept).toBeDisabled()
  await page.getByRole('checkbox').check()
  await accept.click()
  const button = (name: string) => page.getByRole('button', { name, exact: true })
  for (const width of [1200, 390, 320]) {
    await page.setViewportSize({ width, height: 820 })
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true)
  }
  await button('Micrófono').click()
  await button('Iniciar grabación').click()
  await expect(page.getByRole('status')).toHaveText('Grabando')
  const video = page.locator('video')
  expect(await video.evaluate(v => ((v as HTMLVideoElement).srcObject as MediaStream).getAudioTracks()[0].enabled)).toBe(false)
  await button('Micrófono').click()
  await button('Cámara').click()
  expect(await video.evaluate(v => ((v as HTMLVideoElement).srcObject as MediaStream).getVideoTracks()[0].enabled)).toBe(false)
  await expect(page.locator('.controls strong')).toHaveText(/00:0[2-9] \/ 05:00/)
  await button('Pausar').click()
  await expect(page.getByRole('status')).toHaveText('En pausa')
  await button('Reanudar').click()
  await button('Pausar').click()
  await button('Finalizar').click()
  await expect(page.getByRole('status')).toHaveText('Grabación finalizada')
  const download = page.waitForEvent('download')
  await button('Descargar grabación').click()
  expect(await (await download).failure()).toBeNull()
  await button('Grabar otra vez').click()
  await expect(button('Iniciar grabación')).toBeVisible()
})

test('La grabación termina al alcanzar cinco minutos', async ({ page }) => {
  await page.route('**/api/consentimientos/actual', route => route.fulfill({ json: { aceptado: true } }))
  await page.clock.install()
  await page.goto('/')
  await page.getByRole('button', { name: 'Iniciar grabación' }).click()
  await expect(page.getByRole('status')).toHaveText('Grabando')
  await page.clock.fastForward(299000)
  await expect(page.getByRole('status')).toHaveText('Grabando')
  await page.clock.fastForward(1200)
  await expect(page.getByRole('status')).toHaveText('Grabación finalizada')
  await expect(page.locator('.controls strong')).toHaveText('05:00 / 05:00')
})
