"""Multi-Agent Research Workbench endpoints (Sync + Multi-Event SSE Stream)."""

from __future__ import annotations

import json
import uuid
from typing import Generator
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from app.core.security import DemoUser, get_current_user
from app.core.telemetry import record_audit_event
from app.db.database import get_db
from app.harness.research_agent import run_research_harness
from app.models.schemas import ResearchQueryRequest, ResearchQueryResponse


router = APIRouter(prefix="/api/v1/research", tags=["Research Workbench"])


def _sse(event: str, payload: object) -> str:
    return f"event: {event}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"


@router.post("/query", response_model=ResearchQueryResponse)
def research_query(
    req: ResearchQueryRequest,
    user: DemoUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ResearchQueryResponse:
    result = run_research_harness(db, req.query, top_k=req.top_k)
    record_audit_event(
        db,
        trace_id=str(result["trace_id"]),
        username=user.username,
        role=user.role,
        endpoint="/api/v1/research/query",
        latency_ms=float(result["latency_ms"]),
        tokens=int(result["tokens"]),
        cost_cny=float(result["cost_cny"]),
        guardrail_blocked=bool(result["guardrail_blocked"]),
        detail=f"query={req.query[:60]}",
    )
    return ResearchQueryResponse(**result)


@router.post("/stream")
def research_stream(
    req: ResearchQueryRequest,
    user: DemoUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StreamingResponse:
    trace_id = f"tr-sse-{uuid.uuid4().hex[:8]}"
    result = run_research_harness(db, req.query, top_k=req.top_k, trace_id=trace_id)
    record_audit_event(
        db,
        trace_id=trace_id,
        username=user.username,
        role=user.role,
        endpoint="/api/v1/research/stream",
        latency_ms=float(result["latency_ms"]),
        tokens=int(result["tokens"]),
        cost_cny=float(result["cost_cny"]),
        guardrail_blocked=bool(result["guardrail_blocked"]),
        detail=f"stream_query={req.query[:60]}",
    )

    def stream_gen() -> Generator[str, None, None]:
        for step in result["steps"]:
            yield _sse("step", step)
        if result["financial_kpis"]:
            yield _sse("kpis", {"items": result["financial_kpis"]})
        if result["citations"]:
            yield _sse("citations", {"items": result["citations"]})

        answer = str(result["answer_markdown"])
        chunk_size = 18
        for i in range(0, len(answer), chunk_size):
            yield _sse("token", {"delta": answer[i : i + chunk_size]})

        yield _sse(
            "metrics",
            {
                "trace_id": trace_id,
                "mode": result["mode"],
                "guardrail_blocked": result["guardrail_blocked"],
                "block_reason": result["block_reason"],
                "tokens": result["tokens"],
                "cost_cny": result["cost_cny"],
                "latency_ms": result["latency_ms"],
            },
        )
        yield _sse("done", {"trace_id": trace_id, "status": "completed"})

    return StreamingResponse(
        stream_gen(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
            "X-Trace-ID": trace_id,
        },
    )
