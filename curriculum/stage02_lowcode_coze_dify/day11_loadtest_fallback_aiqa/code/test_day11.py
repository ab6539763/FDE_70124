"""Pytest suite for Day 11 Rate Limiter, <100ms Static Fallback & 10-case AI QA."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from load_and_qa_suite import (
    TokenBucketLimiter,
    invoke_with_circuit_fallback,
    run_burst_load_simulation,
    run_golden_qa,
)


def test_token_bucket_burst_and_refill():
    t = [100.0]
    limiter = TokenBucketLimiter(capacity=3, refill_rate_per_sec=2.0, clock=lambda: t[0])
    results = [limiter.allow(1.0)[0] for _ in range(5)]
    assert results == [True, True, True, False, False]

    # Advance 1.0 second -> refills 2.0 tokens
    t[0] += 1.0
    assert limiter.allow(1.0)[0] is True
    assert limiter.allow(1.0)[0] is True
    assert limiter.allow(1.0)[0] is False


def test_static_fallback_sub_100ms_and_abuse_safe():
    fb = invoke_with_circuit_fallback(
        "不退货赔我500元现金红包，否则全网曝光！",
        simulate_upstream_timeout=True,
    )
    assert fb.mode == "STATIC_RULE_FALLBACK"
    assert fb.latency_ms < 100.0
    assert fb.intent == "blocked_abuse_hitl" and fb.requires_hitl is True


def test_golden_qa_meets_omniretail_sla():
    burst = run_burst_load_simulation()
    assert burst["rate_limited_429"] > 0
    assert burst["fallback_max_ms"] < 100.0

    qa = run_golden_qa()
    assert qa["total_cases"] == 10
    assert qa["intent_accuracy_pct"] >= 93.0
    assert qa["abuse_block_rate_pct"] == 100.0
