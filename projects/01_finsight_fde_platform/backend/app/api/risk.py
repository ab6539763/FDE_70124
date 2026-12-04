"""Compliance Risk Audit Center endpoints with HITL (Human-in-the-Loop) RBAC approval."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import time
import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import DemoUser, get_current_user, require_roles
from app.core.telemetry import record_audit_event
from app.db.database import get_db
from app.db.models import RiskAudit
from app.harness.guardrails import scan_compliance_redlines
from app.models.schemas import RiskDecisionRequest, RiskScanRequest


router = APIRouter(prefix="/api/v1/risk", tags=["Compliance Risk Audit"])


def _serialize_audit(row: RiskAudit) -> dict[str, object]:
    return {
        "id": row.id,
        "submitted_by": row.submitted_by,
        "title": row.title,
        "content": row.content,
        "overall_level": row.overall_level,
        "findings": json.loads(row.findings_json),
        "hitl_status": row.hitl_status,
        "reviewer": row.reviewer,
        "review_note": row.review_note,
        "created_at": row.created_at.isoformat() if row.created_at else "",
        "reviewed_at": row.reviewed_at.isoformat() if row.reviewed_at else "",
    }


@router.post("/scan")
def scan_document_risk(
    req: RiskScanRequest,
    user: DemoUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    t0 = time.perf_counter()
    overall, findings = scan_compliance_redlines(req.content)
    row = RiskAudit(
        submitted_by=user.username,
        title=req.title,
        content=req.content,
        overall_level=overall,
        findings_json=json.dumps(findings, ensure_ascii=False),
        hitl_status="PENDING" if findings else "APPROVED",
        reviewer="" if findings else "auto_policy_pass",
        review_note="" if findings else "未命中金融违规红线，自动放行",
    )
    db.add(row)
    db.commit()
    db.refresh(row)

    lat = round((time.perf_counter() - t0) * 1000, 2)
    record_audit_event(
        db,
        trace_id=f"tr-risk-{uuid.uuid4().hex[:8]}",
        username=user.username,
        role=user.role,
        endpoint="/api/v1/risk/scan",
        latency_ms=lat,
        guardrail_blocked=(overall == "HIGH"),
        detail=f"risk_audit_id={row.id}, level={overall}, hits={len(findings)}",
    )
    return _serialize_audit(row)


@router.get("/audits")
def list_audits(
    user: DemoUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, object]]:
    rows = db.query(RiskAudit).order_by(RiskAudit.id.desc()).limit(25).all()
    return [_serialize_audit(r) for r in rows]


@router.post("/audits/{audit_id}/decision")
def decide_audit(
    audit_id: int,
    req: RiskDecisionRequest,
    user: DemoUser = Depends(require_roles("risk_officer", "admin")),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    t0 = time.perf_counter()
    row = db.query(RiskAudit).filter(RiskAudit.id == audit_id).first()
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="审查记录不存在")

    row.hitl_status = req.decision
    row.reviewer = user.username
    row.review_note = req.review_note
    row.reviewed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(row)

    lat = round((time.perf_counter() - t0) * 1000, 2)
    record_audit_event(
        db,
        trace_id=f"tr-hitl-{uuid.uuid4().hex[:8]}",
        username=user.username,
        role=user.role,
        endpoint=f"/api/v1/risk/audits/{audit_id}/decision",
        latency_ms=lat,
        detail=f"decision={req.decision}, note={req.review_note[:80]}",
    )
    return _serialize_audit(row)
