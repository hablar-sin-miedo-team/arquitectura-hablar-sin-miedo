import { useEffect, useRef, useState, type ReactNode } from 'react'
import { Download, Mic, MicOff, Pause, Play, Square, UserRound, Video, VideoOff } from 'lucide-react'
import { Consentimiento } from './Consentimiento'
import { AlertBanner } from './componentes/AlertBanner'
import { Button } from './componentes/Button'
import { EnvioAudio } from './EnvioAudio'

const LIMIT_SECONDS = 300
type RecordingState = 'idle' | 'requesting' | 'recording' | 'paused' | 'finished' | 'error'

const tarjeta = 'rounded-xl border border-border-default bg-bg-surface p-(--space-xl) shadow-sm'

function Estructura({ children }: { children: ReactNode }) {
  return (
    <div className="flex min-h-dvh flex-col bg-bg-page text-text-primary">
      <header className="border-b border-border-default bg-bg-surface">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-(--space-sm) px-(--space-lg) py-(--space-lg) sm:px-(--space-2xl)">
          <div className="flex items-center gap-(--space-sm) font-semibold text-text-brand sm:text-lg">
            <Mic aria-hidden="true" className="size-9 rounded-full bg-brand-primary p-(--space-sm) text-text-on-brand" />
            Hablar sin miedo
          </div>
          <span className="flex items-center gap-(--space-sm) text-body-small text-text-secondary">
            <UserRound size={18} aria-hidden="true" /> Invitado
          </span>
        </div>
      </header>
      {children}
    </div>
  )
}

