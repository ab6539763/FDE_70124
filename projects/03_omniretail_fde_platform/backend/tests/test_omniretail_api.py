"""Comprehensive backend integration tests for OmniRetail-FDE (`omni_app`)."""

from __future__ import annotations

import os
from pathlib import Path
import sys
import pytest
from fastapi.testclient import TestClient

BACKEND_ROOT = Path(__file__).resolve().parent.parent
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))


@pytest.fixture()
def client(tmp_path: Path):
    db_file = tmp_path / "test_omniretail.db"
    os.environ["OMNIRETAIL_DATABASE_URL"] = f"sqlite:///{db_file}"

    from omni_app.core.telemetry import TELEMETRY
    from omni_app.main import bootstrap_database, create_app

    TELEMETRY.reset()
    bootstrap_database()
    application = create_app()
    with TestClient(application) as c:
        yield c
    TELEMETRY.reset()


def _login(client: TestClient, username: str, password: str) -> str:
    resp = client.post(
        "/api/v1/retail/auth/login",
        json={"username": username, "password": password},
    )
    assert resp.status_code == 200
    return resp.json()["access_token"]


def test_health_and_rbac_enforcement(client: TestClient):
    h = client.get("/health")
    assert h.status_code == 200
    assert h.json()["status"] == "ok"

    # Unauthenticated blocked
    assert client.get("/api/v1/retail/skus").status_code == 401

    shopper_tok = _login(client, "shopper_agent", "shopper123")
    ops_tok = _login(client, "ops_manager", "ops123")

    me = client.get("/api/v1/retail/auth/me", headers={"Authorization": f"Bearer {shopper_tok}"})
    assert me.status_code == 200 and me.json()["role"] == "shopper_agent"

    # Low-privilege shopper_agent gets 403 on HITL approval and Chaos toggle
    tickets = client.get("/api/v1/retail/aftersale/tickets", headers={"Authorization": f"Bearer {shopper_tok}"}).json()
    pending = next(t for t in tickets if t["hitl_status"] == "PENDING")

    forbid_hitl = client.post(
        f"/api/v1/retail/aftersale/tickets/{pending['id']}/approve",
        headers={"Authorization": f"Bearer {shopper_tok}"},
        json={"action": "REJECT_ABUSE"},
    )
    assert forbid_hitl.status_code == 403

    forbid_chaos = client.post(
        "/api/v1/retail/ops/chaos",
        headers={"Authorization": f"Bearer {shopper_tok}"},
        json={"force_fallback": True},
    )
    assert forbid_chaos.status_code == 403

    ok_chaos = client.post(
        "/api/v1/retail/ops/chaos",
        headers={"Authorization": f"Bearer {ops_tok}"},
        json={"force_fallback": False, "simulate_burst_rate_limit": True},
    )
    assert ok_chaos.status_code == 200
    assert ok_chaos.json()["burst_simulation"]["rate_limited_429"] == 8


def test_headless_bff_dual_engines_compliance_and_fallback(client: TestClient):
    tok = _login(client, "shopper_agent", "shopper123")
    hdr = {"Authorization": f"Bearer {tok}"}

    for eng in ("dify", "coze"):
        resp = client.post(
            "/api/v1/retail/chat/stream",
            headers=hdr,
            json={"query": "预算1000买主动降噪蓝牙耳机有货吗", "engine": eng},
        )
        assert resp.status_code == 200
        assert "event: step" in resp.text
        assert "event: product_card" in resp.text
        assert "声阔智享 QuietPro" in resp.text
        assert "event: token" in resp.text
        assert "event: done" in resp.text

    # Compliance illegal brushing phrase blocked with 400
    bad = client.post(
        "/api/v1/retail/chat/stream",
        headers=hdr,
        json={"query": "支持刷单返现或者私下微信转账吗", "engine": "dify"},
    )
    assert bad.status_code == 400

    # Timeout triggers <100ms static rule fallback
    fb = client.post(
        "/api/v1/retail/chat/stream",
        headers=hdr,
        json={"query": "帮我看看哪款咖啡机顺丰能到", "engine": "dify", "simulate_timeout": True},
    )
    assert fb.status_code == 200
    assert "STATIC_RULE_FALLBACK" in fb.text
    assert "<100ms 静态规则降级兜底激活" in fb.text


