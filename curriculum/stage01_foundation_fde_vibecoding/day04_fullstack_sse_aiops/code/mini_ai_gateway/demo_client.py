"""Demo client driving the Day 04 FastAPI SSE Gateway and inspecting AIOps Prometheus metrics."""

from __future__ import annotations

import json
from pathlib import Path
import sys
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent))
from app import app


def parse_multi_event_sse(raw_text: str) -> list[tuple[str, dict[str, object]]]:
    events: list[tuple[str, dict[str, object]]] = []
    cur_event = "message"
    for line in raw_text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("event:"):
            cur_event = line[6:].strip()
        elif line.startswith("data:"):
            payload = json.loads(line[5:].strip())
            events.append((cur_event, payload))
    return events


if __name__ == "__main__":
    client = TestClient(app)
    print("=== [演示 1] 发起正常 SSE 流式请求（带自定义 TraceID） ===")
    resp = client.post(
        "/api/chat/stream",
        headers={"X-Trace-ID": "tr-demo-normal-01"},
        json={"prompt": "请说明 React 前端如何流式解析 FastAPI 多事件 SSE？"},
    )
    print("响应头 X-Trace-ID:", resp.headers.get("X-Trace-ID"))
    evts = parse_multi_event_sse(resp.text)
    tokens = [d["delta"] for e, d in evts if e == "token"]
    print(f"收到事件总数={len(evts)} | 拼接文本={''.join(str(t) for t in tokens)}")

    print("\n=== [演示 2] 注入上游故障，验证 AIOps 熔断降级事件 ===")
    resp_fault = client.post(
        "/api/chat/stream",
        headers={"X-Trace-ID": "tr-demo-fault-02"},
        json={"prompt": "触发上游限流熔断测试", "simulate_fault": True},
    )
    evts_f = parse_multi_event_sse(resp_fault.text)
    metrics_evt = [d for e, d in evts_f if e == "metrics"][0]
    print("故障降级 Metrics:", json.dumps(metrics_evt, ensure_ascii=False))

    print("\n=== [演示 3] 实时 Prometheus /metrics 采集输出 ===")
    prom = client.get("/metrics").text
    print(prom)
