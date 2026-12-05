"""Pytest suite for Day 07 Coze OpenAPI Plugin and Slot Filling."""

import sys
from pathlib import Path
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent))

from coze_order_plugin import SlotConversationState, plugin_app


def test_slot_filling_then_plugin_call():
    conv = SlotConversationState(user_id="u-101")
    r1 = conv.handle_user_message("帮我看看买的东西")
    assert r1["ready_for_plugin"] is False and r1["missing_slot"] == "order_id"

    r2 = conv.handle_user_message("订单号 ORD-2026-002")
    assert r2["ready_for_plugin"] is False and r2["missing_slot"] == "issue_type"

    r3 = conv.handle_user_message("外壳摔破损了")
    assert r3["ready_for_plugin"] is True

    client = TestClient(plugin_app)
    resp = client.post("/plugins/order-check", json=r3["plugin_payload"])
    assert resp.status_code == 200
    assert resp.json()["order"]["amount_cny"] == 899.0


def test_plugin_security_blocks_cross_user_and_bad_key():
    client = TestClient(plugin_app)
    # Cross-user order query blocked (403)
    forbid = client.post(
        "/plugins/order-check",
        json={"order_id": "ORD-2026-003", "user_id": "u-101", "issue_type": "LOGISTICS"},
    )
    assert forbid.status_code == 403

    # Bad plugin key rejected (401)
    unauth = client.post(
        "/plugins/order-check",
        headers={"X-Plugin-Key": "wrong-key"},
        json={"order_id": "ORD-2026-001", "user_id": "u-101", "issue_type": "LOGISTICS"},
    )
    assert unauth.status_code == 401
