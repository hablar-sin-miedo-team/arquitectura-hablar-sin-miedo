# Stack, arquitectura y flujo (v1: monolito)

## Herramientas

```mermaid
flowchart TB
    subgraph Navegador
        FE[React + Vite + TypeScript + Tailwind]
        YOLO[YOLO pose: cuerpo]
    end
    subgraph Render [Render]
        BE[FastAPI + Python 3.12]
    end
    subgraph Supabase
        DB[(PostgreSQL)]
        ST[(Storage: audios)]
    end
    subgraph IA [Servicios de IA]
        GQ[Groq: Whisper]
        LLM[LLM: texto]
        HF[Hugging Face: voz]
    end
    subgraph Equipo
        GH[GitHub + Actions]
        JI[Jira y Confluence]
        FG[Figma]
    end

    FE --> BE
    YOLO --> FE
    BE --> DB & ST
    BE --> GQ & LLM & HF
    GH -- despliega si el CI pasa --> Render
```

## Arquitectura paso a paso

```mermaid
flowchart LR
    N[Navegador] -->|"/api"| R[rutas]
    R --> S[servicios]
    S --> RE[repositorios]
    S --> I[integraciones]
    RE --> M[modelos]
    RE --> DB[(Supabase)]
    I --> X[Servicios de IA]
```

Es un solo programa: FastAPI responde `/api` y entrega la app React compilada.
Las rutas nunca tocan la base y solo `integraciones/` llama a servicios externos.

## Flujo de procesamiento

```mermaid
flowchart TD
    A[Aviso aceptado] --> B[Grabar, máx. 5 min]
    B --> C[Subir audio y datos del cuerpo]
    C --> D[Cuerpo: ya medido en el navegador]
    C --> E[Transcripción]
    E --> F[Velocidad y pausas]
    E --> G[Muletillas]
    C --> H[Tono y nervios]
    E --> I{¿Hay documento?}
    I -- sí --> J[Coherencia]
    E --> K[Preguntas]
    D & F & G & H & J --> L[Nota general]
    L --> Z[Informe]
```

Cada análisis es una etapa: si una falla, las demás siguen y se puede reintentar.
La nota se calcula según el [ADR-0010](../arquitectura/adr/0010-pesos-de-la-nota.md).

> Estado: es el diseño objetivo. Hoy existen el aviso de consentimiento, la velocidad y el
> esqueleto del backend y del frontend.
