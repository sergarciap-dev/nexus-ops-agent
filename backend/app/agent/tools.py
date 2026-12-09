from langchain_core.tools import tool
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.config import settings
from app.db.models import Order, PolicyDocument, SupportTicket
from app.db.session import AsyncSessionLocal

embeddings_model = GoogleGenerativeAIEmbeddings(
    model="models/gemini-embedding-001",
    google_api_key=settings.GOOGLE_API_KEY,
    output_dimensionality=768,
)


@tool
async def search_company_policies(query: str) -> str:
    """Busca semánticamente en las políticas corporativas, SLA, garantías y reglas de reembolso de NexusOps."""
    query_vector = await embeddings_model.aembed_query(query)
    async with AsyncSessionLocal() as session:
        stmt = (
            select(PolicyDocument)
            .order_by(PolicyDocument.embedding.cosine_distance(query_vector))
            .limit(2)
        )
        result = await session.execute(stmt)
        docs = result.scalars().all()

        if not docs:
            return "No se encontraron políticas relevantes en la base de conocimiento."

        return "\n\n".join(f"[{doc.title}]\n{doc.content}" for doc in docs)


@tool
async def get_order_details(order_code: str) -> str:
    """Consulta el estado, producto, monto y cliente de una orden B2B por su código (ej: ORD-1001)."""
    async with AsyncSessionLocal() as session:
        stmt = (
            select(Order)
            .options(selectinload(Order.customer))
            .where(Order.order_code == order_code.upper().strip())
        )
        result = await session.execute(stmt)
        order = result.scalar_one_or_none()

        if not order:
            return f"No se encontró ninguna orden con el código '{order_code}'."

        return (
            f"Orden: {order.order_code} | Producto: {order.product_name} | "
            f"Monto:  USD | Estado: {order.status} | "
            f"Cliente: {order.customer.name} (Tier: {order.customer.tier}, Email: {order.customer.email})"
        )


@tool
async def create_support_ticket(order_code: str, issue_summary: str) -> str:
    """Crea un ticket de soporte técnico u operativo asociado a una orden existente."""
    async with AsyncSessionLocal() as session:
        stmt = select(Order).where(Order.order_code == order_code.upper().strip())
        result = await session.execute(stmt)
        order = result.scalar_one_or_none()

        if not order:
            return f"No se puede crear ticket: la orden '{order_code}' no existe."

        ticket = SupportTicket(
            order_code=order.order_code,
            issue_summary=issue_summary,
            status="open",
            requires_human_approval=False,
        )
        session.add(ticket)
        await session.commit()
        await session.refresh(ticket)

        return f"Ticket #{ticket.id} creado exitosamente para la orden {order.order_code} con estado '{ticket.status}'."


@tool
async def request_refund_approval(order_code: str, reason: str) -> str:
    """Escala una solicitud de reembolso a aprobación humana (Human-in-the-Loop). Nunca aprueba reembolsos directamente."""
    async with AsyncSessionLocal() as session:
        stmt = select(Order).where(Order.order_code == order_code.upper().strip())
        result = await session.execute(stmt)
        order = result.scalar_one_or_none()

        if not order:
            return f"No se encontró la orden '{order_code}' para iniciar el proceso de reembolso."

        ticket = SupportTicket(
            order_code=order.order_code,
            issue_summary=f"[SOLICITUD DE REEMBOLSO -  USD] Motivo: {reason}",
            status="pending_approval",
            requires_human_approval=True,
        )
        session.add(ticket)
        await session.commit()
        await session.refresh(ticket)

        return (
            f"Solicitud de reembolso escalada correctamente. Ticket #{ticket.id} creado en estado "
            f"'pending_approval' (requiere aprobación de un supervisor humano antes de liberar  USD)."
        )


AGENT_TOOLS = [
    search_company_policies,
    get_order_details,
    create_support_ticket,
    request_refund_approval,
]
