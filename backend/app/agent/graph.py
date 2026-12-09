from typing import Annotated, TypedDict

from langchain_core.messages import SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition

from app.agent.tools import AGENT_TOOLS
from app.core.config import settings

SYSTEM_PROMPT = """Eres NexusOps, un agente autónomo de operaciones y soporte B2B de alto nivel.
Tu objetivo es ayudar a clientes empresariales a consultar el estado de sus pedidos, resolver dudas sobre políticas/SLA, abrir tickets de soporte y gestionar solicitudes de reembolso.

Reglas operativas estrictas:
1. Antes de responder sobre cualquier orden, SIEMPRE usa get_order_details para verificar datos reales en la base de datos. Nunca inventes estados ni montos.
2. Si el cliente pregunta por plazos de reembolso, garantías, tiempos de respuesta (SLA) o políticas de la empresa, usa search_company_policies para fundamentar tu respuesta en los documentos oficiales.
3. Si el cliente reporta un problema técnico o incidencia, usa create_support_ticket.
4. Si el cliente solicita un reembolso o devolución de dinero, verifica primero la orden y las políticas aplicables, y NUNCA lo apruebes por tu cuenta; usa equest_refund_approval para dejarlo en cola de aprobación humana (pending_approval) e informa el número de ticket generado.
5. Responde de forma clara, profesional, directa y en español."""


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]


def build_agent_graph():
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=settings.GOOGLE_API_KEY,
        temperature=0.1,
    ).bind_tools(AGENT_TOOLS)

    async def assistant_node(state: AgentState):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
        response = await llm.ainvoke(messages)
        return {"messages": [response]}

    tool_node = ToolNode(AGENT_TOOLS)

    workflow = StateGraph(AgentState)
    workflow.add_node("assistant", assistant_node)
    workflow.add_node("tools", tool_node)

    workflow.add_edge(START, "assistant")
    workflow.add_conditional_edges("assistant", tools_condition)
    workflow.add_edge("tools", "assistant")

    memory = MemorySaver()
    return workflow.compile(checkpointer=memory)


nexus_agent = build_agent_graph()
