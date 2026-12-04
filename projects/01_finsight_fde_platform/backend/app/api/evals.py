"""AI QA Golden Evaluation endpoints."""

from __future__ import annotations

import json
import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import DemoUser, get_current_user
from app.core.telemetry import record_audit_event
from app.db.database import get_db
from app.db.models import EvalRun
from app.evals.qa_runner import execute_golden_eval


router = APIRouter(prefix="/api/v1/evals", tags=["AI QA Evaluation Lab"])


@router.post("/run")
def run_golden_evaluation(
    user: DemoUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    result = execute_golden_eval(db, run_by=user.username)
    record_audit_event(
        db,
        trace_id=f"tr-eval-{uuid.uuid4().hex[:8]}",
        username=user.username,
        role=user.role,
        endpoint="/api/v1/evals/run",
        latency_ms=float(result["total_duration_ms"]),
        detail=f"run_id={result['run_id']}, gate_passed={result['gate_passed']}",
    )
    return result


@router.get("/history")
def list_eval_history(
    user: DemoUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict[str, object]]:
    rows = db.query(EvalRun).order_by(EvalRun.id.desc()).limit(15).all()
    return [
        {
            "run_id": r.id,
            "run_by": r.run_by,
            "total_cases": r.total_cases,
            "faithfulness": r.faithfulness,
            "citation_accuracy": r.citation_accuracy,
            "risk_recall": r.risk_recall,
            "guardrail_pass_rate": r.guardrail_pass_rate,
            "avg_latency_ms": r.avg_latency_ms,
            "gate_passed": r.gate_passed,
            "cases": json.loads(r.details_json),
            "created_at": r.created_at.isoformat() if r.created_at else "",
        }
        for r in rows
    ]
