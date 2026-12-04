"""Pytest suite for Day 04 Fullstack SSE Gateway & AIOps Telemetry."""

import sys
from pathlib import Path
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent))

from app import STORE, app
from demo_client import parse_multi_event_sse


def test_health_and_trace_middleware():
    client = TestClient(app)
    resp = client.get("/health", headers={"X-Trace-ID": "tr-test-001"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
    assert resp.headers["X-Trace-ID"] == "tr-test-001"
    assert float(resp.headers["X-Process-Time-Ms"]) >= 0.0


def test_sse_stream_and_prometheus_metrics():
    STORE.total_requests = 0
    STORE.fallback_count = 0
    STORE.total_tokens = 0
    STORE.total_cost_cny = 0.0
    STORE.latencies_ms.clear()
    STORE.traces.clear()

    client = TestClient(app)
    resp = client.post(
        "/api/chat/stream",
        json={"prompt": "前后端分离 SSE 接口如何对接 OpenTelemetry？"},
    )
    assert resp.status_code == 200
    assert "text/event-stream" in resp.headers["content-type"]

    events = parse_multi_event_sse(resp.text)
    types = [e for e, _ in events]
    assert "step" in types
    assert "token" in types
    assert "metrics" in types
    assert types[-1] == "done"

    # Fault fallback test
    resp_fault = client.post(
        "/api/chat/stream",
        json={"prompt": "降级演练", "simulate_fault": True},
    )
    fault_events = parse_multi_event_sse(resp_fault.text)
    assert any(e == "metrics" and d["fallback"] is True for e, d in fault_events)

    summary = client.get("/api/ops/summary").json()
    assert summary["total_requests"] == 2
    assert summary["fallback_count"] == 1

    prom_text = client.get("/metrics").text
    assert "fde_gateway_requests_total 2" in prom_text
    assert "fde_gateway_fallbacks_total 1" in prom_text
