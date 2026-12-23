# ADR-0013: Arquitectura hexagonal (puertos y adaptadores)

- **Estado:** propuesta
- **Fecha:** 2026-12-22
- **Carpeta(s) afectadas:** 3-hexagonal

## Contexto
- La app depende de servicios gratuitos (Groq, Gemini, Hugging Face, Supabase) que pueden
  fallar, cambiar sus límites o ser reemplazados.
- Las reglas propias (velocidad, nota, elección de voz) no deberían depender de ellos.

## Decisión
- Parte de los módulos de `2-modular/` ([ADR-0012](0012-monolito-modular.md)).
- Cada módulo tiene `dominio/` (reglas en Python puro), `aplicacion/` (casos de uso y
  puertos) y `adaptadores/` de entrada (HTTP) y de salida (IA, base de datos).
- Los puertos son interfaces (`typing.Protocol`); `main.py` une cada puerto con su adaptador.
- `dominio/` y `aplicacion/` no importan FastAPI, la base ni clientes de IA.

Ejemplo: el caso de uso de transcripción pide un `Transcriptor`. En producción es Groq; en las
pruebas, uno falso que no usa internet ni claves.

## Alternativas consideradas
- **Solo modular:** los casos de uso seguirían atados a Groq y a la base.
- **Puertos únicamente en la IA:** menos archivos, pero la regla no sería igual en todo.

## Consecuencias
- Cambiar de proveedor es escribir otro adaptador.
- Las reglas se prueban sin red.
- Hay más archivos e interfaces; para un equipo de 4 y una app pequeña es un costo real, que
  se justifica por la comparación que pide el curso.
