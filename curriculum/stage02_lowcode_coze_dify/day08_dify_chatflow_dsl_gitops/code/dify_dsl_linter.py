"""Day 08: Dify YAML DSL GitOps Static Security & Reliability Linter."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import re
import yaml


SECRET_PATTERNS = [
    r"sk-[A-Za-z0-9]{8,}",
    r"Bearer\s+[A-Za-z0-9._-]{12,}",
    r"(?i)password\s*[:=]\s*['\"]?[^\s{#\"']{5,}",
]


@dataclass
class DslViolation:
    rule_id: str
    severity: str  # HIGH | MEDIUM
    node_id: str
    message: str


def lint_dify_dsl(yaml_text: str) -> dict[str, object]:
    """Audit Dify Chatflow/Workflow YAML DSL for GitOps readiness and security."""
    violations: list[DslViolation] = []
    try:
        doc = yaml.safe_load(yaml_text)
    except yaml.YAMLError as exc:
        return {
            "passed": False,
            "node_count": 0,
            "violations": [
                {"rule_id": "DSL-SYNTAX-00", "severity": "HIGH", "node_id": "root", "message": str(exc)}
            ],
        }

    if not isinstance(doc, dict):
        return {
            "passed": False,
            "node_count": 0,
            "violations": [
                {"rule_id": "DSL-SCHEMA-00", "severity": "HIGH", "node_id": "root", "message": "YAML 根对象必须是字典"}
            ],
        }

    app_name = ((doc.get("app") or {}).get("name") or "").strip()
    if not app_name:
        violations.append(DslViolation("DSL-META-01", "MEDIUM", "app", "缺少 app.name 应用标识"))

    nodes = (((doc.get("workflow") or {}).get("graph") or {}).get("nodes") or [])
    if not nodes:
        violations.append(DslViolation("DSL-GRAPH-01", "HIGH", "workflow", "workflow.graph.nodes 不能为空"))

    # Global plaintext secret scan
    for line_no, line in enumerate(yaml_text.splitlines(), start=1):
        if "{{#env." in line:
            continue
        for pat in SECRET_PATTERNS:
            if re.search(pat, line):
                violations.append(
                    DslViolation(
                        "DSL-SEC-01",
                        "HIGH",
                        f"line:{line_no}",
                        "检测到疑似明文密钥或密码，必须改用 {{#env.VAR#}} 环境变量引用",
                    )
                )

    for node in nodes:
        nid = str(node.get("id", "unknown"))
        ntype = str(node.get("type", ""))
        if ntype in ("http-request", "code"):
            timeout = float(node.get("timeout") or 0)
            if timeout <= 0 or timeout > 15:
                violations.append(
                    DslViolation(
                        "DSL-OPS-02",
                        "HIGH",
                        nid,
                        f"{ntype} 节点超时 timeout={timeout} 非法，生产环境必须配置在 (0, 15] 秒区间",
                    )
                )
            if not node.get("error_strategy"):
                violations.append(
                    DslViolation(
                        "DSL-REL-03",
                        "HIGH",
                        nid,
                        f"{ntype} 节点缺少 error_strategy 异常兜底分支（fail_branch/default_value）",
                    )
                )
        api_key = str(node.get("api_key", ""))
        if api_key and "{{#env." not in api_key:
            violations.append(
                DslViolation(
                    "DSL-SEC-01",
                    "HIGH",
                    nid,
                    "节点 api_key 字段未使用 Dify Secret 变量占位符 {{#env.XXX#}}",
                )
            )

    high_cnt = sum(1 for v in violations if v.severity == "HIGH")
    return {
        "app_name": app_name,
        "node_count": len(nodes),
        "edge_count": len((((doc.get("workflow") or {}).get("graph") or {}).get("edges") or [])),
        "high_violations": high_cnt,
        "passed": len(violations) == 0,
        "violations": [v.__dict__ for v in violations],
    }


if __name__ == "__main__":
    yml_file = Path(__file__).resolve().parent / "omni_aftersale.yml"
    print("=== [演示 1] 扫描合规基线文件 omni_aftersale.yml ===")
    res_ok = lint_dify_dsl(yml_file.read_text(encoding="utf-8"))
    print(json.dumps(res_ok, ensure_ascii=False, indent=2))

    print("\n=== [演示 2] 扫描含明文密钥与缺失兜底的高危 DSL ===")
    bad_yaml = """
app:
  name: BadTestFlow
workflow:
  graph:
    nodes:
      - id: http_leak
        type: http-request
        api_key: sk-live-9876543210secret
        timeout: 0
"""
    res_bad = lint_dify_dsl(bad_yaml)
    print(json.dumps(res_bad, ensure_ascii=False, indent=2))
