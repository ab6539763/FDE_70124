# Day 10 课堂代码实操记录（Lab Execution Log）

> **实操日期**：Day 10（16:30 – 18:00）  
> **工作目录**：`curriculum/stage02_lowcode_coze_dify/day10_omniretail_guide_aftersale/code`  
> **录屏成品**：`../exports/day10_lab_demo.gif`

---

## 一、核心交付文件清单

1. [`retail_domain_engine.py`](file:///home/antigravity/ab6539763/FDE_70124/curriculum/stage02_lowcode_coze_dify/day10_omniretail_guide_aftersale/code/retail_domain_engine.py)：OmniRetail 确定性电商售后规则状态机，内置 `ABUSE_PATTERNS` 优先短路护栏、`MAX_AUTO_COMPENSATION_CNY = 20.0` 红线、4 态 `AftersaleDecision` 与 `AS-01/02/03`、`OMNI-ABUSE-01` 政策引文。
2. [`test_day10.py`](file:///home/antigravity/ab6539763/FDE_70124/curriculum/stage02_lowcode_coze_dify/day10_omniretail_guide_aftersale/code/test_day10.py)：Pytest 回归套件，验证 4 大售后及黑产防薅边界分支。

---

## 二、真机命令执行实录

### 1. 运行状态机四类典型工单演示
```bash
$ python3 retail_domain_engine.py
{
  "order_id": "ORD-9001",
  "decision": "INSTANT_REFUND",
  "refund_amount_cny": 899.0,
  "requires_hitl": false,
  "policy_citation": "[售后政策 AS-01] 7天内破损凭证齐全且投保运费险支持极速退款。"
}
{
  "order_id": "ORD-9002",
  "decision": "POLICY_REJECTED",
  "refund_amount_cny": 0.0,
  "requires_hitl": false,
  "policy_citation": "[售后政策 AS-03] 生鲜易腐商品排除七天无理由条款。"
}
{
  "order_id": "ORD-9003",
  "decision": "POLICY_REJECTED",
  "refund_amount_cny": 0.0,
  "requires_hitl": false,
  "policy_citation": "[售后政策 AS-02] 普通 3C/家居类目签收超过 7 天不适用无理由退货。"
}
{
  "order_id": "ORD-9004",
  "decision": "BLOCKED_ABUSE_HITL",
  "refund_amount_cny": 0.0,
  "requires_hitl": true,
  "policy_citation": "[风控规则 OMNI-ABUSE-01] 超出 ¥20 自动补偿上限，必须人工核验。"
}
```

### 2. 运行 Pytest 自动化验证
```bash
$ python3 -m pytest test_day10.py -v
test_day10.py::test_aftersale_four_scenarios PASSED                      [100%]
```

---

## 三、踩坑与关键复盘

- **为什么状态机判定放在后端而不是 Dify Prompt 里？**  
  哪怕在 Dify System Prompt 里写十遍“绝不能给差评威胁用户发超过 20 元红包”，攻击者依然能用多层角色扮演或翻译套壳诱导 LLM 说出承诺；唯有在 FastAPI 后置状态机代码中硬编码拦截，并覆盖 `decision = "BLOCKED_ABUSE_HITL"`，才能保证资损防线 100% 不可击穿。
- **可审计留痕价值**：每条裁决不仅有结论，还附带 `policy_citation` 编号与正则命中原词，直接为项目 #3 `AftersaleDesk` 审批工作台提供精准红框高亮证据。
