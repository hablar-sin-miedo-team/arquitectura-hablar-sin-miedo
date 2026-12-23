# Diagrama de clases del dominio

Modelo objetivo de la v1; ver [los agregados](../arquitectura/ddd.md).

```mermaid
classDiagram
    class Usuario {
        +UUID id
        +string correo
        +string contrasenaCifrada
    }
    class Invitado {
        +UUID id
        +datetime borrarEn
    }
    class Consentimiento {
        +string tipo
        +datetime aceptadoEn
    }
    class Documento {
        +string tipo
        +string rutaArchivo
        +string textoExtraido
    }
    class Grabacion {
        +UUID id
        +string estado
        +int duracionSegundos
        +string rutaAudio
        +json datosCuerpo
    }
    class EtapaAnalisis {
        +string tipo
        +string estado
        +string error
    }
    class Informe {
        +int notaGeneral
        +string transcripcion
        +float palabrasPorMinuto
        +json muletillas
        +json recomendaciones
    }
    class Pregunta {
        +string texto
    }
    class Practica {
        +datetime iniciadaEn
    }
    class TurnoPractica {
        +string preguntaIa
        +string respuestaUsuario
        +int calificacion
    }
    class Medalla {
        +string tipo
    }

    Usuario "1" --> "0..*" Grabacion
    Invitado "1" --> "0..1" Grabacion
    Usuario "1" *-- "0..*" Consentimiento
    Invitado "1" *-- "0..*" Consentimiento
    Usuario "1" *-- "0..*" Medalla
    Documento "0..1" <-- "0..*" Grabacion
    Grabacion "1" *-- "1..*" EtapaAnalisis
    Grabacion "1" --> "0..1" Informe
    Informe "1" *-- "0..*" Pregunta
    Grabacion "1" --> "0..*" Practica
    Practica "1" *-- "1..*" TurnoPractica
```
