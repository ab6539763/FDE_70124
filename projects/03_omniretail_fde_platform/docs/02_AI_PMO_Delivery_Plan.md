# 02 · AI 项目管理交付计划（PMO Delivery Plan）：OmniRetail-FDE 7 天敏捷交付路线

> **文档角色**：AI PMO（AI 项目经理）  
> **对标课程**：Day 06 – Day 12（Stage 02 · 56 课时）

---

## 一、WBS 里程碑拆解与责任分工

| 里程碑 | 对应天数 | 主导角色 | 核心可交付资产 | 验收 DoD |
| :--- | :--- | :--- | :--- | :--- |
| **M1 · 双平台原型验证** | Day 06 | FDE / AI PM | Coze + Dify 双端统一调用器 & ROI 选型矩阵 | 完成统一 Client 调用与输出一致化 |
| **M2 · OpenAPI 插件与 DSL 治理** | Day 07–08 | FDE / AI QA | Coze 查单插件 OpenAPI & Dify `omni_aftersale.yml` Linter | 槽位追问闭环，DSL 密钥泄露 100% 检出 |
| **M3 · Headless BFF 网关落地** | Day 09 | FDE | FastAPI `/api/v1/retail/chat/stream` + 多事件 SSE | 无 Token 返回 `401`；动态渲染真库 `product_card` |
| **M4 · 售后四态与抗洪压测** | Day 10–11 | FDE / AI QA / AIOps | 四态 FSM 状态机、TokenBucket 限流、10 题 QA 黄金集 | 防薅 `100%`，静态兜底 `<100ms`，意图 `>=93%` |
| **M5 · 全栈验收与迁移评估** | Day 12 | AI PMO / FDE | React+FastAPI 分离平台 + E2E 实录 GIF + 技术债评估表 | 前后端联合构建 0 错误，全套单测与 E2E 绿灯 |

---

## 二、项目风险登记册与应对预案

| 风险项 | 概率/影响 | 缓解策略 |
| :--- | :--- | :--- |
| **外部编排 SaaS 大促限时限流** | 高 / 极高 | 启用 FastAPI 本地静态降级熔断（实测 `<1ms`），并保留前端引擎实时切换能力 |
| **大模型话术越权承诺赔偿金** | 中 / 极高 | 将所有资金金额核算逻辑收归后端 `aftersale_rules.py` 四态代码并上 RBAC HITL 锁 |
| **团队误将 Dify API Key 提交 Git** | 中 / 高 | 交付 `dify_dsl_linter.py` 前置拦截含 `app-`/`sk-`/`Bearer ` 的敏感字符串 |
