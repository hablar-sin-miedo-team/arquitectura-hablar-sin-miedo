import type { ComponentPropsWithoutRef } from 'react'
import type { LucideIcon } from 'lucide-react'

const estilos = {
  Primary: 'bg-brand-primary text-text-on-brand enabled:hover:bg-brand-primary-hover',
  Secondary: 'bg-brand-primary-soft text-text-brand enabled:hover:underline',
  Ghost: 'bg-transparent text-text-brand enabled:hover:bg-brand-primary-soft',
  Danger: 'bg-state-danger text-text-on-brand enabled:hover:bg-state-danger-text',
}

const tamanos = {
  Md: 'rounded-md px-(--space-xl) py-(--space-md) text-label-medium',
  Sm: 'rounded-sm px-(--space-lg) py-(--space-sm) text-label-small',
}

type ButtonProps = Omit<ComponentPropsWithoutRef<'button'>, 'children' | 'disabled'> & {
  Texto: string
  Icono?: LucideIcon
  Style?: keyof typeof estilos
  Size?: keyof typeof tamanos
  State?: 'Default' | 'Disabled'
}

export function Button({
  Texto, Icono, Style = 'Primary', Size = 'Md', State = 'Default', className = '', type = 'button', ...props
}: ButtonProps) {
  const deshabilitado = State === 'Disabled'
  const color = deshabilitado
    ? `cursor-not-allowed text-text-disabled ${Style === 'Ghost' ? 'bg-transparent' : 'bg-bg-muted'}`
    : 'cursor-pointer ' + estilos[Style]

  return (
    <button {...props} type={type} disabled={deshabilitado}
      className={`inline-flex items-center justify-center gap-(--space-sm) transition-colors
        focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-border-focus
        ${tamanos[Size]} ${color} ${className}`}>
      {Icono && <Icono aria-hidden="true" size={Size === 'Md' ? 20 : 16} className="shrink-0" />}
      {Texto}
    </button>
  )
}
