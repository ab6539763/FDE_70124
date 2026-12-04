"""AI PMO WBS Critical Path Calculator & PoC -> Pilot -> Prod Stage-Gate Validator."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
from typing import Literal


GatePhase = Literal["PoC", "Pilot", "Prod"]


@dataclass
class WbsTask:
    task_id: str
    name: str
    owner_role: str
    duration_days: float
    deps: list[str] = field(default_factory=list)


@dataclass
class GateMetrics:
    phase: GatePhase
    accuracy: float
    hallucination_rate: float
    p95_latency_ms: float
    golden_cases_count: int
    security_audit_passed: bool
    has_runbook_and_fallback: bool


GATE_THRESHOLDS: dict[GatePhase, dict[str, float | int | bool]] = {
    "PoC": {
        "min_accuracy": 0.80,
        "max_hallucination": 0.08,
        "max_p95_ms": 3000.0,
        "min_cases": 20,
        "require_security": False,
        "require_runbook": False,
    },
    "Pilot": {
        "min_accuracy": 0.88,
        "max_hallucination": 0.03,
        "max_p95_ms": 1800.0,
        "min_cases": 50,
        "require_security": True,
        "require_runbook": False,
    },
    "Prod": {
        "min_accuracy": 0.93,
        "max_hallucination": 0.01,
        "max_p95_ms": 1200.0,
        "min_cases": 100,
        "require_security": True,
        "require_runbook": True,
    },
}


def compute_critical_path(tasks: list[WbsTask]) -> tuple[float, list[str]]:
    """Compute longest dependency chain duration (critical path) across AI WBS tasks."""
    task_map = {t.task_id: t for t in tasks}
    memo: dict[str, tuple[float, list[str]]] = {}

    def dfs(tid: str) -> tuple[float, list[str]]:
        if tid in memo:
            return memo[tid]
        t = task_map[tid]
        if not t.deps:
            res = (t.duration_days, [tid])
        else:
            best_dur = -1.0
            best_path: list[str] = []
            for dep in t.deps:
                d_dur, d_path = dfs(dep)
                if d_dur > best_dur:
                    best_dur = d_dur
                    best_path = d_path
            res = (best_dur + t.duration_days, best_path + [tid])
        memo[tid] = res
        return res

    overall_best = (0.0, [])
    for t in tasks:
        cand = dfs(t.task_id)
        if cand[0] > overall_best[0]:
            overall_best = cand
    return overall_best


def evaluate_stage_gate(metrics: GateMetrics) -> dict[str, object]:
    """Validate whether an AI project satisfies PoC / Pilot / Prod exit criteria."""
    rules = GATE_THRESHOLDS[metrics.phase]
    failures: list[str] = []

    if metrics.accuracy < float(rules["min_accuracy"]):
        failures.append(f"准确率 {metrics.accuracy:.2%} < 门禁要求 {float(rules['min_accuracy']):.0%}")
    if metrics.hallucination_rate > float(rules["max_hallucination"]):
        failures.append(f"幻觉率 {metrics.hallucination_rate:.2%} > 上限 {float(rules['max_hallucination']):.0%}")
    if metrics.p95_latency_ms > float(rules["max_p95_ms"]):
        failures.append(f"P95延迟 {metrics.p95_latency_ms}ms > 上限 {rules['max_p95_ms']}ms")
    if metrics.golden_cases_count < int(rules["min_cases"]):
        failures.append(f"黄金评测样本数 {metrics.golden_cases_count} < 要求 {rules['min_cases']}")
    if rules["require_security"] and not metrics.security_audit_passed:
        failures.append("未通过红队安全与权限隔离审计")
    if rules["require_runbook"] and not metrics.has_runbook_and_fallback:
        failures.append("缺少 AIOps 运维手册与降级熔断演练记录")

    return {
        "phase": metrics.phase,
        "approved": len(failures) == 0,
        "decision": "PASS 批准晋级下一阶段" if not failures else "BLOCKED 门禁驳回整改",
        "failures": failures,
    }


if __name__ == "__main__":
    wbs = [
        WbsTask("T1", "业务访谈与AI PRD定界", "AI PM", 1.0),
        WbsTask("T2", "脏数据清洗与黄金集构建", "AI QA", 2.5, ["T1"]),
        WbsTask("T3", "Spec-Driven 骨架与网关搭台", "FDE", 2.0, ["T1"]),
        WbsTask("T4", "RAG与护栏联调", "FDE", 3.0, ["T2", "T3"]),
        WbsTask("T5", "红队评测与AIOps接入", "AI QA/AIOps", 1.5, ["T4"]),
    ]
    total_days, path = compute_critical_path(wbs)
    print(f"=== [AI PMO WBS 关键路径计算] 最短工期={total_days} 天 | 关键路径={' -> '.join(path)} ===")

    prod_candidate = GateMetrics(
        phase="Prod",
        accuracy=0.95,
        hallucination_rate=0.008,
        p95_latency_ms=980.0,
        golden_cases_count=120,
        security_audit_passed=True,
        has_runbook_and_fallback=True,
    )
    print("\n=== [Stage-Gate 生产上线门禁检查] ===")
    print(json.dumps(evaluate_stage_gate(prod_candidate), ensure_ascii=False, indent=2))
