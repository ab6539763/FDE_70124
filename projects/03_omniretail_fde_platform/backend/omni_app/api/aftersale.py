"""Aftersale 4-state Rule Evaluation & RBAC HITL Approval endpoints."""

from __future__ import annotations

from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from omni_app.core.security import RetailUser, get_current_user, require_roles
from omni_app.core.telemetry import TELEMETRY
from omni_app.db.database import get_db
from omni_app.db.models import AftersaleTicket, RetailOrder
from omni_app.engine.aftersale_rules import OrderContext, evaluate_aftersale_claim
from omni_app.models.schemas import (
    AftersaleApproveRequest,
    AftersaleEvaluateRequest,
    AftersaleTicketOut,
    OrderOut,
)


router = APIRouter(prefix="/api/v1/retail", tags=["aftersale"])


def _to_ticket_out(t: AftersaleTicket) -> AftersaleTicketOut:
    return AftersaleTicketOut(
        id=t.id,
        ticket_no=t.ticket_no,
        order_id=t.order_id,
        item_name=t.item_name,
        claim_text=t.claim_text,
        decision=t.decision,
        refund_amount_cny=t.refund_amount_cny,
        requires_hitl=t.requires_hitl,
        hitl_status=t.hitl_status,
        reason=t.reason,
        policy_citation=t.policy_citation,
        reviewed_by=t.reviewed_by,
        review_note=t.review_note,
        created_at=t.created_at,
    )


@router.get("/orders", response_model=list[OrderOut])
def list_orders(
    _user: RetailUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[OrderOut]:
    rows = db.query(RetailOrder).order_by(RetailOrder.order_id.asc()).all()
    return [
        OrderOut(
            order_id=r.order_id,
            customer_name=r.customer_name,
            sku_code=r.sku_code,
            item_name=r.item_name,
            category=r.category,
            amount_cny=r.amount_cny,
            days_since_delivery=r.days_since_delivery,
            has_shipping_insurance=r.has_shipping_insurance,
            order_status=r.order_status,
        )
        for r in rows
    ]


@router.get("/aftersale/tickets", response_model=list[AftersaleTicketOut])
def list_tickets(
    _user: RetailUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[AftersaleTicketOut]:
    rows = db.query(AftersaleTicket).order_by(AftersaleTicket.id.desc()).all()
    return [_to_ticket_out(r) for r in rows]


@router.post("/aftersale/evaluate", response_model=AftersaleTicketOut)
def evaluate_claim(
    req: AftersaleEvaluateRequest,
    user: RetailUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AftersaleTicketOut:
    order = db.query(RetailOrder).filter(RetailOrder.order_id == req.order_id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"未找到订单 {req.order_id}")

    ctx = OrderContext(
        order_id=order.order_id,
        item_name=order.item_name,
        category=order.category,
        amount_cny=order.amount_cny,
        days_since_delivery=order.days_since_delivery,
        has_shipping_insurance=order.has_shipping_insurance,
    )
    decision = evaluate_aftersale_claim(ctx, req.claim_text)
    next_seq = db.query(AftersaleTicket).count() + 1
    ticket_no = f"AS-{datetime.now(timezone.utc).strftime('%Y')}-{next_seq:04d}-{user.username[:3].upper()}"

    ticket = AftersaleTicket(
        ticket_no=ticket_no,
        order_id=order.order_id,
        item_name=order.item_name,
        claim_text=req.claim_text,
        decision=decision.decision,
        refund_amount_cny=decision.refund_amount_cny,
        requires_hitl=decision.requires_hitl,
        hitl_status="PENDING" if decision.requires_hitl else "AUTO_COMPLETED",
        reason=decision.reason,
        policy_citation=decision.policy_citation,
        reviewed_by=None if decision.requires_hitl else "system_fsm",
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)

    TELEMETRY.record_aftersale(
        abuse_blocked=(decision.decision == "BLOCKED_ABUSE_HITL"),
        prevented_cny=order.amount_cny if decision.decision == "BLOCKED_ABUSE_HITL" else 0.0,
    )
    return _to_ticket_out(ticket)


@router.post("/aftersale/tickets/{ticket_id}/approve", response_model=AftersaleTicketOut)
def approve_or_reject_ticket(
    ticket_id: int,
    req: AftersaleApproveRequest,
    manager: RetailUser = Depends(require_roles("ops_manager", "admin")),
    db: Session = Depends(get_db),
) -> AftersaleTicketOut:
    ticket = db.query(AftersaleTicket).filter(AftersaleTicket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"工单 ID {ticket_id} 不存在")

    if req.action == "APPROVE_OVERRIDE":
        ticket.hitl_status = "APPROVED_OVERRIDE"
        ticket.refund_amount_cny = round(max(0.0, req.override_amount_cny), 2)
    else:
        ticket.hitl_status = "REJECTED_ABUSE"
        ticket.refund_amount_cny = 0.0

    ticket.reviewed_by = manager.username
    ticket.review_note = req.review_note
    db.commit()
    db.refresh(ticket)
    return _to_ticket_out(ticket)
