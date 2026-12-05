"""Pytest suite for Day 09 Headless BFF SSE Gateway."""

import sys
from pathlib import Path
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bff_gateway import bff_app


def test_bff_auth_and_sensitive_filter():
    client = TestClient(bff_app)
    no_auth = client.post("/api/v1/retail/chat/stream", json={"query": "推荐耳机"})
    assert no_auth.status_code == 401

    bad_word = client.post(
        "/api/v1/retail/chat/stream",
        headers={"Authorization": "Bearer ok-token"},
        json={"query": "加微信私下微信转账有刷单返现吗？"},
    )
    assert bad_word.status_code == 400


def test_bff_sse_injects_product_cards_for_dify_and_coze():
    client = TestClient(bff_app)
    for engine in ("dify", "coze"):
        resp = client.post(
            "/api/v1/retail/chat/stream",
            headers={"Authorization": "Bearer ok-token"},
            json={"query": "想买一款无线降噪耳机", "engine": engine},
        )
        assert resp.status_code == 200
        assert "event: step" in resp.text
        assert "event: product_card" in resp.text
        assert "降噪蓝牙无线耳机" in resp.text
        assert "event: token" in resp.text
        assert "event: done" in resp.text
