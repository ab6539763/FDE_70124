"""Pydantic API DTOs for OmniRetail-FDE platform."""

from __future__ import annotations

from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str
    password: str = ""
    demo_switch: bool = False


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str
    display_name: str
    role: str
    department: str
    tenant_id: str


class SkuCardOut(BaseModel):
    sku_code: str
    name: str
    category: str
    price_cny: float
    original_price_cny: float
    stock: int
    highlights: str
    shipping_tag: str


class RetailChatRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=600)
    engine: Literal["dify", "coze"] = "dify"
    simulate_timeout: bool = False
    category_hint: str | None = None


class OrderOut(BaseModel):
    order_id: str
    customer_name: str
    sku_code: str
    item_name: str
    category: str
    amount_cny: float
    days_since_delivery: int
    has_shipping_insurance: bool
    order_status: str


class AftersaleEvaluateRequest(BaseModel):
    order_id: str
    claim_text: str = Field(..., min_length=2, max_length=600)


class AftersaleTicketOut(BaseModel):
    id: int
    ticket_no: str
    order_id: str
    item_name: str
    claim_text: str
    decision: str
    refund_amount_cny: float
    requires_hitl: bool
    hitl_status: str
    reason: str
    policy_citation: str
    reviewed_by: str | None = None
    review_note: str | None = None
    created_at: datetime | None = None


class AftersaleApproveRequest(BaseModel):
    action: Literal["APPROVE_OVERRIDE", "REJECT_ABUSE"]
    override_amount_cny: float = 0.0
    review_note: str = "经人工核验开箱凭证并完成风控复核。"


class DslLintRequest(BaseModel):
    yaml_content: str = Field(..., min_length=10)
    filename: str = "omni_aftersale.yml"


class DslIssueOut(BaseModel):
    level: Literal["error", "warning", "info"]
    rule: str
    message: str


class DslLintResponse(BaseModel):
    filename: str
    valid: bool
    summary: dict[str, object]
    issues: list[DslIssueOut]


class ChaosToggleRequest(BaseModel):
    force_fallback: bool
    simulate_burst_rate_limit: bool = False
