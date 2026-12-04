"""Unit tests for Day 02 Attention Lab, Context Compression, and AI PMO Gate Checker."""

import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mini_attention_lab import (
    compress_context_with_pins,
    scaled_dot_product_attention,
    simple_bpe_tokenize,
)
from pmo_gate_checker import GateMetrics, WbsTask, compute_critical_path, evaluate_stage_gate


def test_bpe_tokenizer_preserves_domain_terms():
    toks = simple_bpe_tokenize("FDE用VibeCoding搭建Agent系统")
    assert "FDE" in toks
    assert "VibeCoding" in toks
    assert "Agent" in toks


def test_scaled_dot_product_attention_properties():
    rng = np.random.default_rng(7)
    q = rng.normal(size=(5, 4))
    k = rng.normal(size=(5, 4))
    v = rng.normal(size=(5, 6))
    out, weights = scaled_dot_product_attention(q, k, v)
    assert out.shape == (5, 6)
    assert weights.shape == (5, 5)
    assert np.allclose(weights.sum(axis=-1), np.ones(5), atol=1e-6)


def test_context_compression_keeps_pinned_rules():
    pins = ["[红线] 必须返回合法JSON"]
    turns = [f"第{i}轮对话" + "内容" * 30 for i in range(10)]
    res = compress_context_with_pins(pins, turns, max_recent_turns=2)
    assert res.compressed_chars < res.original_chars
    assert res.reduction_ratio > 0.5
    assert "[红线] 必须返回合法JSON" in res.compressed_prompt


def test_pmo_critical_path_and_stage_gates():
    tasks = [
        WbsTask("A", "需求", "PM", 2.0),
        WbsTask("B", "数据", "QA", 4.0, ["A"]),
        WbsTask("C", "编码", "FDE", 2.0, ["A"]),
        WbsTask("D", "集成", "FDE", 3.0, ["B", "C"]),
    ]
    days, path = compute_critical_path(tasks)
    assert days == 9.0
    assert path == ["A", "B", "D"]

    bad_prod = GateMetrics("Prod", 0.89, 0.02, 1500.0, 40, False, False)
    res_bad = evaluate_stage_gate(bad_prod)
    assert res_bad["approved"] is False
    assert len(res_bad["failures"]) >= 4

    good_prod = GateMetrics("Prod", 0.95, 0.005, 950.0, 120, True, True)
    assert evaluate_stage_gate(good_prod)["approved"] is True