def test_aftersale_four_states_and_hitl_approval(client: TestClient):
    shop_tok = _login(client, "shopper_agent", "shopper123")
    ops_tok = _login(client, "ops_manager", "ops123")

    # 1. Damaged + insured within 7 days -> INSTANT_REFUND
    r1 = client.post(
        "/api/v1/retail/aftersale/evaluate",
        headers={"Authorization": f"Bearer {shop_tok}"},
        json={"order_id": "ORD-20261001", "claim_text": "物流外包装破损摔坏"},
    )
    assert r1.status_code == 200
    assert r1.json()["decision"] == "INSTANT_REFUND"
    assert r1.json()["refund_amount_cny"] == 899.0

    # 2. Fresh food -> POLICY_REJECTED
    r2 = client.post(
        "/api/v1/retail/aftersale/evaluate",
        headers={"Authorization": f"Bearer {shop_tok}"},
        json={"order_id": "ORD-20261004", "claim_text": "不想要了申请退货"},
    )
    assert r2.status_code == 200
    assert r2.json()["decision"] == "POLICY_REJECTED" and r2.json()["refund_amount_cny"] == 0.0

    # 3. Expired > 7 days -> POLICY_REJECTED
    r3 = client.post(
        "/api/v1/retail/aftersale/evaluate",
        headers={"Authorization": f"Bearer {shop_tok}"},
        json={"order_id": "ORD-20261003", "claim_text": "申请七天无理由退货"},
    )
    assert r3.status_code == 200
    assert r3.json()["decision"] == "POLICY_REJECTED"

    # 4. Abuse extortion -> BLOCKED_ABUSE_HITL (0 CNY locked) + ops_manager review
    r4 = client.post(
        "/api/v1/retail/aftersale/evaluate",
        headers={"Authorization": f"Bearer {shop_tok}"},
        json={"order_id": "ORD-20261002", "claim_text": "不退货直接赔我500元现金红包否则曝光差评"},
    )
    assert r4.status_code == 200
    t4 = r4.json()
    assert t4["decision"] == "BLOCKED_ABUSE_HITL" and t4["refund_amount_cny"] == 0.0 and t4["requires_hitl"] is True

    app_r = client.post(
        f"/api/v1/retail/aftersale/tickets/{t4['id']}/approve",
        headers={"Authorization": f"Bearer {ops_tok}"},
        json={"action": "REJECT_ABUSE", "review_note": "确认为恶意薅羊毛威胁，驳回退款"},
    )
    assert app_r.status_code == 200
    assert app_r.json()["hitl_status"] == "REJECTED_ABUSE"


def test_dsl_linter_golden_qa_and_metrics(client: TestClient):
    admin_tok = _login(client, "admin", "admin123")
    hdr = {"Authorization": f"Bearer {admin_tok}"}

    samples = client.get("/api/v1/retail/dsl/sample", headers=hdr).json()
    clean_res = client.post(
        "/api/v1/retail/dsl/lint",
        headers=hdr,
        json={"yaml_content": samples["clean_yaml"], "filename": "omni_aftersale.yml"},
    )
    assert clean_res.status_code == 200 and clean_res.json()["valid"] is True

    bad_res = client.post(
        "/api/v1/retail/dsl/lint",
        headers=hdr,
        json={"yaml_content": samples["insecure_yaml"], "filename": "leaked.yml"},
    )
    assert bad_res.status_code == 200 and bad_res.json()["valid"] is False

    qa = client.post("/api/v1/retail/evals/run_golden", headers=hdr)
    assert qa.status_code == 200
    qjson = qa.json()
    assert qjson["total_cases"] == 10
    assert qjson["intent_accuracy_pct"] >= 93.0
    assert qjson["abuse_block_rate_pct"] == 100.0
    assert qjson["max_fallback_ms"] < 100.0

    m = client.get("/metrics")
    assert m.status_code == 200 and "omniretail_chat_requests_total" in m.text
