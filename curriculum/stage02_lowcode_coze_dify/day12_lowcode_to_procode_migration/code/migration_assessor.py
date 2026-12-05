"""Day 12: Low-Code (Dify/Coze) -> Pro-Code (FastAPI + LangGraph) Migration Assessor."""

from __future__ import annotations

from dataclasses import dataclass
import json


@dataclass
class WorkflowProfile:
    workflow_name: str
    node_count: int
    daily_requests: int
    avg_qps_peak: float
    has_cyclic_loops: bool
    needs_strict_rbac_and_tx: bool
    target_p95_ms: float


@dataclass
class MigrationAssessment:
    workflow_name: str
    debt_score: int  # 0 - 100
    recommendation: str  # KEEP_LOWCODE | HYBRID_BFF_EXTRACT | MIGRATE_TO_PROCODE
    dify_estimated_p95_ms: float
    procode_estimated_p95_ms: float
    monthly_platform_cost_delta_pct: float
    migration_plan: list[str]


def assess_migration(profile: WorkflowProfile) -> MigrationAssessment:
    """Computes technical debt / platform-lock-in score and concrete FDE migration strategy."""
    score = 0
    reasons: list[str] = []

    if profile.node_count > 12:
        score += 25
        reasons.append("阶段1: 将超 12 节点的复杂条件分支与循环拆出至 Python 状态机。")
    elif profile.node_count > 6:
        score += 10

    if profile.avg_qps_peak >= 20.0:
        score += 25
        reasons.append("阶段2: 高 QPS 峰值场景剥离平台转发损耗，迁入 FastAPI async 连接池。")
    elif profile.avg_qps_peak >= 5.0:
        score += 10

    if profile.has_cyclic_loops:
        score += 20
        reasons.append("阶段3: 原生 DAG 难以优雅表达强有状态自检反思循环，改用 LangGraph StateGraph。")

    if profile.needs_strict_rbac_and_tx:
        score += 20
        reasons.append("阶段4: 金融/电商资金表事务与 RBAC 鉴权必须下沉至自主可控 Pro-Code。")

    if profile.target_p95_ms <= 250.0:
        score += 10
        reasons.append("阶段5: 为满足 <=250ms P95 SLA，核心热路径启用本地静态兜底与 BFF 直连。")

    score = min(score, 100)

    if score >= 65:
        rec = "MIGRATE_TO_PROCODE"
    elif score >= 35:
        rec = "HYBRID_BFF_EXTRACT"
    else:
        rec = "KEEP_LOWCODE"

    if not reasons:
        reasons.append("当前规模简洁清晰，保留在 Coze/Dify 敏捷迭代即可（避免过度工程化）。")

    dify_p95 = round(180.0 + profile.node_count * 22.0 + profile.avg_qps_peak * 4.5, 1)
    procode_p95 = round(45.0 + profile.node_count * 5.0 + profile.avg_qps_peak * 0.8, 1)
    cost_delta_pct = round(-42.0 if rec == "MIGRATE_TO_PROCODE" else (-18.0 if rec == "HYBRID_BFF_EXTRACT" else 0.0), 1)

    return MigrationAssessment(
        workflow_name=profile.workflow_name,
        debt_score=score,
        recommendation=rec,
        dify_estimated_p95_ms=dify_p95,
        procode_estimated_p95_ms=procode_p95,
        monthly_platform_cost_delta_pct=cost_delta_pct,
        migration_plan=reasons,
    )


if __name__ == "__main__":
    samples = [
        WorkflowProfile("FAQ_Weekend_Activity", node_count=4, daily_requests=800, avg_qps_peak=1.5, has_cyclic_loops=False, needs_strict_rbac_and_tx=False, target_p95_ms=1500.0),
        WorkflowProfile("OmniRetail_Guide_Hybrid", node_count=10, daily_requests=15000, avg_qps_peak=12.0, has_cyclic_loops=False, needs_strict_rbac_and_tx=True, target_p95_ms=500.0),
        WorkflowProfile("OmniRetail_Core_Double11", node_count=22, daily_requests=250000, avg_qps_peak=80.0, has_cyclic_loops=True, needs_strict_rbac_and_tx=True, target_p95_ms=200.0),
    ]
    for s in samples:
        print(json.dumps(assess_migration(s).__dict__, ensure_ascii=False, indent=2))
