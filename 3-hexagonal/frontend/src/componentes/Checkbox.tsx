import type { ComponentPropsWithoutRef } from 'react'
import { Check } from 'lucide-react'

type CheckboxProps = Omit<ComponentPropsWithoutRef<'input'>, 'type' | 'children'> & { Texto: string }

export function Checkbox({ Texto, ...props }: CheckboxProps) {
  return (
    <label className="flex min-h-11 cursor-pointer items-center gap-(--space-md) text-body-medium">
      <span className="relative size-5 shrink-0">
        <input {...props} type="checkbox"
          className="peer size-5 cursor-pointer appearance-none rounded-sm border border-border-default
            bg-bg-surface checked:border-brand-primary checked:bg-brand-primary focus-visible:outline-2
            focus-visible:outline-offset-2 focus-visible:outline-border-focus forced-colors:appearance-auto"
        />
        <Check size={16} aria-hidden="true" className="pointer-events-none absolute inset-0 m-auto
          text-text-on-brand opacity-0 peer-checked:opacity-100 forced-colors:hidden" />
      </span>
      {Texto}
    </label>
  )
}
