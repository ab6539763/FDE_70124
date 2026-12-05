"""Dify DSL GitOps Governance & Security Scanning endpoints."""

from __future__ import annotations

from pathlib import Path
from fastapi import APIRouter, Depends

from omni_app.core.security import RetailUser, get_current_user
from omni_app.core.telemetry import TELEMETRY
from omni_app.engine.dsl_linter import lint_dify_yaml
from omni_app.models.schemas import DslLintRequest, DslLintResponse


router = APIRouter(prefix="/api/v1/retail/dsl", tags=["dsl"])

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SAMPLE_YML_PATH = PROJECT_ROOT / "workflows" / "dify_omni_aftersale.yml"


@router.get("/sample")
def get_dsl_samples(_user: RetailUser = Depends(get_current_user)) -> dict[str, str]:
    clean_yml = (
        SAMPLE_YML_PATH.read_text(encoding="utf-8")
        if SAMPLE_YML_PATH.exists()
        else (
            "app:\n  name: OmniRetail-Aftersale-Flow\n  mode: advanced-chat\nversion: 0.1.3\n"
            "workflow:\n  graph:\n    nodes:\n      - id: s1\n      - id: s2\n    edges:\n      - source: s1\n        target: s2\n"
        )
    )
    insecure_yml = (
        "app:\n  name: Unaudited-Dev-Draft\n  mode: bad-mode\n"
        "workflow:\n  graph:\n    nodes:\n      - id: n1\n        api_key: sk-prod9876543210secretkey\n"
        "      - id: n2\n        dify_key: app-leak889900112233\n"
        "    edges:\n      - source: n1\n        target: ghost_node\n"
    )
    return {"clean_yaml": clean_yml, "insecure_yaml": insecure_yml}


@router.post("/lint", response_model=DslLintResponse)
def lint_yaml_endpoint(
    req: DslLintRequest,
    _user: RetailUser = Depends(get_current_user),
) -> dict:
    TELEMETRY.record_dsl_lint()
    return lint_dify_yaml(req.yaml_content, filename=req.filename)
