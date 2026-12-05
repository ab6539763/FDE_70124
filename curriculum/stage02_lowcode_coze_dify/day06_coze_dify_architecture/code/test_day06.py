"""Pytest suite for Day 06 Coze + Dify Architecture & Decision Evaluator."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from coze_dify_client import (
    ArchitectureDecisionInput,
    UnifiedLowCodeClient,
    recommend_orchestration,
)


def test_unified_client_dify_and_coze():
    client = UnifiedLowCodeClient()
    d = client.invoke("dify", "破损退货怎么处理？")
    assert d.engine == "dify"
    assert d.intent == "售后定责"
    assert len(d.answer_chunks) >= 2

    c = client.invoke("coze", "查询订单物流信息")
    assert c.engine == "coze"
    assert c.intent == "订单查询"
    assert "OpenAPIPlugin(order_check)" in c.dsl_node_trace


def test_architecture_decision_tree():
    r1 = recommend_orchestration(ArchitectureDecisionInput("抖音小店导购", 5, True, False, False))
    assert "Coze" in r1["recommended_stack"]

    r2 = recommend_orchestration(ArchitectureDecisionInput("私有内网客服", 7, False, True, False))
    assert "Dify" in r2["recommended_stack"]

    r3 = recommend_orchestration(ArchitectureDecisionInput("涉密行级权限", 30, False, True, True))
    assert "Pro-Code" in r3["recommended_stack"]