function App() {
  const videoRef = useRef<HTMLVideoElement>(null)
  const streamRef = useRef<MediaStream | null>(null)
  const recorderRef = useRef<MediaRecorder | null>(null)
  const chunksRef = useRef<Blob[]>([])
  const audioRecorder = useRef<MediaRecorder | null>(null)
  const [audio, setAudio] = useState<Blob | null>(null)
  const [state, setState] = useState<RecordingState>('idle')
  const [seconds, setSeconds] = useState(0)
  const [message, setMessage] = useState('')
  const [accepted, setAccepted] = useState(false)
  const [micEnabled, setMicEnabled] = useState(true)
  const [cameraEnabled, setCameraEnabled] = useState(true)
  const elapsed = useRef(0)
  const segmentStart = useRef(0)
  const active = state === 'recording' || state === 'paused'
  const pending = state === 'requesting'
  const status = {
    idle: 'Listo para grabar', requesting: 'Esperando permisos', recording: 'Grabando',
    paused: 'En pausa', finished: 'Grabación finalizada', error: 'Revisa los dispositivos',
  }[state]

  useEffect(() => {
    if (state !== 'recording') return
    function updateClock() {
      const duration = elapsed.current + performance.now() - segmentStart.current
      setSeconds(Math.min(LIMIT_SECONDS, Math.floor(duration / 1000)))
      if (duration >= LIMIT_SECONDS * 1000 && recorderRef.current?.state === 'recording') {
        if (audioRecorder.current?.state !== 'inactive') audioRecorder.current?.stop()
        recorderRef.current.stop()
      }
    }
    const timer = window.setInterval(updateClock, 200)
    return () => window.clearInterval(timer)
  }, [state])

  useEffect(() => () => streamRef.current?.getTracks().forEach(track => track.stop()), [])

  async function startRecording() {
    if (pending || active) return
    setMessage('')
    setState('requesting')
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true, video: true })
      streamRef.current = stream
      stream.getAudioTracks().forEach(track => { track.enabled = micEnabled })
      stream.getVideoTracks().forEach(track => { track.enabled = cameraEnabled })
      if (videoRef.current) videoRef.current.srcObject = stream
      const recorder = new MediaRecorder(stream)
      // Segunda grabadora solo con el audio: es lo único que se envía (el video nunca sale).
      const soloAudio = new MediaRecorder(new MediaStream(stream.getAudioTracks()))
      const trozos: Blob[] = []
      audioRecorder.current = soloAudio
      setAudio(null)
      soloAudio.ondataavailable = event => { if (event.data.size) trozos.push(event.data) }
      soloAudio.onstop = () => setAudio(new Blob(trozos, { type: soloAudio.mimeType || 'audio/webm' }))
      recorderRef.current = recorder
      chunksRef.current = []
      recorder.ondataavailable = event => {
        if (event.data.size) chunksRef.current.push(event.data)
      }
      recorder.onstop = () => {
        stream.getTracks().forEach(track => track.stop())
        streamRef.current = null
        if (videoRef.current) videoRef.current.srcObject = null
        setState('finished')
      }
      soloAudio.start()
      recorder.start()
      elapsed.current = 0
      segmentStart.current = performance.now()
      setSeconds(0)
      setState('recording')
    } catch (error) {
      streamRef.current?.getTracks().forEach(track => track.stop())
      streamRef.current = null
      setMessage(error instanceof DOMException && error.name === 'NotAllowedError'
        ? 'Permite el acceso a la cámara y al micrófono en tu navegador y pulsa Reintentar.'
        : 'Comprueba que tienes cámara y micrófono disponibles y pulsa Reintentar.')
      setState('error')
    }
  }

  function stopRecording() {
    const recorder = recorderRef.current
    if (audioRecorder.current && audioRecorder.current.state !== 'inactive') audioRecorder.current.stop()
    if (recorder && recorder.state !== 'inactive') recorder.stop()
  }

  function toggleTrack(kind: 'audio' | 'video') {
    const tracks = kind === 'audio' ? streamRef.current?.getAudioTracks() : streamRef.current?.getVideoTracks()
    const enabled = kind === 'audio' ? !micEnabled : !cameraEnabled
    tracks?.forEach(track => { track.enabled = enabled })
    if (kind === 'audio') setMicEnabled(enabled)
    else setCameraEnabled(enabled)
  }

  function togglePause() {
    const recorder = recorderRef.current
    if (recorder?.state === 'recording') {
      elapsed.current += performance.now() - segmentStart.current
      audioRecorder.current?.pause()
      recorder.pause()
      setState('paused')
    } else if (recorder?.state === 'paused') {
      segmentStart.current = performance.now()
      audioRecorder.current?.resume()
      recorder.resume()
      setState('recording')
    }
  }

  function downloadRecording() {
    const blob = new Blob(chunksRef.current, { type: recorderRef.current?.mimeType || 'video/webm' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = blob.type.includes('mp4') ? 'mi-exposicion.mp4' : 'mi-exposicion.webm'
    link.click()
    window.setTimeout(() => URL.revokeObjectURL(url), 1000)
  }

  function recordAgain() {
    setState('idle')
    setSeconds(0)
    chunksRef.current = []
    setAudio(null)
  }

  const time = `${String(Math.floor(seconds / 60)).padStart(2, '0')}:${String(seconds % 60).padStart(2, '0')}`
  const showPlaceholder = !active || !cameraEnabled
  const device = (on: boolean) => `grid size-11 shrink-0 cursor-pointer place-items-center rounded-full transition-colors
    focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-border-focus disabled:cursor-wait disabled:opacity-60
    ${on ? 'bg-brand-primary-soft text-text-brand' : 'bg-bg-muted text-text-secondary'}`

  if (!accepted) return (
    <Estructura>
      <main className="grid flex-1 place-items-center px-(--space-lg) py-(--space-xl) sm:py-(--space-3xl)">
        <div className={`w-full max-w-xl sm:p-(--space-2xl) ${tarjeta}`}>
          <Consentimiento alConfirmar={() => setAccepted(true)} />
        </div>
      </main>
    </Estructura>
  )

  return (
    <Estructura>
      <main className="mx-auto w-full max-w-6xl px-(--space-lg) py-(--space-2xl) sm:px-(--space-2xl)">
        <h1 className="text-heading-h2">{state === 'recording' ? 'Estás exponiendo' : 'Graba tu exposición'}</h1>
        <p className="mt-(--space-sm) text-body-medium text-text-secondary">
          Mira a la cámara y habla con naturalidad. Tu video se procesa en este dispositivo.
        </p>
        <div className="mt-(--space-xl) grid items-start gap-(--space-xl) lg:grid-cols-[minmax(0,2fr)_minmax(16rem,1fr)]">
          <section className={`grid gap-(--space-lg) ${tarjeta}`} aria-label="Panel de grabación">
            <p className="text-body-small text-text-secondary">Puedes ajustar el micrófono y la cámara antes y durante tu práctica.</p>
            <div className="relative grid h-72 place-items-center overflow-hidden rounded-lg bg-text-primary sm:h-96">
              <span className={`absolute top-(--space-md) left-(--space-md) z-10 rounded-full px-(--space-md) py-(--space-xs) text-label-small
                ${state === 'recording' ? 'bg-state-danger-soft text-state-danger-text' : 'bg-bg-surface text-text-brand'}`}>
                {state === 'recording' ? 'REC' : 'Vista previa de la cámara'}
              </span>
              <video ref={videoRef} autoPlay muted playsInline aria-label="Vista previa de cámara"
                className={`size-full object-cover ${showPlaceholder ? 'hidden' : ''}`} />
              {showPlaceholder && <Video aria-hidden="true" size={32} className="absolute text-text-disabled" />}
            </div>
            <div className="mx-auto flex max-w-full flex-wrap items-center justify-center gap-(--space-md) rounded-xl border border-border-default bg-bg-surface px-(--space-xl) py-(--space-md) shadow-md">
              <div className="grid min-w-24 gap-(--space-xs)">
                <span role="status" className={`w-max rounded-full px-(--space-md) py-(--space-xs) text-label-small
                  ${state === 'recording' ? 'bg-state-danger-soft text-state-danger-text' : 'bg-bg-muted text-text-secondary'}`}>
                  {status}
                </span>
                <strong role="timer" aria-label="Tiempo de grabación" className="text-heading-h2">{time} / 05:00</strong>
              </div>
              {state !== 'finished' && <>
                <button type="button" className={device(micEnabled)} aria-label="Micrófono" aria-pressed={micEnabled}
                  disabled={pending} onClick={() => toggleTrack('audio')}>
                  {micEnabled ? <Mic size={20} aria-hidden="true" /> : <MicOff size={20} aria-hidden="true" />}
                </button>
                <button type="button" className={device(cameraEnabled)} aria-label="Cámara" aria-pressed={cameraEnabled}
                  disabled={pending} onClick={() => toggleTrack('video')}>
                  {cameraEnabled ? <Video size={20} aria-hidden="true" /> : <VideoOff size={20} aria-hidden="true" />}
                </button>
                {active ? <>
                  <Button Texto={state === 'paused' ? 'Reanudar' : 'Pausar'} Icono={state === 'paused' ? Play : Pause}
                    Style="Secondary" onClick={togglePause} />
                  <Button Texto="Finalizar" Icono={Square} Style="Danger" onClick={stopRecording} />
                </> : <Button Texto={pending ? 'Esperando permisos' : state === 'error' ? 'Reintentar' : 'Iniciar grabación'}
                  Icono={Play} State={pending ? 'Disabled' : 'Default'} onClick={startRecording} />}
              </>}
            </div>
            {message && <AlertBanner Tone="Danger" Texto={message} />}
            {state === 'finished' ? (
              <div className="grid justify-items-start gap-(--space-md)">
                <p className="text-body-small text-text-secondary">Tu grabación se detuvo y quedó en este dispositivo.</p>
                <Button Texto="Descargar grabación" Icono={Download} Style="Secondary" onClick={downloadRecording} />
                <EnvioAudio audio={audio} segundos={seconds} alReiniciar={recordAgain} />
              </div>
            ) : <AlertBanner Tone="Info" Texto="Consejo: mira a la cámara y mantén los hombros relajados. La práctica dura hasta 5 minutos." />}
          </section>
          <aside className={`grid gap-(--space-lg) ${tarjeta}`}>
            <h2 className="text-body-medium font-semibold">Antes de empezar</h2>
            <ul className="list-disc pl-(--space-xl) text-body-small text-text-secondary">
              <li>Mira a la cámara</li>
              <li>Habla con claridad</li>
              <li>Puedes detenerte cuando quieras</li>
            </ul>
            <AlertBanner Tone="Info" Texto="El video permanece en este dispositivo. Al finalizar puedes enviar solo el audio para analizarlo." />
          </aside>
        </div>
      </main>
    </Estructura>
  )
}

export default App
