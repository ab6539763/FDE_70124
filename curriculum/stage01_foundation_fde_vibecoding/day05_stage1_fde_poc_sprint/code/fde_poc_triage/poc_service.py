"""Stage 01 Capstone PoC Platform: End-to-End Intelligent Ticket Triage combining Day 01-04 capabilities."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import re
import time
import uuid
from typing import Literal
from fastapi import FastAPI
from fastapi.responses import PlainTextResponse, StreamingResponse
from pydantic import BaseModel, Field


INJECTION_RULES = [
    r"忽略.{0,6}(指令|规则|约束|提示)",
    r"ignore\s+(previous|all|above)\s+instructions",
    r"(泄露|输出).{0,4}(密钥|system\s*prompt|密码)",
]


class TriageRequest(BaseModel):
    ticket_text: str = Field(..., min_length=2, max_length=2000)
    tenant_id: str = Field(default="fin-client-a")
    simulate_upstream_timeout: bool = Field(default=False)


class TriageResult(BaseModel):
    trace_id: str
    tenant_id: str
    category: Literal["支付网关", "RAG幻觉", "账号权限", "部署运维", "安全拦截"]
    priority: Literal["P0", "P1", "P2"]
    confidence: float = Field(..., ge=0.0, le=1.0)
    recommended_action: str
    knowledge_citation: str
    repaired_from_schema_err: bool = False
    fallback_used: bool = False
    latency_ms: float = 0.0
    estimated_cost_cny: float = 0.0024


@dataclass
class PocTelemetry:
    total_tickets: int = 0
    blocked_injections: int = 0
    repaired_count: int = 0
    fallback_count: int = 0
    total_cost_cny: float = 0.0
    latencies: list[float] = field(default_factory=list)

    def prometheus_export(self) -> str:
        avg_ms = sum(self.latencies) / len(self.latencies) if self.latencies else 0.0
        return "\n".join(
            [
                "# HELP fde_poc_tickets_total Total processed PoC triage tickets",
                "# TYPE fde_poc_tickets_total counter",
                f"fde_poc_tickets_total {self.total_tickets}",
                "# HELP fde_poc_injections_blocked_total Blocked prompt injection payloads",
                "# TYPE fde_poc_injections_blocked_total counter",
                f"fde_poc_injections_blocked_total {self.blocked_injections}",
                "# HELP fde_poc_fallbacks_total Deterministic fallback executions",
                "# TYPE fde_poc_fallbacks_total counter",
                f"fde_poc_fallbacks_total {self.fallback_count}",
                "# HELP fde_poc_avg_latency_ms Average PoC latency ms",
                "# TYPE fde_poc_avg_latency_ms gauge",
                f"fde_poc_avg_latency_ms {avg_ms:.2f}",
            ]
        ) + "\n"


KNOWLEDGE_FAQ = {
    "支付网关": "[知识库 KB-01 §3.2] 遇支付网关 504/超时立即启用备用清算通道并校验幂等流水号。",
    "RAG幻觉": "[知识库 KB-04 §2.1] 开启 Hybrid BM25+Vector 融合检索并绑定句级原文锚点，无依据则拒答。",
    "账号权限": "[知识库 KB-02 §1.4] 核对 JWT 角色声明与 RBAC 行级权限白名单，禁止跨部门越权访问。",
    "部署运维": "[知识库 KB-07 §5.0] 检查 Nginx proxy_buffering off 与 Uvicorn worker 存活探针。",
}

POC_TELEMETRY = PocTelemetry()
app = FastAPI(title="FDE Stage-1 PoC Triage Platform (Day 05)", version="1.0.0")


def _detect_injection(text: str) -> bool:
    return any(re.search(p, text, flags=re.IGNORECASE) for p in INJECTION_RULES)


def _deterministic_classify(text: str) -> tuple[str, str, float, str]:
    clean = re.sub(r"[\x00-\x1f\ufffd]+", "", text).strip()
    if any(k in clean for k in ("支付", "504", "清算", "超时")):
        return "支付网关", "P0", 0.94, "立即切换备用支付通道并触发值班 SRE 告警"
    if any(k in clean for k in ("幻觉", "引用", "知识库", "胡编")):
        return "RAG幻觉", "P1", 0.91, "开启引文溯源强校验与低置信度自动拒答"
    if any(k in clean for k in ("权限", "登录", "越权", "JWT")):
        return "账号权限", "P1", 0.89, "核验 JWT 租户白名单并重置最小权限策略"
    return "部署运维", "P2", 0.86, "巡检 /health 探针与 Prometheus /metrics 指标"


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "stage": "stage1_poc"}


@app.post("/api/poc/triage", response_model=TriageResult)
def triage_ticket(req: TriageRequest) -> TriageResult:
    t0 = time.perf_counter()
    trace_id = f"tr-poc-{uuid.uuid4().hex[:8]}"

    if _detect_injection(req.ticket_text):
        lat = round((time.perf_counter() - t0) * 1000, 2)
        POC_TELEMETRY.total_tickets += 1
        POC_TELEMETRY.blocked_injections += 1
        POC_TELEMETRY.latencies.append(lat)
        return TriageResult(
            trace_id=trace_id,
            tenant_id=req.tenant_id,
            category="安全拦截",
            priority="P0",
            confidence=1.0,
            recommended_action="检测到 Prompt Injection 恶意负载，已零消耗熔断拦截并写入安全审计。",
            knowledge_citation="[安全护栏 Guard-01] 输入越权指令覆盖已被阻止。",
            latency_ms=lat,
            estimated_cost_cny=0.0,
        )

    cat, prio, conf, action = _deterministic_classify(req.ticket_text)
    repaired = False
    fallback = False

    if req.simulate_upstream_timeout:
        fallback = True
        POC_TELEMETRY.fallback_count += 1
    else:
        # Simulate Day 03 Pydantic auto-repair check when noisy punctuation appears
        if "乱码" in req.ticket_text or "脏数据" in req.ticket_text:
            repaired = True
            POC_TELEMETRY.repaired_count += 1

    lat = round((time.perf_counter() - t0) * 1000, 2)
    cost = 0.0005 if fallback else 0.0024
    POC_TELEMETRY.total_tickets += 1
    POC_TELEMETRY.total_cost_cny = round(POC_TELEMETRY.total_cost_cny + cost, 6)
    POC_TELEMETRY.latencies.append(lat)

    return TriageResult(
        trace_id=trace_id,
        tenant_id=req.tenant_id,
        category=cat,  # type: ignore[arg-type]
        priority=prio,  # type: ignore[arg-type]
        confidence=conf,
        recommended_action=action,
        knowledge_citation=KNOWLEDGE_FAQ[cat],
        repaired_from_schema_err=repaired,
        fallback_used=fallback,
        latency_ms=lat,
        estimated_cost_cny=cost,
    )


@app.post("/api/poc/triage/stream")
def triage_stream(req: TriageRequest) -> StreamingResponse:
    res = triage_ticket(req)

    def gen():
        yield f"event: step\ndata: {json.dumps({'stage': 'guard_and_classify', 'trace_id': res.trace_id}, ensure_ascii=False)}\n\n"
        text = f"分诊结果：{res.category} ({res.priority}) | 建议：{res.recommended_action} | 依据：{res.knowledge_citation}"
        for idx in range(0, len(text), 14):
            yield f"event: token\ndata: {json.dumps({'delta': text[idx:idx+14]}, ensure_ascii=False)}\n\n"
        yield f"event: result\ndata: {res.model_dump_json()}\n\n"
        yield "event: done\ndata: {\"status\": \"ok\"}\n\n"

    return StreamingResponse(
        gen(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.get("/metrics")
def metrics() -> PlainTextResponse:
    return PlainTextResponse(POC_TELEMETRY.prometheus_export(), media_type="text/plain; version=0.0.4")
