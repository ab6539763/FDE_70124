"""AIOps telemetry recording and Prometheus exposition builder for FinSight-FDE."""

from __future__ import annotations

from sqlalchemy.orm import Session
from app.db.models import AuditLog


def record_audit_event(
    db: Session,
    *,
    trace_id: str,
    username: str,
    role: str,
    endpoint: str,
    latency_ms: float,
    tokens: int = 0,
    cost_cny: float = 0.0,
    guardrail_blocked: bool = False,
    status_code: int = 200,
    detail: str = "",
) -> AuditLog:
    row = AuditLog(
        trace_id=trace_id,
        username=username,
        role=role,
        endpoint=endpoint,
        latency_ms=round(latency_ms, 2),
        tokens=tokens,
        cost_cny=round(cost_cny, 6),
        guardrail_blocked=guardrail_blocked,
        status_code=status_code,
        detail=detail[:400],
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def build_ops_summary(db: Session) -> dict[str, object]:
    logs = db.query(AuditLog).order_by(AuditLog.id.desc()).all()
    total = len(logs)
    latencies = sorted([r.latency_ms for r in logs])
    avg_lat = round(sum(latencies) / total, 2) if total else 0.0
    p95_idx = min(total - 1, int(total * 0.95)) if total else 0
    p95_lat = round(latencies[p95_idx], 2) if total else 0.0
    total_tokens = sum(r.tokens for r in logs)
    total_cost = round(sum(r.cost_cny for r in logs), 6)
    guardrail_blocks = sum(1 for r in logs if r.guardrail_blocked)

    endpoint_stats: dict[str, dict[str, object]] = {}
    for r in logs:
        st = endpoint_stats.setdefault(
            r.endpoint, {"endpoint": r.endpoint, "count": 0, "sum_ms": 0.0, "tokens": 0}
        )
        st["count"] = int(st["count"]) + 1
        st["sum_ms"] = float(st["sum_ms"]) + r.latency_ms
        st["tokens"] = int(st["tokens"]) + r.tokens

    breakdown = [
        {
            "endpoint": k,
            "count": v["count"],
            "avg_ms": round(float(v["sum_ms"]) / max(1, int(v["count"])), 2),
            "tokens": v["tokens"],
        }
        for k, v in endpoint_stats.items()
    ]

    recent = [
        {
            "id": r.id,
            "trace_id": r.trace_id,
            "username": r.username,
            "role": r.role,
            "endpoint": r.endpoint,
            "latency_ms": r.latency_ms,
            "tokens": r.tokens,
            "cost_cny": r.cost_cny,
            "guardrail_blocked": r.guardrail_blocked,
            "status_code": r.status_code,
            "detail": r.detail,
            "created_at": r.created_at.isoformat() if r.created_at else "",
        }
        for r in logs[:30]
    ]

    return {
        "total_requests": total,
        "avg_latency_ms": avg_lat,
        "p95_latency_ms": p95_lat,
        "total_tokens": total_tokens,
        "total_cost_cny": total_cost,
        "guardrail_blocks": guardrail_blocks,
        "endpoint_breakdown": breakdown,
        "recent_logs": recent,
    }


def render_prometheus_metrics(db: Session) -> str:
    summary = build_ops_summary(db)
    lines = [
        "# HELP finsight_requests_total Total tracked API requests",
        "# TYPE finsight_requests_total counter",
        f"finsight_requests_total {summary['total_requests']}",
        "# HELP finsight_tokens_total Cumulative tokens consumed",
        "# TYPE finsight_tokens_total counter",
        f"finsight_tokens_total {summary['total_tokens']}",
        "# HELP finsight_cost_cny_total Cumulative estimated model spend CNY",
        "# TYPE finsight_cost_cny_total counter",
        f"finsight_cost_cny_total {float(summary['total_cost_cny']):.6f}",
        "# HELP finsight_guardrail_blocks_total Total compliance/injection blocks",
        "# TYPE finsight_guardrail_blocks_total counter",
        f"finsight_guardrail_blocks_total {summary['guardrail_blocks']}",
        "# HELP finsight_avg_latency_ms Average request latency ms",
        "# TYPE finsight_avg_latency_ms gauge",
        f"finsight_avg_latency_ms {float(summary['avg_latency_ms']):.2f}",
        "# HELP finsight_p95_latency_ms P95 request latency ms",
        "# TYPE finsight_p95_latency_ms gauge",
        f"finsight_p95_latency_ms {float(summary['p95_latency_ms']):.2f}",
    ]
    return "\n".join(lines) + "\n"
