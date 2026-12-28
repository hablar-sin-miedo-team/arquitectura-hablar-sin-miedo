import { useEffect, useRef, useState, type FormEvent } from 'react'
import { Check, CircleCheck, LoaderCircle, Mic, Video } from 'lucide-react'
import { consultarConsentimiento, guardarConsentimiento, MENSAJE_ERROR } from './api/consentimiento'
import { AlertBanner } from './componentes/AlertBanner'
import { Button } from './componentes/Button'
import { Checkbox } from './componentes/Checkbox'

const medios = [
  { Icono: Mic, titulo: 'Micrófono', detalle: 'Guardamos el audio para transcribir lo que dices y medir tu ritmo, tus pausas, tus muletillas y tu tono.' },
  { Icono: Video, titulo: 'Cámara', detalle: 'Analizamos tu postura en tu dispositivo y guardamos solo los datos de movimiento. El video no se sube.' },
]

export function Consentimiento() {
  const [estado, setEstado] = useState<'inicio' | 'aceptado' | 'guardando' | 'error' | 'confirmado'>('inicio')
  const [error, setError] = useState('')
  const [consultando, setConsultando] = useState(true)
  const acepta = estado !== 'inicio'
  const enviando = estado === 'guardando'
  const bloqueado = useRef(false)

  useEffect(() => {
    const control = new AbortController()
    consultarConsentimiento(control.signal)
      .then(aceptado => { if (aceptado) setEstado('confirmado') })
      .catch(() => { /* Si la consulta falla, se muestra el aviso. */ })
      .finally(() => { if (!control.signal.aborted) setConsultando(false) })
    return () => control.abort()
  }, [])

  async function continuar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault()
    if (!acepta || bloqueado.current) return
    bloqueado.current = true
    setEstado('guardando')
    try {
      await guardarConsentimiento()
      setEstado('confirmado')
    } catch (causa) {
      // Los errores de red llegan como TypeError o DOMException, sin mensaje para la persona.
      setError(causa instanceof Error && causa.name === 'Error' ? causa.message : MENSAJE_ERROR)
      bloqueado.current = false
      setEstado('error')
    }
  }

  if (consultando) return <p role="status">Cargando…</p>

  if (estado === 'confirmado') {
    // HSM-10 sustituirá esta confirmación por el panel de grabación.
    return (
      <section role="status" className="grid justify-items-center gap-(--space-md) text-center">
        <CircleCheck aria-hidden="true" className="text-brand-primary" size={40} />
        <h1 className="text-heading-h2">Consentimiento aceptado</h1>
        <p className="text-body-medium text-text-secondary">La cámara y el micrófono siguen apagados.</p>
      </section>
    )
  }

  return (
    <form onSubmit={continuar} className="grid gap-(--space-xl)" aria-labelledby="titulo">
      <div>
        <h1 id="titulo" className="text-heading-h2">Antes de grabar</h1>
        <p className="mt-(--space-sm) text-body-medium text-text-secondary">
          Así usamos tu voz y tu cámara para ayudarte a mejorar tu exposición.
        </p>
      </div>
      <ul className="grid gap-(--space-lg)">
        {medios.map(({ Icono, titulo, detalle }) => (
          <li key={titulo} className="flex gap-(--space-lg)">
            <Icono aria-hidden="true" className="size-11 shrink-0 rounded-full bg-brand-primary-soft p-3 text-text-brand" />
            <div>
              <h2 className="font-semibold">{titulo}</h2>
              <p className="mt-(--space-xs) text-body-small text-text-secondary">{detalle}</p>
            </div>
          </li>
        ))}
      </ul>
      <AlertBanner Tone="Info" Texto="Enviamos el audio a Groq para convertirlo en texto. Ese texto lo analiza una inteligencia artificial de Groq o de Gemini. Gemini puede usarlo para mejorar sus productos." />
      <p className="text-body-small text-text-secondary">Si no aceptas, no se graba nada.</p>
      <div className="grid gap-(--space-md) border-t border-border-default pt-(--space-lg)">
        <Checkbox Texto="Acepto el uso de mi voz y mi cámara para este análisis."
          required checked={acepta} disabled={enviando}
          onChange={evento => setEstado(evento.target.checked ? 'aceptado' : 'inicio')}
        />
        {estado === 'error' && <AlertBanner Tone="Danger" Texto={error} />}
        <Button type="submit"
          Texto={enviando ? 'Guardando…' : estado === 'error' ? 'Reintentar' : 'Aceptar y continuar'}
          Icono={enviando ? LoaderCircle : Check}
          State={acepta && !enviando ? 'Default' : 'Disabled'}
          aria-busy={enviando}
          className="motion-safe:aria-busy:[&>svg]:animate-spin"
        />
      </div>
    </form>
  )
}
