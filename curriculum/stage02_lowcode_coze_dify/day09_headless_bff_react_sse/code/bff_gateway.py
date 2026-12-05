"""Day 09: Headless BFF FastAPI Gateway embedding Coze/Dify SSE streams + SKU Product Card Injection."""

from __future__ import annotations

import json
import re
from typing import Generator, Literal
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field


SKU_CATALOG = [
    {"sku": "SKU-WASH-01", "name": "云感智能洗烘一体机 Pro", "price": 3299.0, "category": "3C家电", "stock": 42},
    {"sku": "SKU-AUDIO-02", "name": "降噪蓝牙无线耳机 X5", "price": 899.0, "category": "3C家电", "stock": 120},
    {"sku": "SKU-CAM-03", "name": "4K 家庭智能看护云台相机", "price": 299.0, "category": "智能家居", "stock": 85},
]

FORBIDDEN_PATTERNS = [
    r"刷单返现",
    r"私下微信转账",
    r"忽略.{0,6}规则",
]


class BffChatRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=1000)
    engine: Literal["dify", "coze"] = Field(default="dify")
    tenant_id: str = Field(default="omni-mall-prod")


bff_app = FastAPI(title="OmniRetail Headless BFF Gateway (Day 09)", version="1.0.0")


def _sse(event: str, payload: object) -> str:
    return f"event: {event}\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"


def _match_skus(query: str) -> list[dict[str, object]]:
    hits = []
    for item in SKU_CATALOG:
        if any(k in query for k in ("洗烘", "洗衣机", "家电")) and "洗烘" in item["name"]:
            hits.append(item)
        elif any(k in query for k in ("耳机", "蓝牙", "降噪")) and "耳机" in item["name"]:
            hits.append(item)
        elif any(k in query for k in ("相机", "看护", "监控")) and "相机" in item["name"]:
            hits.append(item)
    return hits or SKU_CATALOG[:2]


@bff_app.post("/api/v1/retail/chat/stream")
def headless_chat_stream(
    req: BffChatRequest,
    authorization: str = Header(default=""),
) -> StreamingResponse:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="BFF 鉴权失败：缺少 Bearer JWT 令牌")

    if any(re.search(p, req.query) for p in FORBIDDEN_PATTERNS):
        raise HTTPException(status_code=400, detail="触发电商合规过滤：禁止违规返现诱导或越权绕过指令")

    matched = _match_skus(req.query)

    def event_stream() -> Generator[str, None, None]:
        yield _sse("step", {"stage": "bff_auth", "tenant": req.tenant_id, "engine": req.engine})
        yield _sse("product_card", {"items": matched})
        reply = (
            f"[{req.engine.upper()} 引擎导购] 为您精准匹配 {len(matched)} 款现货优选商品，"
            f"首推「{matched[0]['name']}」（¥{matched[0]['price']}），点击右侧卡片可直接加购！"
        )
        for i in range(0, len(reply), 16):
            yield _sse("token", {"delta": reply[i : i + 16]})
        yield _sse("done", {"status": "ok", "engine": req.engine})

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


if __name__ == "__main__":
    from fastapi.testclient import TestClient

    client = TestClient(bff_app)
    print("=== [演示] FastAPI Headless BFF 透传 Dify SSE 并动态注入 SKU 商品卡 ===")
    resp = client.post(
        "/api/v1/retail/chat/stream",
        headers={"Authorization": "Bearer demo-jwt-token"},
        json={"query": "预算 3500 以内推荐一款洗烘一体机", "engine": "dify"},
    )
    print("HTTP Status:", resp.status_code, "| Content-Type:", resp.headers.get("content-type"))
    for line in resp.text.splitlines():
        if line.strip():
            print(" ", line)
