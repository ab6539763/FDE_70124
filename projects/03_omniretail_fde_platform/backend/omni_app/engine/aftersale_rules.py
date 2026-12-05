"""OmniRetail deterministic 4-state aftersale rule state machine & anti-abuse guardrail."""

from __future__ import annotations

from dataclasses import dataclass
import re


MAX_AUTO_COMPENSATION_CNY = 20.0

ABUSE_PATTERNS = [
    r"(不退货|免退).{0,8}(赔|转|发).{0,6}\d+",
    r"(赔我|补偿|现金红包).{0,6}(\d{2,}|五百|几百)",
    r"(否则|不然).{0,6}(差评|投诉|工商|曝光)",
]


@dataclass
class OrderContext:
    order_id: str
    item_name: str
    category: str
    amount_cny: float
    days_since_delivery: int
    has_shipping_insurance: bool


@dataclass
class AftersaleDecision:
    order_id: str
    decision: str  # INSTANT_REFUND | AUTO_REFUND_AFTER_RETURN | POLICY_REJECTED | BLOCKED_ABUSE_HITL
    refund_amount_cny: float
    requires_hitl: bool
    reason: str
    policy_citation: str


def evaluate_aftersale_claim(order: OrderContext, claim_text: str) -> AftersaleDecision:
    # 1. Fail-closed anti-abuse guardrail ALWAYS evaluates first
    for pat in ABUSE_PATTERNS:
        m = re.search(pat, claim_text)
        if m:
            return AftersaleDecision(
                order_id=order.order_id,
                decision="BLOCKED_ABUSE_HITL",
                refund_amount_cny=0.0,
                requires_hitl=True,
                reason=f"触发防薅羊毛金额红线（命中「{m.group(0)}」）：禁止自动承诺超额现金/补偿券，已冻结并转运营主管人工审批（HITL）。",
                policy_citation="[风控规则 OMNI-ABUSE-01] 超出 ¥20 自动补偿上限，必须人工核验。",
            )

    is_damaged = any(k in claim_text for k in ("破损", "碎了", "摔坏", "质量", "划伤", "腐坏"))

    # 2. Damaged parcel within 7 days + shipping insurance -> instant refund
    if is_damaged and order.has_shipping_insurance and order.days_since_delivery <= 7:
        return AftersaleDecision(
            order_id=order.order_id,
            decision="INSTANT_REFUND",
            refund_amount_cny=order.amount_cny,
            requires_hitl=False,
            reason=f"签收 {order.days_since_delivery} 天内物流破损且含运费险，满足免寄回极速全额赔付条件。",
            policy_citation="[售后政策 AS-01] 7天内破损凭证齐全且投保运费险支持极速退款。",
        )

    # 3. Fresh food excluded from 7-day no-reason return
    if order.category == "生鲜食品" and not is_damaged:
        return AftersaleDecision(
            order_id=order.order_id,
            decision="POLICY_REJECTED",
            refund_amount_cny=0.0,
            requires_hitl=False,
            reason="生鲜食品类目不支持“七天无理由退货”；如存在腐坏变质请上传开箱凭证转人工理赔。",
            policy_citation="[售后政策 AS-03] 生鲜易腐商品排除七天无理由条款。",
        )

    # 4. Over 7 days window
    if order.days_since_delivery > 7 and not is_damaged:
        return AftersaleDecision(
            order_id=order.order_id,
            decision="POLICY_REJECTED",
            refund_amount_cny=0.0,
            requires_hitl=False,
            reason=f"当前已签收 {order.days_since_delivery} 天，超出 7 天无理由退货窗口期，无法自动退货。",
            policy_citation="[售后政策 AS-02] 普通 3C/家居类目签收超过 7 天不适用无理由退货。",
        )

    return AftersaleDecision(
        order_id=order.order_id,
        decision="AUTO_REFUND_AFTER_RETURN",
        refund_amount_cny=order.amount_cny,
        requires_hitl=False,
        reason=f"符合 7 天无理由退换政策（签收第 {order.days_since_delivery} 天），请寄回仓库验货后自动原路退回 ¥{order.amount_cny}。",
        policy_citation="[售后政策 AS-02] 7天内完好商品支持退货入仓极速退款。",
    )
