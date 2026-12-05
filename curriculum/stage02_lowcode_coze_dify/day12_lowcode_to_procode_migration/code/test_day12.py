"""Pytest suite for Day 12 Low-Code to Pro-Code Migration Readiness Assessor."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from migration_assessor import WorkflowProfile, assess_migration


def test_simple_workflow_stays_in_lowcode():
    p = WorkflowProfile("MVP_Promo_Bot", 4, 500, 1.0, False, False, 1500.0)
    res = assess_migration(p)
    assert res.recommendation == "KEEP_LOWCODE"
    assert res.debt_score < 35


def test_complex_high_qps_workflow_migrates_to_procode():
    p = WorkflowProfile("Double11_Core_Aftersale", 20, 200000, 75.0, True, True, 200.0)
    res = assess_migration(p)
    assert res.recommendation == "MIGRATE_TO_PROCODE"
    assert res.debt_score >= 65
    assert res.procode_estimated_p95_ms < res.dify_estimated_p95_ms * 0.5
    assert res.monthly_platform_cost_delta_pct < 0
    assert len(res.migration_plan) >= 4
