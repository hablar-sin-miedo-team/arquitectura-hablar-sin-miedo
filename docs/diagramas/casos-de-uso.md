# Casos de uso

Mermaid no tiene diagrama de casos de uso de UML: los actores van en los extremos y cada
caso de uso es un óvalo.

```mermaid
flowchart LR
    I((Invitado))
    U((Usuario con cuenta))
    IA((Servicios de IA))

    subgraph APP [Habla sin miedo]
        C1([Aceptar uso de voz y cámara])
        C2([Subir documento])
        C3([Grabar exposición])
        C4([Ver informe y nota])
        C5([Crear cuenta])
        C6([Escuchar audio corregido])
        C7([Practicar en Modo Profesor])
        C8([Ver historial y medallas])
        C9([Borrar mis grabaciones])
    end

    I --- C1 & C2 & C3 & C4 & C5
    U --- C1 & C2 & C3 & C4 & C6 & C7 & C8 & C9
    C3 --- IA
    C6 --- IA
    C7 --- IA
```

| Caso de uso | Actor | Condición | Resultado |
|-------------|-------|-----------|-----------|
| Aceptar uso de voz y cámara | Invitado, usuario | Antes de la primera grabación | Se guarda la aceptación |
| Grabar exposición | Invitado, usuario | Aviso aceptado; hasta 5 minutos; invitado 1 sola, usuario 10 al mes | Empieza el análisis |
| Ver informe y nota | Invitado, usuario | Hay una grabación | Secciones por partes y nota al final |
| Crear cuenta | Invitado | Correo sin usar | La grabación del invitado pasa a la cuenta |
| Escuchar audio corregido | Usuario | Permiso aparte para clonar la voz | Audio con su voz |
| Practicar en Modo Profesor | Usuario | Hay un informe con preguntas | Feedback por respuesta |
| Borrar mis grabaciones | Usuario | Confirmación | Se borran audios y resultados |
