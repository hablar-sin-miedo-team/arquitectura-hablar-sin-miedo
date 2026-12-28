// La sesión del invitado se identifica con una cookie del mismo origen.
export async function consultarConsentimiento(signal?: AbortSignal) {
  const respuesta = await fetch('/api/consentimientos/actual', { signal, redirect: 'error' })
  return respuesta.ok && (await respuesta.json())?.aceptado === true
}

export const MENSAJE_ERROR = 'No pudimos confirmar tu consentimiento. Vuelve a intentarlo.'

export async function guardarConsentimiento() {
  const respuesta = await fetch('/api/consentimientos', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ voz: true, camara: true }),
    signal: AbortSignal.timeout(10000),
    redirect: 'error',
  })
  const datos = await respuesta.json().catch(() => null)
  if (respuesta.ok && datos?.aceptado === true) return
  throw new Error(typeof datos?.detail === 'string' ? datos.detail : MENSAJE_ERROR)
}
