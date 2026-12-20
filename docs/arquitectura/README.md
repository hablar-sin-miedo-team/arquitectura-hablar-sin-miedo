# Arquitectura

Aquí se documentan las decisiones de arquitectura de "Habla sin miedo". El objetivo es
construir la aplicación y comparar tres estilos: monolito, monolito modular y
microservicios, con enfoque DDD.

## Documentos
- [Modelo de ramas](modelo-de-ramas.md): cómo se organizan `main`, `test`, `develop` y las
  ramas `arch/*`.
- [ADR-0001](adr/0001-ramas-por-arquitectura.md): por qué hay una rama larga por
  arquitectura.
- [Plantilla de ADR](adr/plantilla.md): formato para registrar cada decisión nueva.

## Estado de las arquitecturas

| Rama | Estilo | Estado |
|------|--------|--------|
| `arch/monolito` | Un solo backend, lógica mezclada | sin empezar |
| `arch/modular` | Monolito con contextos DDD y límites claros | sin empezar |
| `arch/microservicios` | Servicios separados (IA aparte del núcleo) | sin empezar |

Cada arquitectura registra sus decisiones en `adr/` con la plantilla.
