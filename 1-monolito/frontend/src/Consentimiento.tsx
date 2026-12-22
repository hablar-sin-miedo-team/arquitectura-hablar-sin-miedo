import { useRef, useState, type FormEvent } from 'react'
import { Check, CircleCheck, LoaderCircle, Mic, Video } from 'lucide-react'
import { guardarConsentimiento } from './api/consentimiento'
import { AlertBanner } from './componentes/AlertBanner'
import { Button } from './componentes/Button'
import { Checkbox } from './componentes/Checkbox'

const medios = [
  { Icono: Mic, titulo: 'Micrófono', detalle: 'Guardamos el audio para transcribir lo que dices y medir tu ritmo y tus pausas.' },
  { Icono: Video, titulo: 'Cámara', detalle: 'Analizamos tu postura en tu dispositivo y guardamos solo los datos de movimiento.' },
]

export function Consentimiento() {
  const [estado, setEstado] = useState<'inicio' | 'aceptado' | 'guardando' | 'error' | 'confirmado'>('inicio')
  const acepta = estado !== 'inicio'
  const enviando = estado === 'guardando'
  const bloqueado = useRef(false)

  async function continuar(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault()
    if (!acepta || bloqueado.current) return
    bloqueado.current = true
    setEstado('guardando')
    try {
      await guardarConsentimiento()
      setEstado('confirmado')
    } catch {
      bloqueado.current = false
      setEstado('error')
    }
  }

  if (estado === 'confirmado') {
    // HSM-10 sustituirá esta confirmación por el panel de grabación.
    return (
      <section role="status" className="grid justify-items-center gap-(--space-md) text-center">
        <CircleCheck aria-hidden="true" className="text-brand-primary" size={40} />
        <h1 className="text-heading-h2">Consentimiento registrado</h1>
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
      <AlertBanner Tone="Info" Texto="El video se queda en tu dispositivo. La grabación no empieza al aceptar." />
      <div className="grid gap-(--space-md) border-t border-border-default pt-(--space-lg)">
        <Checkbox Texto="Acepto el uso de mi voz y mi cámara para este análisis."
          required checked={acepta} disabled={enviando}
          onChange={evento => setEstado(evento.target.checked ? 'aceptado' : 'inicio')}
        />
        {estado === 'error' && <AlertBanner Tone="Danger" Texto="No pudimos confirmar tu consentimiento. Vuelve a intentarlo." />}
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
