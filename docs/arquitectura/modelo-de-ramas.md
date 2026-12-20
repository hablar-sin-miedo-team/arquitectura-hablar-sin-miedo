# Modelo de ramas

El proyecto se desarrolla en un solo repositorio. Las arquitecturas que vamos a comparar
(monolito, monolito modular y microservicios) viven en ramas largas aparte, para no
afectar `main`, que solo contiene lo que se presenta.

```
main      estable: solo lo que se presenta
  ↑ PR
test      integración y pruebas (QA)
  ↑ PR
develop   trabajo diario del equipo y base común
  ├── arch/monolito
  ├── arch/modular
  └── arch/microservicios     ramas largas, una por arquitectura
```

## Qué contiene cada rama

| Rama | Contenido | Se actualiza por |
|------|-----------|------------------|
| `main` | La versión que se presenta | PR desde `test` |
| `test` | Versión en pruebas | PR desde `develop` |
| `develop` | Base común: frontend, documentación, reglas, código compartido | PR desde ramas `HSM-XX-*` |
| `arch/monolito` | Backend como monolito | PR desde ramas `HSM-XX-*` |
| `arch/modular` | Backend como monolito modular (contextos DDD) | PR desde ramas `HSM-XX-*` |
| `arch/microservicios` | Backend separado en servicios | PR desde ramas `HSM-XX-*` |

## Reglas

1. Nadie sube directo a `main`, `test`, `develop` ni a ninguna `arch/*`: todo entra por PR.
2. Las ramas de trabajo se llaman `HSM-XX-descripcion` y salen de la rama que toque
   (`develop` o la `arch/*` donde se trabaja). El PR vuelve a esa misma rama.
3. Cada PR necesita 1 aprobación de otro integrante.
4. Lo común (frontend, documentación, código compartido) va en `develop`. Las `arch/*`
   solo contienen lo que depende de la arquitectura.
5. Cada cierto tiempo se hace merge de `develop` hacia cada `arch/*`, para que compartan
   lo común.
6. A `main` llega una sola arquitectura, la elegida para presentar, por el camino
   `develop → test → main`. Las otras quedan en sus ramas como evidencia.

## Costo de este modelo

Un arreglo en código compartido hay que propagarlo a tres ramas. Por eso lo común se
mantiene en `develop` y las ramas `arch/*` se mantienen lo más pequeñas posible.
La decisión está registrada en [ADR-0001](adr/0001-ramas-por-arquitectura.md).
