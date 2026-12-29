# Arquitectura

Aquí se documentan las decisiones de arquitectura de "Habla sin miedo". El objetivo es
construir la aplicación y comparar cuatro estilos: monolito, monolito modular, hexagonal y
microservicios, con enfoque DDD.

## Documentos
- [Diseño del dominio (DDD)](ddd.md): contextos, agregados y su lugar en las capas.
- [ADR-0011](adr/0011-ddd-sobre-capas.md): DDD sobre un monolito por capas.
- [Plan de migraciones](plan-migraciones.md): pasos y fechas para pasar a modular y hexagonal.
- [ADR-0012](adr/0012-monolito-modular.md): monolito modular.
- [ADR-0013](adr/0013-arquitectura-hexagonal.md): arquitectura hexagonal (puertos y adaptadores).
- [ADR-0015](adr/0015-orden-de-las-arquitecturas.md): orden y numeración de las arquitecturas.
- [Modelo de ramas](modelo-de-ramas.md): cómo se organizan `main`, `test`, `develop`, las
  ramas de trabajo y las carpetas por arquitectura.
- [ADR-0010](adr/0010-pesos-de-la-nota.md): pesos de la nota general (voz, cuerpo y
  contenido), puntaje de velocidad y pausas, y niveles para mostrar la nota.
- [ADR-0016](adr/0016-habla-minima.md): habla mínima para puntuar una grabación.
- [ADR-0017](adr/0017-puntaje-del-tono.md): puntaje del tono y de las señales de nervios.
- [ADR-0002](adr/0002-carpeta-por-arquitectura.md): por qué hay una carpeta por
  arquitectura en un solo repositorio.
- [ADR-0001](adr/0001-ramas-por-arquitectura.md): una rama larga por arquitectura
  (reemplazada por ADR-0002).
- [Plantilla de ADR](adr/plantilla.md): formato para registrar cada decisión nueva.

## Estado de las arquitecturas

Cada arquitectura vive en su propia carpeta numerada, con su `README.md`, su `AGENTS.md`
y su propio backend y frontend. Se hacen una después de otra.

| Carpeta | Estilo | Estado |
|---------|--------|--------|
| [`1-monolito/`](../../1-monolito/README.md) | Un solo backend ordenado por capas | en curso |
| `2-modular/` | Monolito con contextos DDD y límites claros | en curso |
| `3-hexagonal/` | Puertos y adaptadores dentro de cada módulo | en curso |
| `4-microservicios/` | Servicios separados (IA aparte del núcleo) | sin empezar |

Cada arquitectura registra sus decisiones en `adr/` con la plantilla.
