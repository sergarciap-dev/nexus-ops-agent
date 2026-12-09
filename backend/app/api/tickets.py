from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Order, SupportTicket
from app.db.session import get_db

router = APIRouter(prefix="/api/v1/tickets", tags=["Human-in-the-Loop"])


class TicketResponse(BaseModel):
    id: int
    order_code: str
    issue_summary: str
    status: str
    requires_human_approval: bool

    class Config:
        from_attributes = True


class ReviewRequest(BaseModel):
    decision: Literal["approved", "rejected"]
    reviewer_note: str | None = None


@router.get("", response_model=list[TicketResponse])
async def list_tickets(status: str | None = None, db: AsyncSession = Depends(get_db)):
    stmt = select(SupportTicket).order_by(SupportTicket.id.desc())
    if status:
        stmt = stmt.where(SupportTicket.status == status)
    result = await db.execute(stmt)
    return result.scalars().all()


@router.post("/{ticket_id}/review", response_model=TicketResponse)
async def review_ticket(ticket_id: int, payload: ReviewRequest, db: AsyncSession = Depends(get_db)):
    stmt = select(SupportTicket).where(SupportTicket.id == ticket_id)
    result = await db.execute(stmt)
    ticket = result.scalar_one_or_none()

    if not ticket:
        raise HTTPException(status_code=404, detail=f"Ticket #{ticket_id} no encontrado.")

    if ticket.status != "pending_approval":
        raise HTTPException(status_code=400, detail=f"El ticket #{ticket_id} no está pendiente de aprobación (estado actual: {ticket.status}).")

    ticket.status = payload.decision
    ticket.requires_human_approval = False
    if payload.reviewer_note:
        ticket.issue_summary += f" | [Revisión supervisor: {payload.reviewer_note}]"

    # Si el supervisor aprueba el reembolso, actualizamos la orden a 'refunded'
    if payload.decision == "approved":
        order_stmt = select(Order).where(Order.order_code == ticket.order_code)
        order_res = await db.execute(order_stmt)
        order = order_res.scalar_one_or_none()
        if order:
            order.status = "refunded"

    await db.commit()
    await db.refresh(ticket)
    return ticket
