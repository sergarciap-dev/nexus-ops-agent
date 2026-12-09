# 🤖 NexusOps AI Agent

**Agente autónomo de operaciones B2B con arquitectura RAG híbrida (SQL + Vectorial) y flujos de aprobación Human-in-the-Loop (HITL).**

NexusOps es una aplicación full-stack diseñada para automatizar la atención operativa empresarial: consulta el estado de pedidos B2B en tiempo real, recupera políticas corporativas y acuerdos de nivel de servicio (SLA) mediante búsqueda semántica en `pgvector`, y escala solicitudes críticas (como reembolsos) hacia una consola de supervisión humana antes de ejecutar cambios financieros.

---

## 🏗️ Arquitectura del Sistema

```mermaid
flowchart TD
    UI[Next.js 16 Dashboard\nConsola + Bandeja HITL] <-->|REST API| API[FastAPI Backend]

    subgraph Orquestación [LangGraph Agent Engine]
        API --> Agent[Gemini 3.5 Flash-Lite\nReasoning & Tool Calling]
        Agent -->|Consulta Pedidos| SQLTool[SQL Order Lookup Tool]
        Agent -->|Políticas & SLA| RAGTool[pgvector Semantic Search]
        Agent -->|Incidencias & Reembolsos| TicketTool[HITL Escalation Tool]
    end

    subgraph Persistencia [PostgreSQL + pgvector]
        SQLTool <--> DB[(Orders & Tickets Tables)]
        RAGTool <--> Vec[(Vector Embeddings Store)]
        TicketTool <--> DB
    end

    Supervisor[Supervisor Humano] -->|Aprobar / Rechazar| UI
```

---

## ✨ Características Principales

- **Orquestación Agéntica con LangGraph:** Flujo conversacional con memoria por sesión (`thread_id`) capaz de encadenar múltiples herramientas en una misma interacción.
- **RAG Corporativo sobre `pgvector`:** Ingesta vectorizada de políticas B2B, condiciones de devolución y métricas SLA para respuestas fundamentadas sin alucinaciones.
- **Tool Calling Transaccional:** Consulta directa de órdenes (`ORD-XXXX`), nivel de cliente (_Enterprise_, _Standard_) y creación automática de tickets de soporte técnico y financiero.
- **Supervisión Human-in-the-Loop (HITL):** Los reembolsos nunca se aprueban de forma autónoma; el agente los escala a estado `pending_approval` y un operador humano los aprueba o rechaza desde el panel de control en tiempo real.

---

## 🛠️ Stack Tecnológico

| Capa                  | Tecnologías                                                         |
| :-------------------- | :------------------------------------------------------------------ |
| **Frontend**          | Next.js 16 (App Router, Turbopack), React, TypeScript, Tailwind CSS |
| **Backend**           | Python, FastAPI, Uvicorn, Pydantic                                  |
| **IA & Orquestación** | LangGraph, LangChain, Google Gemini API (`gemini-3.5-flash-lite`)   |
| **Base de Datos**     | PostgreSQL, extensión `pgvector`, SQLAlchemy / AsyncPG              |

---

## 🚀 Instalación y Ejecución Local

### 1. `[PASO 01 — PRERREQUISITOS]`

- Python 3.11+
- Node.js 20+
- PostgreSQL con la extensión `pgvector` habilitada (o Docker)
- Una API Key válida de Google AI Studio / Google Cloud con acceso a **Generative Language API** (`AIzaSy...`)

### 2. `[PASO 02 — VARIABLES DE ENTORNO]`

Crea un archivo `.env` en la raíz del proyecto (`nexus-ops-agent/.env`):

```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/nexusops
GOOGLE_API_KEY=AIzaSyTuClaveDeGeminiAqui
```

### 3. `[PASO 03 — BACKEND FASTAPI + LANGGRAPH]`

Abre una terminal en la carpeta `backend` y ejecuta:

```bash
cd backend
python -m venv .venv

# Activar entorno en Windows PowerShell:
.\.venv\Scripts\Activate.ps1

# Activar entorno en Linux/macOS:
# source .venv/bin/activate

pip install -r requirements.txt

# Poblar la base de datos vectorial con las políticas B2B y datos iniciales
python -m app.db.seed_rag

# Iniciar el servidor de desarrollo
python -m uvicorn app.main:app --reload
```

El backend quedará disponible en `http://127.0.0.1:8000` (documentación interactiva en `/docs`).

### 4. `[PASO 04 — FRONTEND NEXT.JS]`

En una nueva terminal, levanta la interfaz web:

```bash
cd frontend
npm install
npm run dev
```

Abre `http://localhost:3000` en tu navegador.

---

## 🧪 Casos de Uso de Prueba

Una vez iniciada la aplicación, puedes probar los tres flujos principales desde los accesos rápidos de la consola:

1. **`[PRUEBA 01 — CONSULTA RAG]`**

   > _"¿Cuál es la política de reembolsos y SLA para clientes enterprise?"_

2. **`[PRUEBA 02 — CONSULTA SQL]`**

   > _"¿Cuál es el estado de la orden ORD-1001?"_

3. **`[PRUEBA 03 — ESCALAMIENTO HITL]`**
   > _"Solicito un reembolso para la orden ORD-2001 porque el terminal POS no enciende."_ _(Genera un ticket de incidencia técnica `open` y un ticket de reembolso `pending_approval` en la bandeja derecha)._

---

## 📁 Estructura del Proyecto

```text
nexus-ops-agent/
├── backend/
│   ├── app/
│   │   ├── agents/       # Definición del grafo LangGraph y herramientas
│   │   ├── api/          # Endpoints REST (/chat, /tickets)
│   │   ├── core/         # Configuración y variables de entorno
│   │   ├── db/           # Modelos, sesiones y script seed_rag.py
│   │   └── main.py       # Punto de entrada FastAPI
│   └── requirements.txt
├── frontend/
│   ├── src/app/          # Interfaz conversacional y panel HITL
│   └── package.json
└── README.md
```
