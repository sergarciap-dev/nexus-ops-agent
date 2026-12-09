\# NexusOps AI Agent



Agente autónomo de operaciones y soporte B2B construido con arquitectura moderna de IA empresarial: \*\*FastAPI\*\*, \*\*LangGraph\*\*, \*\*PostgreSQL + pgvector\*\*, \*\*Google Gemini\*\* y \*\*Next.js\*\*.



\## Características Principales



\- \*\*Razonamiento Agéntico con Memoria (`LangGraph`):\*\* Máquina de estados con \*Tool Calling\* transaccional y persistencia de conversación por sesión (`thread\_id`).

\- \*\*RAG Vectorial (`pgvector`):\*\* Búsqueda semántica sobre políticas corporativas, SLA y garantías utilizando embeddings de Gemini (`gemini-embedding-001`).

\- \*\*Patrón Human-in-the-Loop (HITL):\*\* Guardrails operativos que impiden al agente aprobar reembolsos automáticamente, escalando las solicitudes a una cola de revisión supervisada (`pending\_approval`).

\- \*\*Consola Operativa (`Next.js` + `Tailwind CSS`):\*\* Interfaz web dividida en consola conversacional y bandeja en tiempo real para aprobar o rechazar tickets.



\## Arquitectura del Proyecto



```text

nexus-ops-agent/

├── backend/                  # FastAPI + SQLAlchemy Async + LangGraph

│   └── app/

│       ├── agent/            # Grafo de estados (graph.py) y herramientas SQL/RAG (tools.py)

│       ├── api/              # Endpoints REST (/chat y /tickets/{id}/review)

│       ├── core/             # Configuración con Pydantic Settings

│       └── db/               # Modelos relacionales/vectoriales y scripts de seed

├── frontend/                 # Dashboard operativo en Next.js + TypeScript

└── docker-compose.yml        # PostgreSQL 16 con extensión pgvector

