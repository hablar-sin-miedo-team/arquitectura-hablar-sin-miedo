# Modelo de ramas

El proyecto se desarrolla en un solo repositorio (monorepo). Las arquitecturas que vamos
a comparar viven en **carpetas numeradas**, no en ramas: `1-monolito/`, `2-modular/`,
`3-hexagonal/` y `4-microservicios/`. Se hacen una después de otra. La decisión está en
[ADR-0002](adr/0002-carpeta-por-arquitectura.md) y el orden en
[ADR-0015](adr/0015-orden-de-las-arquitecturas.md).

```
main      estable: solo lo que se presenta
  ↑ PR
test      integración y pruebas (QA)
  ↑ PR
develop   trabajo diario del equipo
  ↑ PR
HSM-XX-descripcion   ramas de trabajo, salen de develop
```

## Qué contiene cada rama

| Rama | Contenido | Se actualiza por |
|------|-----------|------------------|
| `main` | La versión que se presenta | PR desde `test` |
| `test` | Versión en pruebas | PR desde `develop` |
| `develop` | Trabajo diario: todas las carpetas de arquitectura, documentación y reglas | PR desde ramas `HSM-XX-*` |

## Carpetas por arquitectura

```
1-monolito/        monolito por capas (v1)
2-modular/         monolito modular con contextos DDD
3-hexagonal/       puertos y adaptadores
4-microservicios/  servicios separados (más adelante)
```

- Cada carpeta tiene su `README.md` (instalar y correr), su `AGENTS.md` (reglas de la
  arquitectura) y su propio `backend/` y `frontend/`. Se publica por separado.
- Un cambio de una arquitectura se hace solo dentro de su carpeta; no se tocan las demás.
- Lo común (documentación, reglas, plantillas) vive en la raíz.

## Reglas

1. Nadie sube directo a `main`, `test` ni `develop`: todo entra por PR.
2. Las ramas de trabajo se llaman `HSM-XX-descripcion` y salen de `develop`. El PR vuelve
   a `develop`.
3. Cada PR necesita 1 aprobación de otro integrante.
4. `develop` pasa a `test` y `test` pasa a `main` solo mediante PR.
