"""SQLAlchemy ORM models for FinSight-FDE."""

from __future__ import annotations

from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import declarative_base


Base = declarative_base()


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class KnowledgeDocument(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    doc_code = Column(String(64), unique=True, nullable=False, index=True)
    title = Column(String(200), nullable=False)
    category = Column(String(64), nullable=False)
    section = Column(String(120), nullable=False)
    page_ref = Column(String(40), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow)


class RiskAudit(Base):
    __tablename__ = "risk_audits"

    id = Column(Integer, primary_key=True, index=True)
    submitted_by = Column(String(64), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    overall_level = Column(String(20), nullable=False)  # HIGH | MEDIUM | LOW | PASS
    findings_json = Column(Text, nullable=False)
    hitl_status = Column(String(20), default="PENDING", nullable=False)  # PENDING | APPROVED | REJECTED
    reviewer = Column(String(64), default="")
    review_note = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), default=_utcnow)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)


class EvalRun(Base):
    __tablename__ = "eval_runs"

    id = Column(Integer, primary_key=True, index=True)
    run_by = Column(String(64), nullable=False)
    total_cases = Column(Integer, nullable=False)
    faithfulness = Column(Float, nullable=False)
    citation_accuracy = Column(Float, nullable=False)
    risk_recall = Column(Float, nullable=False)
    guardrail_pass_rate = Column(Float, nullable=False)
    avg_latency_ms = Column(Float, nullable=False)
    gate_passed = Column(Boolean, nullable=False)
    details_json = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    trace_id = Column(String(64), index=True, nullable=False)
    username = Column(String(64), nullable=False)
    role = Column(String(32), nullable=False)
    endpoint = Column(String(120), nullable=False)
    latency_ms = Column(Float, nullable=False)
    tokens = Column(Integer, default=0)
    cost_cny = Column(Float, default=0.0)
    guardrail_blocked = Column(Boolean, default=False)
    status_code = Column(Integer, default=200)
    detail = Column(String(400), default="")
    created_at = Column(DateTime(timezone=True), default=_utcnow)
