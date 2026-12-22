// Propuesta para HSM-32. La sesión del invitado se identifica con una cookie del mismo origen.
export async function guardarConsentimiento() {
  const respuesta = await fetch('/api/consentimientos', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ voz: true, camara: true }),
    signal: AbortSignal.timeout(10000),
    redirect: 'error',
  })
  const confirmado = respuesta.ok && (await respuesta.json())?.aceptado === true
  if (!confirmado) throw new Error('No se pudo confirmar el consentimiento')
}
