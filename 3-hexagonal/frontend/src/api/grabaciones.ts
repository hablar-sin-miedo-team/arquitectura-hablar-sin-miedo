export type Grabacion = {
  id: string
  estado: 'procesando' | 'listo' | 'error'
  motivo?: string | null
  informe?: { nota_general: number; recomendaciones: string[] } | null
}

async function leerRespuesta(respuesta: Response) {
  if (!respuesta.ok) {
    const detalle = await respuesta.json().catch(() => null) as { detail?: unknown } | null
    throw new Error(typeof detalle?.detail === 'string' ? detalle.detail : `La API respondió ${respuesta.status}.`)
  }
  return respuesta.json() as Promise<unknown>
}

export async function enviarAudio(audio: Blob, segundos: number): Promise<Grabacion> {
  const datos = new FormData()
  const extension = audio.type.includes('mp4') ? 'm4a' : audio.type.includes('ogg') ? 'ogg' : 'webm'
  datos.append('audio', audio, `exposicion.${extension}`)
  datos.append('duracion_segundos', String(Math.max(1, Math.min(300, Math.ceil(segundos)))))
  const respuesta = await fetch('/api/grabaciones', { method: 'POST', credentials: 'same-origin', body: datos })
  return validarGrabacion(await leerRespuesta(respuesta))
}

export async function consultarGrabacion(id: string, signal?: AbortSignal): Promise<Grabacion> {
  const respuesta = await fetch(`/api/grabaciones/${encodeURIComponent(id)}`, { credentials: 'same-origin', signal })
  return validarGrabacion(await leerRespuesta(respuesta))
}

function validarGrabacion(valor: unknown): Grabacion {
  if (!valor || typeof valor !== 'object' || !('id' in valor) || typeof valor.id !== 'string' ||
      !('estado' in valor) || !['procesando', 'listo', 'error'].includes(String(valor.estado))) {
    throw new Error('La respuesta de la API no tiene el formato esperado.')
  }
  return valor as Grabacion
}
