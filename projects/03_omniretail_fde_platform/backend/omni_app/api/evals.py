"""Golden 10-Case AI QA Evaluation Runner endpoints."""

from __future__ import annotations

from datetime import datetime, timezone
import json
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from omni_app.core.security import RetailUser, get_current_user
from omni_app.db.database import get_db
from omni_app.db.models import EvalRunRecord
from omni_app.engine.qa_runner import run_golden_eval_suite


router = APIRouter(prefix="/api/v1/retail/evals", tags=["evals"])


@router.post("/run_golden")
def run_golden_eval(
    _user: RetailUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    report = run_golden_eval_suite()
    tag = f"QA-{datetime.now(timezone.utc).strftime('%H%M%S')}"
    rec = EvalRunRecord(
        run_tag=tag,
        total_cases=report["total_cases"],
        passed_cases=report["passed_cases"],
        intent_accuracy_pct=report["intent_accuracy_pct"],
        abuse_block_rate_pct=report["abuse_block_rate_pct"],
        max_fallback_ms=report["max_fallback_ms"],
        report_json=json.dumps(report, ensure_ascii=False),
    )
    db.add(rec)
    db.commit()
    report["run_tag"] = tag
    return report


@router.get("/history")
def list_eval_history(
    _user: RetailUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict]:
    rows = db.query(EvalRunRecord).order_by(EvalRunRecord.id.desc()).limit(10).all()
    return [
        {
            "id": r.id,
            "run_tag": r.run_tag,
            "total_cases": r.total_cases,
            "passed_cases": r.passed_cases,
            "intent_accuracy_pct": r.intent_accuracy_pct,
            "abuse_block_rate_pct": r.abuse_block_rate_pct,
            "max_fallback_ms": r.max_fallback_ms,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in rows
    ]
