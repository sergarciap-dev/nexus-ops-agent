# 🤖 NexusOps AI Agent

Agente autónomo de operaciones B2B con arquitectura RAG híbrida (**SQL + `pgvector`**) y flujos de supervisión **Human-in-the-Loop (HITL)**.

NexusOps automatiza consultas operativas empresariales: revisa el estado de pedidos B2B en tiempo real, recupera políticas corporativas y SLA mediante búsqueda semántica en `pgvector`, y escala solicitudes sensibles (como reembolsos) a una bandeja de aprobación humana persistida en PostgreSQL.

- **Frontend (Vercel):** `https://nexus-ops-agent-xi.vercel.app`
- **Backend (Render):** `nexus-ops-agent` (FastAPI; puede presentar *cold start* en la primera petición tras inactividad)
- **Base de datos (Neon):** `nexusops-db` (`neondb`, rama `production`, extensión `pgvector`)

---

## 🏗️ Arquitectura del Sistema

```mermaid
flowchart TD
    UI[Next.js 16 Dashboard\nConsola + Bandeja HITL] <-->|REST API| API[FastAPI Backend\nRender]

    subgraph Orquestacion [LangGraph Agent Engine]
        API --> Agent[Gemini Reasoning & Tool Calling]
        Agent -->|Consulta Pedidos| SQLTool[SQL Order Lookup Tool]
        Agent -->|Políticas & SLA| RAGTool[pgvector Semantic Search]
        Agent -->|Incidencias & Reembolsos| TicketTool[HITL Escalation Tool]
    end

    subgraph Persistencia [Neon PostgreSQL + pgvector]
        SQLTool <--> DB[(customers, orders,\nsupport_tickets)]
        RAGTool <--> Vec[(policy_documents\nEmbeddings)]
        TicketTool <--> DB
    end

    Supervisor[Supervisor Humano] -->|Aprobar / Rechazar| UI
```

---

## ✨ Características Principales

- **Orquestación con LangGraph:** Memoria conversacional por `thread_id` y encadenamiento de herramientas en una misma interacción.
- **RAG sobre `pgvector`:** Recuperación semántica de políticas B2B y SLA en `policy_documents` para respuestas fundamentadas sin alucinaciones.
- **Tool Calling Transaccional:** Consulta directa de órdenes (`ORD-XXXX`), nivel de cliente (*Enterprise*, *Standard*) y registro de incidencias en `public.support_tickets`.
- **Supervisión Human-in-the-Loop (HITL):** Escalamiento de reembolsos para revisión humana (estados `open`, `pending_approval` y `approved` sincronizados en la base de datos).

---

## 🛠️ Stack Tecnológico

| Capa | Tecnologías |
| :--- | :--- |
| **Frontend** | Next.js 16 (App Router, Turbopack), React, TypeScript, Tailwind CSS |
| **Backend** | Python, FastAPI, Uvicorn, Pydantic |
| **IA & Orquestación** | LangGraph, LangChain, Google Gemini API |
| **Base de Datos** | PostgreSQL (Neon), `pgvector`, SQLAlchemy + `psycopg` |

---

## 🚀 Instalación y Ejecución Local

### 1. Prerrequisitos
- Python 3.11+
- Node.js 20+
- PostgreSQL con la extensión `pgvector` habilitada (o un proyecto en Neon)
- Una API Key válida de Google AI Studio / Google Cloud con acceso a la API de Gemini

### 2. Variables de entorno
Configura `DATABASE_URL` y `GOOGLE_API_KEY` en tu archivo `.env` local (y en el panel de Render para producción):

```env
DATABASE_URL=postgresql+psycopg://usuario:password@host/db?sslmode=require
GOOGLE_API_KEY=tu_api_key_de_gemini
```

### 3. Backend (FastAPI + LangGraph)

```bash
cd backend
python -m venv .venv

# Activar entorno en Windows PowerShell:
.\.venv\Scripts\Activate.ps1

# Activar entorno en Linux / macOS:
# source .venv/bin/activate

pip install -r requirements.txt

# Crear tablas e insertar datos de prueba
python -m app.db.init_db

# Vectorizar e insertar las políticas B2B en pgvector
python -m app.db.seed_rag

# Iniciar el servidor de desarrollo
python -m uvicorn app.main:app --reload
```

La API quedará disponible en `http://127.0.0.1:8000` (documentación interactiva en `/docs`).

### 4. Frontend (Next.js)

En una nueva terminal:

```bash
cd frontend
npm install
npm run dev
```

La interfaz quedará disponible en `http://localhost:3000`.

---

## 🧪 Casos de Uso de Prueba

Una vez iniciada la aplicación, puedes probar los tres flujos principales desde la consola:

1. **Consulta RAG:**
   > *"¿Cuál es la política de reembolsos y SLA para clientes enterprise?"*

2. **Consulta SQL:**
   > *"¿Cuál es el estado de la orden ORD-1001?"*

3. **Escalamiento HITL:**
   > *"Solicito un reembolso para la orden ORD-2001 porque el terminal POS no enciende."*

---

## 📁 Estructura del Proyecto

```text
nexus-ops-agent/
├── backend/
│   ├── app/
│   │   ├── agents/       # Grafo LangGraph y herramientas
│   │   ├── api/          # Endpoints REST (/chat, /tickets)
│   │   ├── core/         # Configuración y variables de entorno
│   │   ├── db/           # Modelos, init_db.py y seed_rag.py
│   │   └── main.py       # Punto de entrada FastAPI
│   └── requirements.txt
├── frontend/
│   ├── src/app/          # Consola conversacional y bandeja HITL
│   └── package.json
└── README.md
```

---

## 🔒 Notas de Seguridad y Operación

- **Gestión de secretos:** Nunca subas el archivo `.env` ni claves de API al repositorio. Utiliza variables de entorno en Render y Vercel.
- **Cold start:** En el plan gratuito de Render, la primera petición tras un periodo de inactividad puede tardar algunos segundos mientras el servicio despierta.
