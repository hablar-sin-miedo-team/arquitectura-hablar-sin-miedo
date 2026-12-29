import { CircleAlert, Info } from 'lucide-react'

type AlertBannerProps = { Texto: string, Tone: 'Info' | 'Danger' }

export function AlertBanner({ Texto, Tone }: AlertBannerProps) {
  const error = Tone === 'Danger'
  const Icono = error ? CircleAlert : Info
  const colores = error ? 'bg-state-danger-soft text-state-danger-text' : 'bg-brand-primary-soft text-text-brand'
  return (
    <p role={error ? 'alert' : undefined}
      className={`flex items-start gap-(--space-md) rounded-md px-(--space-lg) py-(--space-md) text-body-small ${colores}`}>
      <Icono size={20} aria-hidden="true" className="shrink-0" />
      {Texto}
    </p>
  )
}
