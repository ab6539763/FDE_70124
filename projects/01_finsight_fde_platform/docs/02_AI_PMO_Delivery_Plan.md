# FinSight-FDE 项目管理与 6 周驻场交付计划（02_AI_PMO_Delivery_Plan.md）

> **项目周期**：6 周（30 个工作日）驻场交付  
> **交付阶段**：PoC 验证（W1）→ Pilot 试点（W2–W4）→ Prod 全量投产（W5–W6）

---

## 一、WBS 工作分解结构与关键路径

| WBS 编号 | 阶段 | 任务名称 | 负责角色 | 工期 | 前置依赖 |
|---|---|---|---|---|---|
| `W1.1` | PoC | 投研/合规部门访谈与 PRD/ROI 定界 | AI PM | 2d | - |
| `W1.2` | PoC | 脱敏财报/监管制度样本清洗与索引构建 | FDE + 甲方数据 | 3d | W1.1 |
| `W2.1` | Pilot | Hybrid RAG (BM25+Vector+RRF) + 8条红线引擎 | FDE | 5d | W1.2 |
| `W2.2` | Pilot | 4 阶段 Research Agent Harness + SSE 接口 | FDE | 4d | W2.1 |
| `W3.1` | Pilot | React 18 + AntD 5 五大企业级工作台前后端联调 | FDE | 5d | W2.2 |
| `W4.1` | Pilot | 金融黄金评测集构建与红队注入验收 | AI QA | 4d | W3.1 |
| `W5.1` | Prod | AIOps Prometheus 监控集成、压力与降级演练 | AIOps | 4d | W4.1 |
| `W6.1` | Prod | 等保安全审查、Docker 容器投产与甲方终验培训 | AI PMO + FDE | 3d | W5.1 |

---

## 二、Stage-Gate 三阶段量化门禁核对表

1. **Gate 1（PoC → Pilot）**：20 条脱敏问数准确率 `>= 85%`，Demo/Live 双模切换验证通过。
2. **Gate 2（Pilot → Prod）**：AI QA 黄金集全部 `8/8` 场景门禁通过（红线拦截 `100%`、注入防御 `100%`），风控官角色 HITL 人工签批留痕校验通过。
3. **Gate 3（Prod 终验放行）**：Playwright E2E 全工作台 0 报错、`pytest` 接口测试 100% 通过、AIOps Runbook 与降级预案签字归档。

---

## 三、AI 专项风险登记册

| 风险事件 | 概率/影响 | 缓解与兜底机制 |
|---|---|---|
| 客户内网物理隔离无法访问公网大模型 | 高 / 致命 | 内置 `LLM_MODE=demo` 本地检索计算引擎与私有 OpenAI 兼容底座切换 |
| 研报出现保本承诺/内幕刺探导致合规事故 | 中 / 致命 | 双层硬规则护栏 + 强制风控官 HITL 人工复核签批流 |
| 未知财务问数诱发大模型数字编造幻觉 | 高 / 高 | 检索得分阈值拦截 + 无证据自动触发“知识库暂无依据”拒答 |
