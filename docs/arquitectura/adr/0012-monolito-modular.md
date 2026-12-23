# ADR-0012: Monolito modular

- **Estado:** propuesta
- **Fecha:** 2026-12-22
- **Carpeta(s) afectadas:** 2-modular

## Contexto
- En el monolito por capas, cada función reparte sus archivos entre `rutas/`, `servicios/` y
  `repositorios/`, y cualquier servicio puede importar a otro.
- El diseño DDD (HSM-21) ya separa cinco contextos: identidad, contenido, práctica, análisis
  y entrenamiento.

## Decisión
- Sigue siendo un solo programa y una sola base de datos.
- Cada contexto es un módulo en `app/modulos/`, con sus propias capas.
- Un módulo solo puede importar el archivo `api.py` de otro. Una prueba lo comprueba en el CI.
- Lo común (configuración, salud) va en `app/compartido/`, que no importa ningún módulo.
- Un módulo se crea cuando tiene código.

## Alternativas consideradas
- **Seguir por capas:** no hay límites entre contextos y cada cambio toca varias carpetas.
- **Pasar directo a microservicios:** añade red, despliegues y fallos que aún no necesitamos.

## Consecuencias
- Cada persona puede trabajar en un módulo con menos choques.
- Los límites quedan probados antes de separar microservicios.
- Hay que mantener `api.py` y evitar que `compartido/` crezca sin control.
- Los módulos comparten la base: nada impide leer tablas ajenas salvo la revisión.
