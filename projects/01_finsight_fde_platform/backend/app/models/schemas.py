"""Pydantic v2 request and response schemas for FinSight-FDE."""

from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str
    password: str = ""
    demo_switch: bool = False


class UserInfo(BaseModel):
    username: str
    display_name: str
    role: str
    department: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserInfo


class ResearchQueryRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=2000)
    top_k: int = Field(default=3, ge=1, le=8)


class CitationItem(BaseModel):
    index: int
    doc_code: str
    doc_title: str
    section: str
    page_ref: str
    rrf_score: float
    bm25_score: float
    vector_score: float
    snippet: str


class ResearchQueryResponse(BaseModel):
    trace_id: str
    mode: str
    query: str
    answer_markdown: str
    guardrail_blocked: bool
    block_reason: str = ""
    steps: list[dict[str, object]]
    financial_kpis: list[dict[str, str]]
    citations: list[CitationItem]
    tokens: int
    cost_cny: float
    latency_ms: float


class RiskScanRequest(BaseModel):
    title: str = Field(default="待审研报/公告草稿", min_length=2, max_length=200)
    content: str = Field(..., min_length=5, max_length=8000)


class RiskDecisionRequest(BaseModel):
    decision: Literal["APPROVED", "REJECTED"]
    review_note: str = Field(..., min_length=2, max_length=500)


class KnowledgeCreateRequest(BaseModel):
    doc_code: str = Field(..., min_length=3, max_length=64)
    title: str = Field(..., min_length=3, max_length=200)
    category: str = Field(default="自定义监管研报")
    section: str = Field(default="核心摘要")
    page_ref: str = Field(default="P01")
    content: str = Field(..., min_length=15, max_length=10000)


class KnowledgeSearchRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=1000)
    top_k: int = Field(default=5, ge=1, le=10)
