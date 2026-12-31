import { useEffect, useState } from 'react'
import { RefreshCw, RotateCcw, Send } from 'lucide-react'
import { enviarAudio, consultarGrabacion, type Grabacion } from './api/grabaciones'
import { AlertBanner } from './componentes/AlertBanner'
import { Button } from './componentes/Button'

type EnvioAudioProps = { audio: Blob | null, segundos: number, alReiniciar: () => void }

export function EnvioAudio({ audio, segundos, alReiniciar }: EnvioAudioProps) {
  const [uploadState, setUploadState] = useState<'idle' | 'sending' | 'processing' | 'done' | 'error'>('idle')
  const [result, setResult] = useState<Grabacion | null>(null)
  const [uploadError, setUploadError] = useState('')
  const [retry, setRetry] = useState(0)
  const ocupado = uploadState === 'sending' || uploadState === 'processing'

  useEffect(() => {
    if (uploadState !== 'processing' || !result?.id) return
    const controller = new AbortController()
    let timer: number | undefined
    async function consultar() {
      try {
        const siguiente = await consultarGrabacion(result!.id, controller.signal)
        if (controller.signal.aborted) return
        setResult(siguiente)
        if (siguiente.estado === 'listo' || siguiente.estado === 'error') setUploadState('done')
        else timer = window.setTimeout(consultar, 2000)
      } catch {
        if (!controller.signal.aborted) {
          setUploadError('No pudimos consultar el estado. Puedes reintentar la consulta.')
          setUploadState('error')
        }
      }
    }
    timer = window.setTimeout(consultar, 2000)
    return () => { controller.abort(); window.clearTimeout(timer) }
  }, [uploadState, result?.id, retry])

  async function subirAudio() {
    if (!audio || uploadState === 'sending') return
    if (audio.size > 25 * 1024 * 1024 || segundos < 1) {
      setUploadError('El audio debe durar entre 1 y 300 segundos y pesar hasta 25 MB.')
      setUploadState('error')
      return
    }
    setUploadError('')
    setUploadState('sending')
    try {
      const creada = await enviarAudio(audio, segundos)
      setResult(creada)
      setUploadState('processing')
    } catch (error) {
      setUploadError(error instanceof Error ? error.message : 'No pudimos enviar el audio.')
      setUploadState('error')
    }
  }

  return (
    <div className="grid w-full gap-(--space-md)">
      {uploadState === 'sending' && <p role="status" className="text-body-small text-text-secondary">Enviando audio…</p>}
      {uploadState === 'processing' && <p role="status" className="text-body-small text-text-secondary">Procesando tu exposición…</p>}
      {uploadState === 'error' && <>
        <AlertBanner Tone="Danger" Texto={uploadError} />
        {result?.id
          ? <Button Texto="Reintentar consulta" Icono={RefreshCw} Style="Secondary" className="justify-self-start"
            onClick={() => { setRetry(n => n + 1); setUploadState('processing') }} />
          : <Button Texto="Reintentar envío" Icono={RefreshCw} Style="Secondary" className="justify-self-start" onClick={subirAudio} />}
      </>}
      {uploadState === 'done' && (result?.estado === 'error'
        ? <AlertBanner Tone="Danger" Texto={result.motivo ?? 'El análisis terminó con un error.'} />
        : <div role="status" className="grid gap-(--space-xs) rounded-md bg-brand-primary-soft px-(--space-lg) py-(--space-md) text-body-small text-text-brand">
          <p className="font-semibold">Análisis finalizado.</p>
          {result?.informe && <p>Nota general: {result.informe.nota_general}</p>}
          {result?.informe?.recomendaciones?.map((texto, indice) => <p key={indice}>{texto}</p>)}
        </div>
      )}
      <div className="flex flex-wrap gap-(--space-sm)">
        {uploadState === 'idle' && <Button Texto="Enviar audio para analizar" Icono={Send}
          State={audio ? 'Default' : 'Disabled'} onClick={subirAudio} />}
        <Button Texto="Grabar otra vez" Icono={RotateCcw} Style="Ghost" State={ocupado ? 'Disabled' : 'Default'} onClick={alReiniciar} />
      </div>
    </div>
  )
}
