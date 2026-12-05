"""Headless BFF Shopping Copilot SSE Stream & Real SKU Catalog endpoints."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from omni_app.core.config import get_settings
from omni_app.core.rate_limit import get_tenant_limiter
from omni_app.core.security import RetailUser, get_current_user
from omni_app.core.telemetry import TELEMETRY
from omni_app.db.database import get_db
from omni_app.db.models import RetailSku
from omni_app.engine.orchestrator import (
    check_forbidden_compliance,
    match_skus_from_db,
    stream_bff_retail_chat,
)
from omni_app.models.schemas import RetailChatRequest, SkuCardOut


router = APIRouter(prefix="/api/v1/retail", tags=["copilot"])


@router.get("/skus", response_model=list[SkuCardOut])
def list_skus(
    _user: RetailUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[SkuCardOut]:
    rows = db.query(RetailSku).all()
    return [
        SkuCardOut(
            sku_code=r.sku_code,
            name=r.name,
            category=r.category,
            price_cny=r.price_cny,
            original_price_cny=r.original_price_cny,
            stock=r.stock,
            highlights=r.highlights,
            shipping_tag=r.shipping_tag,
        )
        for r in rows
    ]


@router.post("/chat/stream")
def headless_chat_stream(
    req: RetailChatRequest,
    _user: RetailUser = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StreamingResponse:
    tenant_id = get_settings().default_tenant
    limiter = get_tenant_limiter(tenant_id)
    allowed, _rem = limiter.allow(1.0)
    if not allowed:
        TELEMETRY.record_rate_limit()
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="触发租户令牌桶限流（429），请 3 秒后重试或查看备用推荐卡。",
        )

    bad_reason = check_forbidden_compliance(req.query)
    if bad_reason:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=bad_reason)

    matched = match_skus_from_db(db, req.query)
    fallback_active = bool(req.simulate_timeout or TELEMETRY.is_force_fallback())
    gen, latency_ms = stream_bff_retail_chat(
        query=req.query,
        engine=req.engine,
        tenant_id=tenant_id,
        matched_skus=matched,
        fallback_active=fallback_active,
    )
    TELEMETRY.record_chat(latency_ms=latency_ms, used_fallback=fallback_active)

    return StreamingResponse(
        gen,
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
