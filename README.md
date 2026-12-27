# Habla sin miedo

Aplicación web que ayuda a estudiantes a practicar exposiciones: analiza su expresión
corporal, su voz y la coherencia de su discurso frente a un documento base, y devuelve
retroalimentación práctica.

## Estado actual
**App publicada:** https://hablar-sin-miedo.onrender.com (plan gratuito: la primera visita
puede tardar un minuto).

| Ya está | Falta para la beta |
|---------|--------------------|
| Pantalla de consentimiento | Guardar el consentimiento en el backend |
| Servicios de transcripción y velocidad | Grabar y conectar el audio con esos servicios |
| Regla para elegir la voz | Informe con nota y detección con YOLO |
| Pruebas y CI en cada PR | Cuentas, invitados y base de datos |

## Bienvenida al equipo

Tenemos un mes para sacar una **beta funcional el 4 de enero** y presentar el proyecto
completo a mediados de enero. Somos cuatro, cada quien con un área clara, y todo el
trabajo se organiza en Jira con la clave **HSM**.

### Quién hace qué

| Persona | Rol | Se encarga de |
|---------|-----|---------------|
| Joel Paredes | Coordinador (Scrum) y Architect | Arquitectura y DDD, CI y despliegue, transcripción, voz propia, diagramas, README y presentación |
| Jostin Lemache | Product Owner y UI/UX | Prioridades, diseño y Figma, nota general, preguntas de examen, pruebas con usuarios |
| Esteban Fabian Larrea Ortiz | Backend y base de datos | API, cuentas e invitados, base de datos, análisis de tono, coherencia, Modo Profesor, borrado de datos |
| Erick Francisco Simbaña Muzo | Frontend | Pantalla de grabación, detección con YOLO, expresión corporal, informe, muletillas |

### Tus primeros pasos

1. Entra a Jira (proyecto **Hablar sin miedo**, clave HSM) y abre el tablero del Sprint 1.
2. Busca las tareas asignadas a ti. Cada una trae su descripción y sus criterios de aceptación.
3. Lee [CONTRIBUTING.md](CONTRIBUTING.md): ramas, commits, pull requests y estados.
4. Clona el repositorio, copia `.env.example` a `.env` y pide tus claves a Joel por un canal
   privado (nunca por el repositorio).
5. Crea tu rama desde `develop`, trabaja, y abre un PR cuando tengas algo revisable.

### Cómo trabajamos

- **Una tarea de Jira, una rama, un PR.** La rama se llama `HSM-n-descripcion`
  (por ejemplo `HSM-13-detectar-muletillas`).
- **Commits:** `tipo(HSM-n): descripción en español`, por ejemplo
  `feat(HSM-13): detectar muletillas`.
- **Estados en Jira:** Por hacer, En curso, En revisión, Listo. Al abrir tu PR, la tarea
  pasa a En revisión; pasa a Listo solo después del merge.
- **Revisión:** nadie sube directo a `main` ni a `develop`. `develop` pide 1 aprobación y
  `main` pide 2. Revisamos los PR de los demás en el mismo día cuando se pueda.
- **PR pequeños:** de 300 a 400 líneas como máximo. Si sale más grande, se divide.
- **Sin secretos en el repo:** claves y tokens van en `.env`, que está ignorado por Git.
- **Si algo te bloquea**, avísalo en el mismo día; no esperes a la reunión.

### Calendario

| Sprint | Fechas | Meta |
|--------|--------|------|
| 1. Cimientos y primera grabación | 16 al 27 de diciembre | Grabar como invitado, ver la transcripción y la velocidad, ya publicado en internet |
| 2. Beta funcional | 28 de diciembre al 3 de enero | **Beta el 4 de enero:** informe de voz y cuerpo con nota, como invitado y con cuenta |
| 3. IA de contenido y enganche | 4 al 10 de enero | Coherencia con el documento, preguntas, audio corregido, historial |
| 4. Pulir, probar y presentar | 11 al 14 de enero | App probada y presentación lista. La fecha final de evaluación se confirma con el Product Owner |

## Problema
Muchas personas sienten nervios al hablar en público y no saben qué corregir: se quedan
quietas, hablan con tono monótono o se salen del tema. Sin retroalimentación objetiva es
difícil mejorar.

## Solución
El estudiante sube el documento base de su exposición (opcional), graba su voz y su cámara,
y recibe un informe por partes con una nota general, recomendaciones y preguntas de práctica.

## Funciones principales
1. **Modo invitado:** probar la app con 1 grabación sin registrarse; con cuenta se guardan
   el historial y el progreso.
2. **Grabación y expresión corporal:** grabar voz y cámara, detectar al expositor con un
   modelo ligero (YOLO) y calificar el movimiento y la postura.
3. **Voz:** transcripción, velocidad al hablar, pausas, muletillas y tono.
4. **Coherencia y preguntas:** comparar el discurso con el documento y generar preguntas
   de examen.
5. **Audio corregido:** guion con recomendaciones y audio con la voz del usuario.
6. **Modo Profesor:** responder las preguntas generadas y recibir feedback.

## Arquitectura y ramas
El diseño del dominio sigue DDD. La primera versión es un monolito ordenado por capas
(`rutas`, `servicios`, `repositorios`, `modelos` e `integraciones`). Mientras se desarrolla,
el proyecto pasa por cuatro arquitecturas (monolito, monolito modular, hexagonal y
microservicios), una después de otra, según el
[plan de migraciones](docs/arquitectura/plan-migraciones.md). Cada una vive en su propia **carpeta numerada** dentro de
este repositorio, con su `README.md`, su `AGENTS.md` y su propio backend y frontend.
Las ramas de trabajo `HSM-XX-descripcion` salen de `develop`.
Ver [docs/arquitectura](docs/arquitectura/README.md), el
[modelo de ramas](docs/arquitectura/modelo-de-ramas.md) y el
[ADR-0002](docs/arquitectura/adr/0002-carpeta-por-arquitectura.md).

## Estructura del repositorio
```
1-monolito/      Arquitectura 1: monolito por capas (backend FastAPI + frontend React)
docs/            Documentación (arquitectura, diagramas, investigación, presentación)
.github/         Plantillas de PR e issues y flujo de CI
```

## Tecnologías
Python (FastAPI), React con Vite y Tailwind, Supabase, Render y Groq. Para más adelante:
YOLO, Gemini y un modelo de voz en Hugging Face.

- Versiones, planes gratuitos y dueños de cuentas:
  [Stack tecnológico](https://proyectosuce.atlassian.net/wiki/spaces/HSM/pages/16678913)
  (requiere acceso al Jira del equipo).
- Decisiones: [`docs/arquitectura/adr`](docs/arquitectura/adr).

## Configuración local
1. Copia `.env.example` a `.env` y completa tus claves (nunca las subas al repositorio).
2. Instalación del backend y del frontend: cada arquitectura lo explica en su carpeta.
   - Monolito: ver [1-monolito/README.md](1-monolito/README.md).

## Entrega
Beta funcional el 4 de enero de 2027. La exposición final es a mediados de enero y la fecha
exacta se confirma con el Product Owner. Entregables: documentación, repositorio con README
completo y presentación final.

---
Reglas de trabajo: ver [CONTRIBUTING.md](CONTRIBUTING.md).
