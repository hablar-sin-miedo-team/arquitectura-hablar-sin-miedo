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

## Evolución de la arquitectura

```mermaid
flowchart LR
    A["1-monolito<br/>por capas"] --> B["2-modular<br/>módulos por contexto DDD"]
    B --> C["3-hexagonal<br/>puertos y adaptadores"]
    C --> D["4-microservicios<br/>servicios separados"]
```

Las tres primeras siguen siendo un solo programa. Fechas y condiciones en el
[plan de migraciones](../arquitectura/plan-migraciones.md).

## Módulo hexagonal

```mermaid
flowchart LR
    W[Rutas HTTP] --> CU
    subgraph Modulo [Módulo, por ejemplo análisis]
        CU["aplicacion: casos de uso"] --> DO["dominio: reglas en Python puro"]
        CU --> P{{"puertos"}}
    end
    G[Adaptador Groq] -. cumple .-> P
    B[Adaptador base de datos] -. cumple .-> P
    F[Adaptador falso para pruebas] -. cumple .-> P
```

El dominio y los casos de uso no conocen FastAPI, la base ni los servicios de IA
([ADR-0013](../arquitectura/adr/0013-arquitectura-hexagonal.md)).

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
