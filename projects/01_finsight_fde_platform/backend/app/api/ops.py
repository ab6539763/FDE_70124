"""AIOps Observability, Audit Log, and Prometheus Metrics endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.core.security import DemoUser, get_current_user
from app.core.telemetry import build_ops_summary, render_prometheus_metrics
from app.db.database import get_db


router = APIRouter(tags=["AIOps Monitor"])


@router.get("/api/v1/ops/summary")
def ops_summary(
    user: DemoUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    return build_ops_summary(db)


@router.get("/metrics")
def prometheus_metrics(db: Session = Depends(get_db)) -> PlainTextResponse:
    return PlainTextResponse(
        render_prometheus_metrics(db), media_type="text/plain; version=0.0.4"
    )
