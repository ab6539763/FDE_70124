"""SQLAlchemy ORM tables for OmniRetail-FDE."""

from __future__ import annotations

from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def _now() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class RetailSku(Base):
    __tablename__ = "retail_skus"

    sku_code: Mapped[str] = mapped_column(String(40), primary_key=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    price_cny: Mapped[float] = mapped_column(Float, nullable=False)
    original_price_cny: Mapped[float] = mapped_column(Float, nullable=False)
    stock: Mapped[int] = mapped_column(Integer, nullable=False, default=50)
    highlights: Mapped[str] = mapped_column(String(240), nullable=False)
    shipping_tag: Mapped[str] = mapped_column(String(80), nullable=False, default="现货顺丰包邮 · 赠运费险")


class RetailOrder(Base):
    __tablename__ = "retail_orders"

    order_id: Mapped[str] = mapped_column(String(40), primary_key=True)
    customer_name: Mapped[str] = mapped_column(String(60), nullable=False)
    sku_code: Mapped[str] = mapped_column(String(40), nullable=False)
    item_name: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    amount_cny: Mapped[float] = mapped_column(Float, nullable=False)
    days_since_delivery: Mapped[int] = mapped_column(Integer, nullable=False)
    has_shipping_insurance: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    order_status: Mapped[str] = mapped_column(String(40), nullable=False, default="已签收")


class AftersaleTicket(Base):
    __tablename__ = "aftersale_tickets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ticket_no: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    order_id: Mapped[str] = mapped_column(String(40), nullable=False)
    item_name: Mapped[str] = mapped_column(String(120), nullable=False)
    claim_text: Mapped[str] = mapped_column(Text, nullable=False)
    decision: Mapped[str] = mapped_column(String(40), nullable=False)
    refund_amount_cny: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    requires_hitl: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    hitl_status: Mapped[str] = mapped_column(String(30), nullable=False, default="AUTO_COMPLETED")  # PENDING | APPROVED_OVERRIDE | REJECTED_ABUSE | AUTO_COMPLETED
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    policy_citation: Mapped[str] = mapped_column(String(180), nullable=False)
    reviewed_by: Mapped[str | None] = mapped_column(String(60), nullable=True)
    review_note: Mapped[str | None] = mapped_column(String(240), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)


class EvalRunRecord(Base):
    __tablename__ = "eval_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_tag: Mapped[str] = mapped_column(String(40), nullable=False)
    total_cases: Mapped[int] = mapped_column(Integer, nullable=False)
    passed_cases: Mapped[int] = mapped_column(Integer, nullable=False)
    intent_accuracy_pct: Mapped[float] = mapped_column(Float, nullable=False)
    abuse_block_rate_pct: Mapped[float] = mapped_column(Float, nullable=False)
    max_fallback_ms: Mapped[float] = mapped_column(Float, nullable=False)
    report_json: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
