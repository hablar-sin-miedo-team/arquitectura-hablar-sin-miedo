# Secuencia: de grabar a ver la nota

```mermaid
sequenceDiagram
    actor P as Persona
    participant N as Navegador (React)
    participant R as rutas
    participant S as servicios
    participant D as repositorios
    participant ST as Storage
    participant G as Groq

    P->>N: Abre la app
    P->>N: Acepta el aviso
    N->>R: POST /api/consentimientos
    R->>S: registrar consentimiento
    S->>D: guardar
    P->>N: Graba (máx. 5 min) y termina
    Note over N: El video no sale del dispositivo
    N->>R: POST /api/grabaciones (audio y datos del cuerpo)
    R->>S: crear grabación
    S->>ST: guardar audio
    S->>D: guardar grabación, estado "procesando"
    R-->>N: id de la grabación
    S->>G: transcribir (palabras con su hora)
    S->>S: velocidad, muletillas, tono, cuerpo
    S->>G: coherencia y preguntas
    S->>S: nota (al final)
    S->>D: guardar cada etapa al terminar
    loop cada 2 segundos
        N->>R: GET /api/grabaciones/{id}
        R-->>N: etapas listas y sus resultados
        N-->>P: muestra cada sección
    end
```

Si una etapa falla, las demás siguen y se puede reintentar solo esa.
