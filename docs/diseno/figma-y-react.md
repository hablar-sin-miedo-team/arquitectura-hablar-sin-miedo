# Figma y React (HSM-28)

[Archivo de Figma](https://www.figma.com/design/uh1ja2qLUthaVLoCUlS3iz) ·
tokens del frontend: `1-monolito/frontend/src/tokens.css`. Revisado el 22 de diciembre de 2026.

## Regla de nombres
Una variable de Figma `grupo/nombre` es `--grupo-nombre` en CSS: `color/brand/primary` es
`--color-brand-primary`, y en Tailwind `bg-brand-primary`. Los componentes usan los tokens
semánticos, nunca los primitivos `prim/*` ni colores sueltos.

## Tokens que ya están en React
Comparados uno a uno: **los valores coinciden**.

- Color: `bg-page`, `bg-surface`, `bg-muted`, los tres `brand-primary*`, los cinco `text-*`,
  `border-default`, `border-focus` y los tres `state-danger*`.
- Espaciado: `space-xs` a `space-3xl`. Radios: `radius-sm` a `radius-xl`.
- Texto: Heading/H2, Body/Medium, Body/Small, Label/Medium y Label/Small. Sombras: las tres.

## Tokens que faltan en React
Se copian a `tokens.css` cuando un componente los use.

| Token | Valor | Lo necesitará |
|-------|-------|---------------|
| `--color-bg-subtle` | `#e8f5f7` | zonas suaves |
| `--color-brand-accent`, `-soft` | `#f5a524`, `#fff6e5` | medallas y destacados |
| `--color-state-success`, `-soft`, `-text` | `#2e9e6b`, `#e6f6ee`, `#1f7a50` | informe |
| `--color-state-warning-soft`, `-text` | `#fff6e5`, `#b7740a` | avisos |
| `--radius-full` | `999px` | insignias y avatar |

Estilos de texto que faltan (Inter): Display/Large 40/48 bold, H1 32/40 bold,
H3 20/28 semibold, Body/Large 18/28 regular y Overline 12/16 semibold.

## Componentes

| Figma | React (`src/componentes/`) |
|-------|----------------------------|
| Botón | `Button.tsx` |
| Casilla | `Checkbox.tsx` |
| Alerta | `AlertBanner.tsx` |

El resto (controles de grabación, reproductor, anillo de puntaje, zona de carga, informe,
preguntas, Modo Profesor, navegación, etc.) todavía no existe en React. Al crear cada uno se
añade aquí.
