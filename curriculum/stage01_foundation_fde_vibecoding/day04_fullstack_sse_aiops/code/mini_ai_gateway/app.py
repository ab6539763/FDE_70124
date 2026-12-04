"""Day 04 Mini Enterprise AI Gateway: FastAPI SSE Streaming + AIOps Telemetry + Prometheus Metrics."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import time
import uuid
from typing import AsyncGenerator
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse, StreamingResponse
from pydantic import BaseModel, Field


class ChatStreamRequest(BaseModel):
    prompt: str = Field(..., min_length=2, max_length=4000)
    model: str = Field(default="fde-balanced-70b")
    simulate_fault: bool = Field(default=False)


@dataclass
class TelemetryStore:
    total_requests: int = 0
    fallback_count: int = 0
    total_tokens: int = 0
    total_cost_cny: float = 0.0
    latencies_ms: list[float] = field(default_factory=list)
    traces: list[dict[str, object]] = field(default_factory=list)

    def record(
        self,
        trace_id: str,
        path: str,
        model: str,
        ttft_ms: float,
        total_ms: float,
        tokens: int,
        cost_cny: float,
        fallback: bool,
    ) -> None:
        self.total_requests += 1
        if fallback:
            self.fallback_count += 1
        self.total_tokens += tokens
        self.total_cost_cny = round(self.total_cost_cny + cost_cny, 6)
        self.latencies_ms.append(total_ms)
        self.traces.append(
            {
                "trace_id": trace_id,
                "path": path,
                "model": model,
                "ttft_ms": round(ttft_ms, 2),
                "total_ms": round(total_ms, 2),
                "tokens": tokens,
                "cost_cny": cost_cny,
                "fallback": fallback,
            }
        )

    def to_prometheus_text(self) -> str:
        avg_lat = (
            sum(self.latencies_ms) / len(self.latencies_ms)
            if self.latencies_ms
            else 0.0
        )
        lines = [
            "# HELP fde_gateway_requests_total Total requests handled by AI gateway",
            "# TYPE fde_gateway_requests_total counter",
            f"fde_gateway_requests_total {self.total_requests}",
            "# HELP fde_gateway_fallbacks_total Total circuit-breaker fallback responses",
            "# TYPE fde_gateway_fallbacks_total counter",
            f"fde_gateway_fallbacks_total {self.fallback_count}",
            "# HELP fde_gateway_tokens_total Total prompt and completion tokens consumed",
            "# TYPE fde_gateway_tokens_total counter",
            f"fde_gateway_tokens_total {self.total_tokens}",
            "# HELP fde_gateway_cost_cny_total Cumulative estimated LLM spend in CNY",
            "# TYPE fde_gateway_cost_cny_total counter",
            f"fde_gateway_cost_cny_total {self.total_cost_cny:.6f}",
            "# HELP fde_gateway_avg_latency_ms Average request latency in milliseconds",
            "# TYPE fde_gateway_avg_latency_ms gauge",
            f"fde_gateway_avg_latency_ms {avg_lat:.2f}",
        ]
        return "\n".join(lines) + "\n"


STORE = TelemetryStore()

app = FastAPI(title="FDE Mini AI Gateway (Day 04)", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def trace_id_middleware(request: Request, call_next) -> Response:
    trace_id = request.headers.get("X-Trace-ID") or f"tr-{uuid.uuid4().hex[:10]}"
    request.state.trace_id = trace_id
    t0 = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
    response.headers["X-Trace-ID"] = trace_id
    response.headers["X-Process-Time-Ms"] = str(elapsed_ms)
    return response


def _sse_event(event: str, data: dict[str, object]) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "mini_ai_gateway"}


@app.post("/api/chat/stream")
async def chat_stream(req: ChatStreamRequest, request: Request) -> StreamingResponse:
    trace_id: str = getattr(request.state, "trace_id", f"tr-{uuid.uuid4().hex[:10]}")

    async def event_generator() -> AsyncGenerator[str, None]:
        t0 = time.perf_counter()
        yield _sse_event(
            "step",
            {"trace_id": trace_id, "stage": "auth_context", "message": "鉴权通过并组装系统上下文"},
        )

        ttft_ms = 0.0
        fallback = False
        if req.simulate_fault:
            fallback = True
            yield _sse_event(
                "step",
                {
                    "trace_id": trace_id,
                    "stage": "circuit_breaker",
                    "message": "上游返回 429 限流，已自动熔断切换至本地规则降级引擎",
                },
            )
            chunks = [
                "[AIOps 降级响应] ",
                "已捕获上游限流故障，",
                "当前由高可用本地摘要引擎为您继续提供确定性指引。",
            ]
        else:
            yield _sse_event(
                "step",
                {"trace_id": trace_id, "stage": "llm_decode", "message": f"模型 {req.model} 流式推演中"},
            )
            answer = (
                f"针对问题「{req.prompt[:24]}」："
                "前后端采用 Fetch ReadableStream 消费 SSE 多事件协议，"
                "配合 OpenTelemetry TraceID 与 Prometheus 指标即可实现企业级全链路可观测。"
            )
            chunks = [answer[i : i + 12] for i in range(0, len(answer), 12)]

        for idx, chunk in enumerate(chunks):
            if idx == 0:
                ttft_ms = (time.perf_counter() - t0) * 1000
            yield _sse_event("token", {"delta": chunk, "index": idx})

        total_ms = (time.perf_counter() - t0) * 1000
        tok_count = max(12, len(req.prompt) + sum(len(c) for c in chunks))
        cost_cny = round((tok_count / 1000.0) * 0.008, 6)
        STORE.record(
            trace_id=trace_id,
            path="/api/chat/stream",
            model=req.model,
            ttft_ms=ttft_ms,
            total_ms=total_ms,
            tokens=tok_count,
            cost_cny=cost_cny,
            fallback=fallback,
        )
        yield _sse_event(
            "metrics",
            {
                "trace_id": trace_id,
                "ttft_ms": round(ttft_ms, 2),
                "total_ms": round(total_ms, 2),
                "tokens": tok_count,
                "cost_cny": cost_cny,
                "fallback": fallback,
            },
        )
        yield _sse_event("done", {"trace_id": trace_id, "status": "completed"})

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.get("/api/ops/summary")
async def ops_summary() -> dict[str, object]:
    return {
        "total_requests": STORE.total_requests,
        "fallback_count": STORE.fallback_count,
        "total_tokens": STORE.total_tokens,
        "total_cost_cny": STORE.total_cost_cny,
        "recent_traces": STORE.traces[-10:],
    }


@app.get("/metrics")
async def metrics() -> PlainTextResponse:
    return PlainTextResponse(STORE.to_prometheus_text(), media_type="text/plain; version=0.0.4")
