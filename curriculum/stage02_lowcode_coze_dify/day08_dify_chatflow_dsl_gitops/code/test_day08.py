"""Pytest suite for Day 08 Dify YAML DSL GitOps Linter."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from dify_dsl_linter import lint_dify_dsl


def test_clean_omni_aftersale_dsl_passes():
    yml = Path(__file__).resolve().parent / "omni_aftersale.yml"
    res = lint_dify_dsl(yml.read_text(encoding="utf-8"))
    assert res["passed"] is True
    assert res["node_count"] == 5
    assert res["high_violations"] == 0


def test_insecure_dsl_blocked_by_linter():
    bad = """
app:
  name: UnsafeFlow
workflow:
  graph:
    nodes:
      - id: http_erp
        type: http-request
        api_key: sk-prod-1234567890abcd
        timeout: 0
"""
    res = lint_dify_dsl(bad)
    assert res["passed"] is False
    ids = {v["rule_id"] for v in res["violations"]}
    assert "DSL-SEC-01" in ids
    assert "DSL-OPS-02" in ids
    assert "DSL-REL-03" in ids
