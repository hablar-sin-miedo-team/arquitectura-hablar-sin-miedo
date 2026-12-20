# ADR-0001: Una rama larga por arquitectura

- **Estado:** reemplazada por ADR-0002
- **Reemplazada por:** [ADR-0002: Una carpeta por arquitectura](0002-carpeta-por-arquitectura.md)
- **Fecha:** 2026-12-16
- **Rama(s) afectadas:** develop, arch/monolito, arch/modular, arch/microservicios

## Contexto
El curso pide definir e implementar una arquitectura clara (monolito, monolito modular o
microservicios) con enfoque DDD. Queremos construir la aplicación y, a la vez, pasar por
las tres arquitecturas para poder compararlas en la exposición del 15 de enero de 2027,
sin poner en riesgo la versión que se presenta. Somos 4 personas y tenemos 4 semanas.

## Decisión
- `main ← test ← develop` es el flujo principal. `main` solo contiene lo que se presenta.
- Cada arquitectura vive en una rama larga: `arch/monolito`, `arch/modular` y
  `arch/microservicios`, cortadas desde `develop`.
- Lo común (frontend, documentación, reglas, código compartido) va en `develop`; cada
  `arch/*` contiene solo lo que depende de la arquitectura.
- De vez en cuando se hace merge de `develop` hacia cada `arch/*`.
- A `main` llega una sola arquitectura, por `develop → test → main`.

## Alternativas consideradas
- **Evolución secuencial en una sola rama** (monolito, luego modular, luego
  microservicios): menos mantenimiento, pero cada paso reemplaza al anterior y `main`
  queda expuesta a cambios grandes; si la última etapa falla, hay que revertir.
- **Carpetas por arquitectura dentro de `main`:** todo visible a la vez, pero mezcla
  tres backends en una rama, con duplicación y reglas poco claras.
- **Elegir solo una arquitectura:** lo más simple, pero se pierde la comparación.

## Consecuencias
- Se puede mostrar y comparar las tres arquitecturas con evidencia en cada rama.
- `main` no se ve afectada por los experimentos.
- Un arreglo en código compartido se propaga a tres ramas: el costo es de mantenimiento y
  se reduce manteniendo lo común en `develop` y las `arch/*` lo más pequeñas posible.
- `main` y `test` deben protegerse con PR y 1 aprobación; esto lo debe configurar el
  administrador del repositorio.
