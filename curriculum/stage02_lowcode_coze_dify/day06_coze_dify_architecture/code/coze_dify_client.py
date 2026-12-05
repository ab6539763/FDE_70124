"""Day 06: Unified Coze (扣子) + Dify Dual-Engine Client Adapter & Low-Code vs Pro-Code Evaluator."""

from __future__ import annotations

from dataclasses import dataclass
import json
from typing import Literal


EngineType = Literal["dify", "coze"]


@dataclass
class EngineResponse:
    engine: EngineType
    conversation_id: str
    intent: str
    answer_chunks: list[str]
    latency_ms: float
    dsl_node_trace: list[str]


class UnifiedLowCodeClient:
    """Adapter unifying Dify /v1/chat-messages and Coze v3 /chat stream contracts."""

    def __init__(self, mode: str = "demo") -> None:
        self.mode = mode

    def invoke(self, engine: EngineType, query: str, user_id: str = "u-retail-01") -> EngineResponse:
        if engine == "dify":
            return self._invoke_dify_sim(query, user_id)
        return self._invoke_coze_sim(query, user_id)

    def _invoke_dify_sim(self, query: str, user_id: str) -> EngineResponse:
        # Simulate Dify Chatflow DAG trace & SSE payload parsing
        intent = "售后定责" if any(k in query for k in ("退", "换", "破损")) else "商品导购"
        trace = [
            "Start(sys.query)",
            f"Classifier({intent})",
            "KnowledgeRetrieval(omni_policy)",
            "Answer(SSE)",
        ]
        text = f"[Dify Chatflow · {intent}] 已检索企业私有政策库，支持 7 天无理由退换货（生鲜除外）。"
        chunks = [text[i : i + 12] for i in range(0, len(text), 12)]
        return EngineResponse(
            engine="dify",
            conversation_id=f"dify-conv-{user_id}",
            intent=intent,
            answer_chunks=chunks,
            latency_ms=145.0,
            dsl_node_trace=trace,
        )

    def _invoke_coze_sim(self, query: str, user_id: str) -> EngineResponse:
        intent = "订单查询" if any(k in query for k in ("订单", "物流", "发货")) else "商品导购"
        trace = [
            "BotTrigger(WeCom/Web)",
            f"IntentSwitch({intent})",
            "OpenAPIPlugin(order_check)",
            "CardFormatter",
        ]
        text = f"[Coze 扣子工作流 · {intent}] 已通过自定义 Plugin 实时查验商品库存与发货状态。"
        chunks = [text[i : i + 12] for i in range(0, len(text), 12)]
        return EngineResponse(
            engine="coze",
            conversation_id=f"coze-conv-{user_id}",
            intent=intent,
            answer_chunks=chunks,
            latency_ms=168.0,
            dsl_node_trace=trace,
        )


@dataclass
class ArchitectureDecisionInput:
    scenario: str
    delivery_window_days: int
    need_wechat_feishu_native: bool
    need_private_airgap: bool
    need_row_level_abac: bool


def recommend_orchestration(cfg: ArchitectureDecisionInput) -> dict[str, object]:
    """FDE decision tree scoring Coze vs Dify vs Pro-Code FastAPI."""
    if cfg.need_row_level_abac or (cfg.need_private_airgap and cfg.delivery_window_days >= 14):
        choice = "Pro-Code (FastAPI + LangGraph + Hybrid RAG)"
        reason = "存在严格行级 ABAC 权限过滤或长周期私有复杂编排，应直接走自研 Pro-Code。"
    elif cfg.need_private_airgap or not cfg.need_wechat_feishu_native:
        choice = "Dify 私有化部署 + Headless BFF"
        reason = "兼顾可视化敏捷编排与 Docker 内网数据不出域，支持 YAML DSL Git 版本治理。"
    else:
        choice = "Coze（扣子）+ 自定义 OpenAPI Plugin"
        reason = "7 天极速 PoC 且需直连企微/飞书/抖音生态，Coze 插件与卡片生态交付最快。"

    return {
        "scenario": cfg.scenario,
        "recommended_stack": choice,
        "reason": reason,
    }


if __name__ == "__main__":
    client = UnifiedLowCodeClient(mode="demo")
    print("=== [演示 1] 同一前端提问分别路由至 Dify 与 Coze 双编排引擎 ===")
    r_dify = client.invoke("dify", "我的洗烘一体机支持7天退货吗？")
    r_coze = client.invoke("coze", "帮我查一下订单 ORD-2026-001 物流发货进度")
    print("Dify Trace:", " -> ".join(r_dify.dsl_node_trace), "| 回复:", "".join(r_dify.answer_chunks))
    print("Coze Trace:", " -> ".join(r_coze.dsl_node_trace), "| 回复:", "".join(r_coze.answer_chunks))

    print("\n=== [演示 2] FDE 低代码 vs Pro-Code 选型决策评估 ===")
    decisions = [
        recommend_orchestration(ArchitectureDecisionInput("电商7天智能导购PoC", 5, True, False, False)),
        recommend_orchestration(ArchitectureDecisionInput("企业内网售后工单流", 7, False, True, False)),
        recommend_orchestration(ArchitectureDecisionInput("政企涉密公文行级检索", 21, False, True, True)),
    ]
    print(json.dumps(decisions, ensure_ascii=False, indent=2))
