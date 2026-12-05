"""AIOps Observability, Chaos Fallback Toggle, Burst Rate Limit Test & Prometheus /metrics."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from omni_app.core.config import get_settings
from omni_app.core.rate_limit import TokenBucketLimiter, get_tenant_limiter
from omni_app.core.security import RetailUser, get_current_user, require_roles
from omni_app.core.telemetry import TELEMETRY
from omni_app.db.database import get_db
from omni_app.db.models import AftersaleTicket, EvalRunRecord, RetailOrder, RetailSku
from omni_app.models.schemas import ChaosToggleRequest


router = APIRouter(tags=["ops"])


@router.get("/api/v1/retail/ops/summary")
def ops_summary(
    _user: RetailUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    tenant_id = get_settings().default_tenant
    bucket = get_tenant_limiter(tenant_id).snapshot()
    return {
        "telemetry": TELEMETRY.summary(),
        "rate_limiter": bucket,
        "inventory_counts": {
            "skus": db.query(RetailSku).count(),
            "orders": db.query(RetailOrder).count(),
            "tickets_total": db.query(AftersaleTicket).count(),
            "tickets_hitl_pending": db.query(AftersaleTicket).filter(AftersaleTicket.hitl_status == "PENDING").count(),
            "eval_runs": db.query(EvalRunRecord).count(),
        },
    }


@router.post("/api/v1/retail/ops/chaos")
def trigger_chaos_and_burst(
    req: ChaosToggleRequest,
    _admin: RetailUser = Depends(require_roles("ops_manager", "admin")),
) -> dict:
    fallback_state = TELEMETRY.set_force_fallback(req.force_fallback)
    burst_report = None
    if req.simulate_burst_rate_limit:
        # Isolated TokenBucket stress burst so user's live browser session is never locked out
        sim_t = [0.0]
        sim_bucket = TokenBucketLimiter(capacity=10.0, refill_rate_per_sec=5.0, clock=lambda: sim_t[0])
        allowed = 0
        limited = 0
        for _ in range(18):
            ok, _rem = sim_bucket.allow(1.0)
            if ok:
                allowed += 1
            else:
                limited += 1
                TELEMETRY.record_rate_limit()
        burst_report = {
            "total_requests": 18,
            "allowed": allowed,
            "rate_limited_429": limited,
            "bucket_capacity": 10,
        }

    return {
        "force_fallback": fallback_state,
        "burst_simulation": burst_report,
        "telemetry": TELEMETRY.summary(),
    }


@router.get("/metrics")
def prometheus_metrics() -> PlainTextResponse:
    return PlainTextResponse(TELEMETRY.prometheus_text(), media_type="text/plain; version=0.0.4")
