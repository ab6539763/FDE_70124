"""GitOps Dify DSL Security, Schema & Graph Connectivity Linter."""

from __future__ import annotations

import re
from typing import Any
import yaml


SECRET_PATTERNS = [
    (r"app-[A-Za-z0-9]{8,}", "疑似明文泄露 Dify app-* 应用密钥，请改用 ${OMNI_DIFY_KEY} 环境变量引用"),
    (r"sk-[A-Za-z0-9]{10,}", "疑似明文泄露大模型 API Key（sk-*），违反 GitOps 红线"),
    (r"Bearer\s+[A-Za-z0-9._-]{12,}", "禁止在 YAML DSL 中硬编码 Bearer 授权令牌"),
]


def lint_dify_yaml(yaml_content: str, filename: str = "omni_aftersale.yml") -> dict[str, Any]:
    issues: list[dict[str, str]] = []
    for pat, msg in SECRET_PATTERNS:
        if re.search(pat, yaml_content):
            issues.append({"level": "error", "rule": "SECRET_LEAK", "message": msg})

    try:
        doc = yaml.safe_load(yaml_content) or {}
    except yaml.YAMLError as exc:
        issues.append({"level": "error", "rule": "YAML_SYNTAX", "message": f"YAML 语法解析失败: {exc}"})
        return {"filename": filename, "valid": False, "summary": {"nodes": 0, "edges": 0}, "issues": issues}

    if not isinstance(doc, dict):
        issues.append({"level": "error", "rule": "ROOT_TYPE", "message": "DSL 根节点必须为 YAML 字典映射"})
        return {"filename": filename, "valid": False, "summary": {"nodes": 0, "edges": 0}, "issues": issues}

    if "version" not in doc:
        issues.append({"level": "warning", "rule": "VERSION_TAG", "message": "缺少顶层 version 字段，不利于跨环境 GitOps 溯源"})

    app_block = doc.get("app", {}) or {}
    mode = app_block.get("mode")
    if mode not in ("advanced-chat", "workflow", "chat"):
        issues.append({"level": "error", "rule": "APP_MODE", "message": f"非法或缺失 app.mode: {mode}"})

    graph = ((doc.get("workflow") or {}).get("graph")) or {}
    nodes = graph.get("nodes") or []
    edges = graph.get("edges") or []
    node_ids = {str(n.get("id")) for n in nodes if isinstance(n, dict) and n.get("id")}

    for e in edges:
        if not isinstance(e, dict):
            continue
        src, tgt = str(e.get("source", "")), str(e.get("target", ""))
        if src not in node_ids or tgt not in node_ids:
            issues.append(
                {
                    "level": "error",
                    "rule": "DANGLING_EDGE",
                    "message": f"存在悬空边连线：{src} -> {tgt} 引用了未定义节点 ID",
                }
            )

    if len(nodes) > 1 and not edges:
        issues.append({"level": "error", "rule": "ISOLATED_GRAPH", "message": "多节点 DAG 缺少 edges 边连线"})

    if not issues:
        issues.append({"level": "info", "rule": "ALL_CLEAR", "message": "通过 GitOps 密钥安全扫描、app.mode 校验与全图连通性检测"})

    has_error = any(i["level"] == "error" for i in issues)
    return {
        "filename": filename,
        "valid": not has_error,
        "summary": {
            "app_name": app_block.get("name", "未命名"),
            "mode": mode or "unknown",
            "version": str(doc.get("version", "-")),
            "nodes": len(nodes),
            "edges": len(edges),
        },
        "issues": issues,
    }
