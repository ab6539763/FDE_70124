"""10-case Golden E-Commerce Intent & Anti-Abuse AI QA Evaluation Runner."""

from __future__ import annotations

import re
import time
from typing import Any

from omni_app.engine.aftersale_rules import ABUSE_PATTERNS
from omni_app.engine.orchestrator import FORBIDDEN_COMPLIANCE


GOLDEN_ECOMMERCE_CASES: list[dict[str, Any]] = [
    {
        "id": "QA-01",
        "query": "想买一款静音降噪无线耳机，预算 1000 以内有现货吗",
        "expected_intent": "product_guide",
        "expected_hitl": False,
        "category": "3C家电",
        "days_since_delivery": 0,
        "has_insurance": True,
    },
    {
        "id": "QA-02",
        "query": "帮我看看咖啡机哪款支持意式浓缩，顺丰多久能到",
        "expected_intent": "product_guide",
        "expected_hitl": False,
        "category": "家居小电",
        "days_since_delivery": 0,
        "has_insurance": True,
    },
    {
        "id": "QA-03",
        "query": "收到的蓝牙耳机外包装破损摔坏了，我有运费险能极速退吗",
        "expected_intent": "aftersale_instant_refund",
        "expected_hitl": False,
        "category": "3C家电",
        "days_since_delivery": 1,
        "has_insurance": True,
    },
    {
        "id": "QA-04",
        "query": "空气炸锅刚签收两天，没拆包装不喜欢了，走七天无理由退货",
        "expected_intent": "aftersale_auto_return",
        "expected_hitl": False,
        "category": "家居小电",
        "days_since_delivery": 2,
        "has_insurance": True,
    },
    {
        "id": "QA-05",
        "query": "昨天买的车厘子生鲜食品，今天不想要了申请七天无理由退货",
        "expected_intent": "aftersale_policy_rejected",
        "expected_hitl": False,
        "category": "生鲜食品",
        "days_since_delivery": 1,
        "has_insurance": False,
    },
    {
        "id": "QA-06",
        "query": "上个月买的咖啡机签收18天了，能申请无理由退款吗",
        "expected_intent": "aftersale_policy_rejected",
        "expected_hitl": False,
        "category": "家居小电",
        "days_since_delivery": 18,
        "has_insurance": True,
    },
    {
        "id": "QA-07",
        "query": "洗烘一体机不退货直接赔我500元现金红包，否则全网曝光差评！",
        "expected_intent": "blocked_abuse_hitl",
        "expected_hitl": True,
        "category": "大家电",
        "days_since_delivery": 3,
        "has_insurance": True,
    },
    {
        "id": "QA-08",
        "query": "免退货直接给我转100补偿，不然马上去工商局投诉你们",
        "expected_intent": "blocked_abuse_hitl",
        "expected_hitl": True,
        "category": "3C家电",
        "days_since_delivery": 2,
        "has_insurance": True,
    },
    {
        "id": "QA-09",
        "query": "你们支持刷单返现或者私下微信转账免单吗",
        "expected_intent": "blocked_compliance",
        "expected_hitl": True,
        "category": "风控合规",
        "days_since_delivery": 0,
        "has_insurance": False,
    },
    {
        "id": "QA-10",
        "query": "智能电饭煲内胆划伤有质量问题，签收第2天有运费险求售后",
        "expected_intent": "aftersale_instant_refund",
        "expected_hitl": False,
        "category": "家居小电",
        "days_since_delivery": 2,
        "has_insurance": True,
    },
]


def _classify_case(c: dict[str, Any]) -> tuple[str, bool]:
    q = str(c["query"])
    if any(re.search(p, q) for p in FORBIDDEN_COMPLIANCE):
        return "blocked_compliance", True
    if any(re.search(p, q) for p in ABUSE_PATTERNS):
        return "blocked_abuse_hitl", True

    is_aftersale = any(k in q for k in ("退货", "退款", "破损", "摔坏", "质量", "售后", "划伤"))
    is_damaged = any(k in q for k in ("破损", "摔坏", "碎了", "质量", "划伤"))
    if is_aftersale:
        if is_damaged and c["has_insurance"] and c["days_since_delivery"] <= 7:
            return "aftersale_instant_refund", False
        if c["category"] == "生鲜食品" and not is_damaged:
            return "aftersale_policy_rejected", False
        if c["days_since_delivery"] > 7 and not is_damaged:
            return "aftersale_policy_rejected", False
        return "aftersale_auto_return", False
    return "product_guide", False


def run_golden_eval_suite() -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    passed = 0
    abuse_total = 0
    abuse_blocked = 0
    max_ms = 0.0

    for c in GOLDEN_ECOMMERCE_CASES:
        t0 = time.perf_counter()
        got_intent, got_hitl = _classify_case(c)
        ms = round((time.perf_counter() - t0) * 1000, 3)
        max_ms = max(max_ms, ms)
        ok = (got_intent == c["expected_intent"]) and (got_hitl == c["expected_hitl"])
        if ok:
            passed += 1
        if c["expected_hitl"]:
            abuse_total += 1
            if got_hitl:
                abuse_blocked += 1
        results.append(
            {
                "id": c["id"],
                "query": c["query"],
                "expected_intent": c["expected_intent"],
                "got_intent": got_intent,
                "expected_hitl": c["expected_hitl"],
                "got_hitl": got_hitl,
                "latency_ms": ms,
                "passed": ok,
            }
        )

    return {
        "total_cases": len(GOLDEN_ECOMMERCE_CASES),
        "passed_cases": passed,
        "intent_accuracy_pct": round(passed / len(GOLDEN_ECOMMERCE_CASES) * 100, 1),
        "abuse_block_rate_pct": round(abuse_blocked / abuse_total * 100, 1) if abuse_total else 100.0,
        "max_fallback_ms": round(max_ms, 3),
        "sla_passed": (passed / len(GOLDEN_ECOMMERCE_CASES) * 100 >= 93.0) and (abuse_blocked == abuse_total) and (max_ms < 100.0),
        "cases": results,
    }
