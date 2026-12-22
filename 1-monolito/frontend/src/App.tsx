import { useEffect, useRef, useState } from 'react'

const LIMIT_SECONDS = 300

type RecordingState = 'idle' | 'requesting' | 'recording' | 'paused' | 'finished' | 'error'

function MicIcon() { return <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="9" y="3" width="6" height="12" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3m-4 0h8"/></svg> }
function CameraIcon() { return <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="6" width="13" height="12" rx="2"/><path d="m16 10 5-3v10l-5-3z"/></svg> }
function StopIcon() { return <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="6" width="12" height="12" rx="2"/></svg> }
function CheckIcon() { return <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12 5 5L20 7"/></svg> }
function PauseIcon() { return <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14M16 5v14"/></svg> }
function PlayIcon() { return <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m8 5 12 7-12 7z"/></svg> }

function App() {
  const videoRef = useRef<HTMLVideoElement>(null)
  const streamRef = useRef<MediaStream | null>(null)
  const recorderRef = useRef<MediaRecorder | null>(null)
  const chunksRef = useRef<Blob[]>([])
  const [state, setState] = useState<RecordingState>('idle')
  const [seconds, setSeconds] = useState(0)
  const [message, setMessage] = useState('')
  const [accepted, setAccepted] = useState(() => sessionStorage.getItem('hsm-voice-camera-consent') === 'accepted')
  const [checked, setChecked] = useState(false)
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
      if (duration >= LIMIT_SECONDS * 1000 && recorderRef.current?.state === 'recording') recorderRef.current.stop()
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
    if (recorder && recorder.state !== 'inactive') recorder.stop()
  }

  function toggleTrack(kind: 'audio' | 'video') {
    const tracks = kind === 'audio' ? streamRef.current?.getAudioTracks() : streamRef.current?.getVideoTracks()
    const enabled = kind === 'audio' ? !micEnabled : !cameraEnabled
    tracks?.forEach((track) => { track.enabled = enabled })
    if (kind === 'audio') setMicEnabled(enabled)
    else setCameraEnabled(enabled)
  }

  function togglePause() {
    const recorder = recorderRef.current
    if (recorder?.state === 'recording') { elapsed.current += performance.now() - segmentStart.current; recorder.pause(); setState('paused') }
    else if (recorder?.state === 'paused') { segmentStart.current = performance.now(); recorder.resume(); setState('recording') }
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

  const time = `${String(Math.floor(seconds / 60)).padStart(2, '0')}:${String(seconds % 60).padStart(2, '0')}`

  if (!accepted) return (
    <div className="app-shell">
      <header className="topbar"><a className="brand" href="#inicio"><span aria-hidden="true"><MicIcon /></span> Habla sin miedo</a><span className="guest">Invitado</span></header>
      <main className="consent-page" id="inicio">
        <section className="consent-card">
          <h1>Antes de grabar</h1>
          <p className="intro">Así usamos tu voz y tu cámara para ayudarte a mejorar tu exposición.</p>
          <div className="consent-item"><span className="consent-icon"><MicIcon /></span><div><h2>Micrófono</h2><p>El micrófono graba tu voz junto al video. Puedes silenciarlo en cualquier momento.</p></div></div>
          <div className="consent-item"><span className="consent-icon"><CameraIcon /></span><div><h2>Cámara</h2><p>La cámara graba tu exposición en este dispositivo. El video no se sube.</p></div></div>
          <div className="alert info-alert">La grabación no empieza hasta que pulses iniciar. Puedes detenerla cuando quieras.</div>
          <label className="consent-check"><input type="checkbox" checked={checked} onChange={(event) => setChecked(event.target.checked)} /> Acepto el uso de mi voz y mi cámara para este análisis.</label>
          <button className="accept-button" disabled={!checked} onClick={() => { sessionStorage.setItem('hsm-voice-camera-consent', 'accepted'); setAccepted(true) }}><CheckIcon /> Aceptar y continuar</button>
        </section>
      </main>
    </div>
  )

  return (
    <div className="app-shell">
      <header className="topbar"><a className="brand" href="#inicio"><span aria-hidden="true"><MicIcon /></span> Habla sin miedo</a><span className="guest">Invitado</span></header>
      <main className="page" id="inicio">

        <h1>{state === 'recording' ? 'Estás exponiendo' : 'Graba tu exposición'}</h1>
        <p className="intro">Mira a la cámara y habla con naturalidad. Tu video se procesa en este dispositivo.</p>
        <div className="record-layout">
          <section className="record-card" aria-label="Panel de grabación">

            <p className="card-copy">Puedes ajustar el micrófono y la cámara antes y durante tu práctica.</p>
            <div className="camera" data-recording={state === 'recording'}>
              <span className="camera-label">{state === 'recording' ? 'REC' : 'Vista previa de la cámara'}</span>
              <video ref={videoRef} autoPlay muted playsInline aria-label="Vista previa de cámara" />
              {(!active || !cameraEnabled) && <span className="camera-placeholder"><CameraIcon /></span>}
            </div>
            <div className="controls">
              <div><span role="status" className={`badge ${state === 'recording' ? 'danger' : 'neutral'}`}>{status}</span><strong>{time} / 05:00</strong></div>
              {state !== 'finished' && <>
                <button className="device" aria-label="Micrófono" aria-pressed={micEnabled} disabled={pending} onClick={() => toggleTrack('audio')}><MicIcon /></button>
                <button className="device" aria-label="Cámara" aria-pressed={cameraEnabled} disabled={pending} onClick={() => toggleTrack('video')}><CameraIcon /></button>
                {active ? <>
                  <button className="action" onClick={togglePause}>{state === 'paused' ? <PlayIcon /> : <PauseIcon />}{state === 'paused' ? 'Reanudar' : 'Pausar'}</button>
                  <button className="action finish" onClick={stopRecording}><StopIcon />Finalizar</button>
                </> : <button className="action start" disabled={pending} onClick={startRecording}><PlayIcon />{pending ? 'Esperando permisos' : state === 'error' ? 'Reintentar' : 'Iniciar grabación'}</button>}
              </>}
            </div>
            {message && <div className="alert danger-alert" role="alert">{message}</div>}
            {state === 'finished' && <div className="finished"><p>Tu grabación se detuvo y quedó en este dispositivo.</p><button className="secondary-button" onClick={downloadRecording}>Descargar grabación</button><button className="text-button" onClick={() => { setState('idle'); setSeconds(0); chunksRef.current = [] }}>Grabar otra vez</button></div>}
            {state !== 'finished' && <div className="alert info-alert">Consejo: mira a la cámara y mantén los hombros relajados. La práctica dura hasta 5 minutos.</div>}
          </section>
          <aside className="guide"><h2>Antes de empezar</h2><ul><li>Mira a la cámara</li><li>Habla con claridad</li><li>Puedes detenerte cuando quieras</li></ul><div className="alert info-alert">La grabación de audio y video queda en esta pestaña. Puedes descargarla al finalizar.</div></aside>
        </div>
      </main>
    </div>
  )
}

export default App
