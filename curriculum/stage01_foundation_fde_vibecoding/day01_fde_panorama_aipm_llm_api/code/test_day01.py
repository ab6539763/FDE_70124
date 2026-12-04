"""Unit tests for Day 01 LLM Gateway and AI PM ROI Calculator."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from llm_gateway import EnterpriseLLMGateway, estimate_tokens, parse_sse_lines
from roi_calculator import RoiInput, evaluate_ai_roi


def test_sse_parser_extracts_content_and_stops_on_done():
    lines = [
        'data: {"choices": [{"delta": {"content": "你好"}}]}',
        "",
        "data: invalid-json",
        'data: {"choices": [{"delta": {"content": "FDE"}}]}',
        "data: [DONE]",
        'data: {"choices": [{"delta": {"content": "不应出现"}}]}',
    ]
    assert list(parse_sse_lines(lines)) == ["你好", "FDE"]


def test_gateway_stream_and_cost_tracking():
    gw = EnterpriseLLMGateway(mode="demo")
    chunks, metrics = gw.stream_chat("金融投研系统可行性分析")
    assert len(chunks) >= 3
    assert "FDE" in "".join(chunks)
    assert metrics.prompt_tokens > 0
    assert metrics.completion_tokens > 0
    assert metrics.estimated_cost_cny > 0
    assert metrics.fallback_triggered is False


def test_gateway_retries_and_recovers():
    gw = EnterpriseLLMGateway(mode="demo", max_retries=2)
    chunks, metrics = gw.stream_chat("重试恢复测试", simulate_transient_failures=2)
    assert metrics.retries == 2
    assert metrics.fallback_triggered is False
    assert len(chunks) > 0


def test_gateway_circuit_breaker_fallback():
    gw = EnterpriseLLMGateway(mode="demo", max_retries=1)
    chunks, metrics = gw.stream_chat("熔断降级测试", simulate_transient_failures=5)
    assert metrics.fallback_triggered is True
    assert "熔断降级响应" in "".join(chunks)


def test_ai_pm_roi_evaluation():
    report = evaluate_ai_roi(
        RoiInput(
            scenario_name="金融合规模板初审",
            daily_requests=1000,
            avg_prompt_tokens=2000,
            avg_completion_tokens=500,
            minutes_saved_per_request=5.0,
            labor_cost_per_hour_cny=150.0,
            implementation_cost_cny=150_000.0,
        )
    )
    assert report.annual_labor_savings_cny > report.annual_token_cost_cny
    assert report.roi_percent > 100.0
    assert "P0" in report.recommendation
    assert estimate_tokens("测试中英文混合 Token") >= 5
