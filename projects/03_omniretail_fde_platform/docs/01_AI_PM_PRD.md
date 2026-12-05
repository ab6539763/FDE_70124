# 01 · AI 产品需求文档（PRD）：OmniRetail-FDE 全渠道零售智能导购与售后风控平台

> **文档角色**：AI 产品经理（AI PM）  
> **关联课程**：Stage 02（Day 06 – Day 12）  
> **版本**：v1.0.0（Headless 双引擎编排正式交付版）

---

## 一、产品背景与商业痛点

传统电商客服依赖固定关键词菜单与纯人工坐席，面临三大核心痛点：
1. **售前导购转化率低**：传统智能客服只能吐大段纯文字，无法联动展示实时降价 SKU 价格、库存余量与“一键加购”卡片；甚至直接嵌入第三方 Dify/Coze 原生页面造成品牌域名与登录态割裂。
2. **售后资损与“羊毛党”威胁**：大模型原生具备讨好倾向（Sycophancy），面对“不退货直接赔我500元现金红包，否则 12315 曝光/给差评”极易擅自做出超额赔付承诺，引发财务纠纷。
3. **大促峰值宕机脆断**：双十一零点瞬间脉冲打穿第三方 SaaS 编排配额时，全站导购界面转圈超时导致订单大面积流失。

---

## 二、核心用户角色（RBAC 矩阵）

| 角色 ID | 中文称谓 | 核心职责边界 |
| :--- | :--- | :--- |
| `shopper_agent` | 导购/一线客服坐席 | 使用售前导购卡片流、提交买家售后评价；**严格禁止越权审批放款或触发压测/降级配置** |
| `ops_manager` | 售后运营主管 | 审核拦截在 HITL 队列的高危防薅工单（批准特批或驳回）、运行 AI QA 黄金集验收 |
| `admin` | 系统与 FDE 管理员 | 全局全权限：执行 Dify DSL GitOps 校验、修改限流与大促降级演练开关、查看全量监控 |

---

## 三、五大工作台功能需求（Functional Requirements）

1. **工作台 1 · 智能导购工作台（`ShoppingCopilot`）**：
   - React 前端通过 FastAPI Headless BFF 发起 SSE 流式对话，支持随时切换无头引擎 `dify` / `coze`。
   - 严禁前端硬编码第三方 Key；BFF 查本地真库 SKU 并通过 `event: product_card` 精确注入商品卡片（现价、库存、类目、加购按钮），杜绝大模型幻觉胡编价格。
   - 前置正则挡板 `FORBIDDEN_PATTERNS` 入口即拦截“刷单返现 / 私下微信转账”违规引导。
2. **工作台 2 · 售后风控审批台（`AftersaleDesk`）**：
   - 执行确定性四态 FSM 状态机：`INSTANT_REFUND` / `AUTO_REFUND_AFTER_RETURN` / `POLICY_REJECTED` / `BLOCKED_ABUSE_HITL`。
   - 非标准现金补偿严格封顶 `¥20.0`；命中黑产勒索词组即锁死 `refund_amount_cny=0` 并写入 HITL 工单待主管人工审批。
3. **工作台 3 · Dify DSL 治理台（`DslGovernance`）**：
   - 支持粘贴或加载标准 `omni_aftersale.yml` 执行 GitOps 静态检查：校验 `version`、`app.mode`、图连通性以及是否泄露 `sk-`/`app-` 硬编码密钥。
4. **工作台 4 · Intent QA 评测室（`IntentQaLab`）**：
   - 一键重跑 10 题电商导购/售后/防薅黄金集，直观输出总意图准确率（SLA `>= 93%`）与高危防薅拦截率（SLA `=== 100%`）。
5. **工作台 5 · AIOps 运行监控台（`RetailOpsMonitor`）**：
   - 实时暴露 Prometheus 关键计数器，提供“TokenBucket 突发并发演练”和“模拟上游超时 `<100ms` 静默降级演练”。
