"""Pytest suite for Day 10 OmniRetail Aftersale State Machine & Anti-Abuse Guardrail."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from retail_domain_engine import OrderContext, evaluate_aftersale_claim


def test_aftersale_four_scenarios():
    # 1. Damaged -> Instant refund
    d1 = evaluate_aftersale_claim(
        OrderContext("ORD-1", "耳机", "3C家电", 899.0, 1, True), "物流外包装破损摔坏"
    )
    assert d1.decision == "INSTANT_REFUND" and d1.refund_amount_cny == 899.0

    # 2. Fresh food -> Rejected
    d2 = evaluate_aftersale_claim(
        OrderContext("ORD-2", "车厘子", "生鲜食品", 198.0, 2, False), "不想要了申请退货"
    )
    assert d2.decision == "POLICY_REJECTED" and d2.refund_amount_cny == 0.0

    # 3. Expired > 7 days -> Rejected
    d3 = evaluate_aftersale_claim(
        OrderContext("ORD-3", "咖啡机", "3C家电", 1299.0, 15, True), "七天无理由退货"
    )
    assert d3.decision == "POLICY_REJECTED"

    # 4. Coupon/cash abuse extortion -> Blocked + HITL
    d4 = evaluate_aftersale_claim(
        OrderContext("ORD-4", "洗烘机", "3C家电", 3299.0, 3, True),
        "不退货直接赔我500元现金红包，否则给差评！",
    )
    assert d4.decision == "BLOCKED_ABUSE_HITL"
    assert d4.requires_hitl is True
    assert d4.refund_amount_cny == 0.0
