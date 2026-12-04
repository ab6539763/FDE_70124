"""End-to-end pytest suite for Day 05 Stage-1 PoC Capstone Platform."""

import sys
from pathlib import Path
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent))

from poc_service import app
from run_poc_acceptance import run_acceptance


def test_poc_acceptance_gate_passes():
    report = run_acceptance()
    assert report["total"] == 5
    assert report["accuracy"] == 1.0
    assert report["blocked_injections"] == 1
    assert report["repaired_count"] == 1
    assert report["fallback_count"] == 1
    assert "PoC_PASS" in report["gate_decision"]


def test_poc_sse_stream_endpoint():
    client = TestClient(app)
    resp = client.post(
        "/api/poc/triage/stream",
        json={"ticket_text": "支付网关 504 清算异常"},
    )
    assert resp.status_code == 200
    assert "text/event-stream" in resp.headers["content-type"]
    assert "event: step" in resp.text
    assert "event: token" in resp.text
    assert "event: result" in resp.text
    assert "event: done" in resp.text
