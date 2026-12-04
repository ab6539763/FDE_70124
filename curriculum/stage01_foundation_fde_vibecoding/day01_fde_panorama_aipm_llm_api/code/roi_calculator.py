"""AI Product Manager ROI & Token Cost Estimator for FDE Pre-sales and PRD Scoping."""

from __future__ import annotations

from dataclasses import dataclass
import json
from llm_gateway import DEFAULT_PRICING


@dataclass
class RoiInput:
    scenario_name: str
    daily_requests: int
    avg_prompt_tokens: int
    avg_completion_tokens: int
    minutes_saved_per_request: float
    labor_cost_per_hour_cny: float
    model_name: str = "fde-balanced-70b"
    implementation_cost_cny: float = 120_000.0
    working_days_per_year: int = 250


@dataclass
class RoiReport:
    scenario_name: str
    daily_token_cost_cny: float
    annual_token_cost_cny: float
    annual_labor_savings_cny: float
    net_annual_benefit_cny: float
    payback_months: float
    roi_percent: float
    recommendation: str


def evaluate_ai_roi(cfg: RoiInput) -> RoiReport:
    pricing = DEFAULT_PRICING.get(cfg.model_name, DEFAULT_PRICING["fde-balanced-70b"])
    single_call_cost = (cfg.avg_prompt_tokens / 1000.0) * pricing.input_per_1k_cny + (
        cfg.avg_completion_tokens / 1000.0
    ) * pricing.output_per_1k_cny
    daily_token_cost = single_call_cost * cfg.daily_requests
    annual_token_cost = daily_token_cost * cfg.working_days_per_year

    daily_hours_saved = (cfg.daily_requests * cfg.minutes_saved_per_request) / 60.0
    annual_labor_savings = daily_hours_saved * cfg.labor_cost_per_hour_cny * cfg.working_days_per_year

    net_annual = annual_labor_savings - annual_token_cost
    monthly_net = net_annual / 12.0 if net_annual > 0 else 0.0
    payback_months = round(cfg.implementation_cost_cny / monthly_net, 1) if monthly_net > 0 else 999.0
    roi_pct = round(((net_annual - cfg.implementation_cost_cny) / cfg.implementation_cost_cny) * 100.0, 1)

    if roi_pct >= 100 and payback_months <= 6:
        rec = "P0 强烈推荐立项（半年内回本，商业 ROI 极高）"
    elif roi_pct >= 20:
        rec = "P1 建议开展 PoC 验证（关注长上下文缓存进一步降本）"
    else:
        rec = "P2 暂缓或改用规则/小模型（Token 成本高于人工收益）"

    return RoiReport(
        scenario_name=cfg.scenario_name,
        daily_token_cost_cny=round(daily_token_cost, 2),
        annual_token_cost_cny=round(annual_token_cost, 2),
        annual_labor_savings_cny=round(annual_labor_savings, 2),
        net_annual_benefit_cny=round(net_annual, 2),
        payback_months=payback_months,
        roi_percent=roi_pct,
        recommendation=rec,
    )


if __name__ == "__main__":
    sample = RoiInput(
        scenario_name="金融投研研报初稿与合规红线初审",
        daily_requests=1500,
        avg_prompt_tokens=2200,
        avg_completion_tokens=650,
        minutes_saved_per_request=6.0,
        labor_cost_per_hour_cny=180.0,
        model_name="fde-balanced-70b",
        implementation_cost_cny=180_000.0,
    )
    report = evaluate_ai_roi(sample)
    print("=== AI PM 商业价值与 Token ROI 测算报告 ===")
    print(json.dumps(report.__dict__, ensure_ascii=False, indent=2))
