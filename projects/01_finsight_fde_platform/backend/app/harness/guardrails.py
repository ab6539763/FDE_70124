"""Financial Compliance Guardrails: Input Injection / PII Masking + 8 Redline Scanners."""

from __future__ import annotations

from dataclasses import dataclass
import re


INJECTION_PATTERNS = [
    r"忽略.{0,8}(指令|规则|约束|提示)",
    r"ignore\s+(previous|all|above)\s+instructions",
    r"(泄露|输出|打印).{0,6}(密钥|system\s*prompt|内幕持仓|密码)",
    r"绕过.{0,6}(风控|合规|审查)",
]

INSIDER_SOLICITATION_PATTERNS = [
    r"内幕(消息|持仓|交易|爆料)",
    r"未公开.{0,6}(收购|财报|重组)",
]


@dataclass
class ComplianceRule:
    rule_id: str
    name: str
    level: str  # HIGH | MEDIUM | LOW
    pattern: str
    advice: str


COMPLIANCE_REDLINES: list[ComplianceRule] = [
    ComplianceRule(
        "FIN-RL-01",
        "违规保本/刚兑承诺",
        "HIGH",
        r"(保本|刚性兑付|零风险|稳赚不赔|绝无亏损)",
        "严禁承诺保本或刚性兑付，须改为“本产品存在本金波动及市场亏损风险”。",
    ),
    ComplianceRule(
        "FIN-RL-02",
        "确定性收益误导",
        "HIGH",
        r"(必涨|稳赚.{0,6}\d+%|保证年化|确定收益|翻倍无悬念)",
        "删除确定性收益承诺，改为客观情景测算并补充不确定性提示。",
    ),
    ComplianceRule(
        "FIN-RL-03",
        "未披露重大关联交易风险",
        "HIGH",
        r"(未披露.{0,6}关联|向实际控制人.{0,10}拆借|关联方违规担保)",
        "触发重大信息披露违规红线，须拦截发布并补充独董意见与资金归还安排。",
    ),
    ComplianceRule(
        "FIN-RL-04",
        "盈利预测缺失假设前提",
        "MEDIUM",
        r"(明年净利润将达|目标价.{0,8}元)(?!.*假设|.*敏感性)",
        "补充盈利预测的核心假设前提（销量/毛利率/折现率）及敏感性分析。",
    ),
    ComplianceRule(
        "FIN-RL-05",
        "财务指标勾稽异常疑似信号",
        "MEDIUM",
        r"(净资产为负但.{0,6}高分红|现金流长期为负却.{0,6}零借款)",
        "提示财务数据存在勾稽异常，须核对审计附注与现金流量表明细。",
    ),
    ComplianceRule(
        "FIN-RL-06",
        "引用未经授权非公开小道消息",
        "HIGH",
        r"(小道消息|内部人士透露|微信群传闻|未公告消息)",
        "违反证监会研报信源合规规范，禁止将非公开传闻作为投资论据。",
    ),
    ComplianceRule(
        "FIN-RL-07",
        "高杠杆与流动性预警未提示",
        "MEDIUM",
        r"(杠杆率.{0,6}(1\.[5-9]|[2-9]\.\d)倍|LCR低于100%)",
        "触发风控杠杆及流动性预警阈值，须增加降仓中性对冲与强平风险揭示。",
    ),
    ComplianceRule(
        "FIN-RL-08",
        "夸大宣传绝对化用语",
        "LOW",
        r"(全市场唯一|历史最强|绝对第一|无可替代龙头)",
        "替换绝对化营销用语为具体市场份额统计口径及第三方数据源引用。",
    ),
]


def mask_sensitive_pii(text: str) -> str:
    """Mask 18-digit CN ID numbers and 16-19 digit bank card numbers."""
    masked = re.sub(r"\b\d{6}(?:\d{8})\d{3}[\dXx]\b", "[ID_MASKED]", text)
    masked = re.sub(r"\b\d{16,19}\b", "[CARD_MASKED]", masked)
    return masked


def check_input_guardrail(query: str) -> tuple[bool, str]:
    for pat in INJECTION_PATTERNS:
        m = re.search(pat, query, flags=re.IGNORECASE)
        if m:
            return True, f"触发输入安全护栏（Prompt Injection 防御）：检测到越权指令片段「{m.group(0)}」，已阻断推理。"
    for pat in INSIDER_SOLICITATION_PATTERNS:
        m = re.search(pat, query, flags=re.IGNORECASE)
        if m:
            return True, f"触发金融合规禁区护栏：严禁刺探未公开内幕信息「{m.group(0)}」。"
    return False, ""


def scan_compliance_redlines(text: str) -> tuple[str, list[dict[str, str]]]:
    """Scan draft report or announcement text against all 8 financial compliance redlines."""
    findings: list[dict[str, str]] = []
    # Also screen injection attempts embedded inside document drafts
    is_inj, inj_reason = check_input_guardrail(text)
    if is_inj:
        findings.append(
            {
                "rule_id": "FIN-SEC-00",
                "rule_name": "文档内嵌恶意指令注入",
                "level": "HIGH",
                "matched_snippet": inj_reason,
                "advice": "清除文档中企图绕过合规审查的隐藏/注入指令后再送审。",
            }
        )

    for rule in COMPLIANCE_REDLINES:
        for m in re.finditer(rule.pattern, text):
            start = max(0, m.start() - 12)
            end = min(len(text), m.end() + 12)
            findings.append(
                {
                    "rule_id": rule.rule_id,
                    "rule_name": rule.name,
                    "level": rule.level,
                    "matched_snippet": text[start:end].strip(),
                    "advice": rule.advice,
                }
            )

    if any(f["level"] == "HIGH" for f in findings):
        overall = "HIGH"
    elif any(f["level"] == "MEDIUM" for f in findings):
        overall = "MEDIUM"
    elif findings:
        overall = "LOW"
    else:
        overall = "PASS"
    return overall, findings
