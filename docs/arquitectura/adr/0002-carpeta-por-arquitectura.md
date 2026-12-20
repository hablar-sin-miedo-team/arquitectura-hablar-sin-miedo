# ADR-0002: Una carpeta por arquitectura en un solo repositorio

- **Estado:** aceptada
- **Fecha:** 2026-12-20
- **Rama(s) afectadas:** develop (reemplaza a [ADR-0001](0001-ramas-por-arquitectura.md))

## Contexto
- La primera versión (v1) tiene que ser un **monolito**: es lo que se entrega en la beta
  del 4 de enero de 2027.
- Después se migra a otras arquitecturas (monolito modular, microservicios y una cuarta)
  para compararlas en la exposición final. Las migraciones van una después de otra, no
  en paralelo.
- Con ramas `arch/*` (ADR-0001), cada arreglo común había que propagarlo a varias ramas
  y no se podían ver ni comparar las arquitecturas a la vez.
- Usamos asistentes de IA para programar. Si las arquitecturas se mezclan en las mismas
  carpetas, la IA tiende a copiar patrones de una en otra. Cada arquitectura necesita
  límites claros y sus propias instrucciones.

## Decisión
- Un solo repositorio (monorepo) con **una carpeta numerada por arquitectura**:
  `1-monolito/`, `2-modular/`, `3-microservicios/` y una cuarta por definir.
- Cada carpeta tiene su propio `README.md` (cómo instalar y correr) y su `AGENTS.md`
  (reglas de la arquitectura para la IA y para el equipo, incluida la de no tocar otras
  carpetas de arquitectura).
- Cada carpeta tiene su propio `backend/` y `frontend/` y se puede publicar por separado.
- Una carpeta nueva se crea cuando empieza esa migración; las anteriores se conservan
  como evidencia.
- Se mantiene el flujo `main ← test ← develop`. Las ramas de trabajo `HSM-XX-descripcion`
  salen de `develop` y vuelven a `develop` por PR. Ya no hay ramas `arch/*`.

## Alternativas consideradas
- **Una rama larga por arquitectura (`arch/*`, ADR-0001):** aísla cada arquitectura,
  pero obliga a propagar cada arreglo a varias ramas, complica las revisiones y no
  permite ver las arquitecturas juntas en `main`.
- **Un repositorio por arquitectura:** aislamiento total, pero hay que duplicar la
  configuración, los permisos, el CI y los tableros, y la documentación común queda
  repartida.

## Consecuencias
- Todas las arquitecturas se ven y se comparan en la misma rama, con su historial.
- Lo común (documentación, reglas, plantillas) vive una sola vez, en la raíz.
- La IA y el equipo trabajan dentro de una carpeta con reglas propias, con menos riesgo
  de mezclar arquitecturas.
- Hay código duplicado entre carpetas, sobre todo el frontend. Es un costo aceptado:
  cada migración parte de una copia de la anterior.
- El CI y el despliegue tienen que apuntar a la carpeta de cada arquitectura
  (por ejemplo `1-monolito/backend`), no a la raíz.
- Las carpetas `backend/` y `frontend/` de la raíz se eliminan.
- Pendiente: actualizar la plantilla de ADR y la plantilla de PR, que todavía mencionan
  las ramas `arch/*`.
