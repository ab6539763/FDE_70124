# Stage 02 · Coze（扣子）+ Dify 企业级低代码编排实战（Day 06 – Day 12 · 56 课时）

## 阶段目标
掌握企业 AI 项目中如何用 **Coze（扣子）** 与 **Dify** 在 7 天内完成快速原型验证，并通过自定义 OpenAPI Plugin、YAML DSL 版本治理、FastAPI BFF Headless 嵌入将其平滑接入企业 React 前后端中台，最终交付项目 #3《零售电商全链路智能体平台 `OmniRetail-FDE`》。

## 前置依赖
- 完成 Stage 01（Day 01–05）：具备流式网关、Pydantic 结构化抽取、React+FastAPI 分离架构与 AI QA 评测基础。

## 每日课节与实验清单
| 天数 | 主题 | 导引课聚焦 | 正课与实验核心 | 交付物 |
|---|---|---|---|---|
| Day 06 | 低代码 AI 编排范式与 Coze/Dify 架构对比 | DAG 有向无环图与 ROI 临界点 | Dify Docker 社区版部署 + Coze Bot 搭建 + Python 双端调用 | `coze_dify_client.py` |
| Day 07 | Coze 深度工作流、自定义 Plugin 与多渠道发布 | Webhook 与 OAuth2 回调 | 开发退换货 FastAPI OpenAPI Plugin 挂载至 Coze，多轮槽位追问 | `coze_order_plugin/` |
| Day 08 | Dify 私有部署、Chatflow 与 DSL 版本化治理 | YAML 声明式配置与 GitOps | 导出 `omni_aftersale.yml` 并编写 DSL 安全合规与环境校验器 | `dify_dsl_linter.py` |
| Day 09 | Headless 编排：BFF 网关嵌入 React 企业前端 | BFF 转发与 SSE 透传 | FastAPI BFF 鉴权透传 Dify/Coze 流式输出 + React 商品卡片 | `bff_gateway/` |
| Day 10 | 项目 #3 `OmniRetail-FDE` 导购与售后工作台 | 电商漏斗与 SKU 匹配 | 混合编排选品推荐流、订单状态机校验与优惠券防刷护栏 | `omniretail_core/` |
| Day 11 | 项目 #3 并发压测、超时兜底与 AI QA 评测 | QPS、令牌桶限流 | Locust 并发压测、编排超时毫秒级静态降级、意图准确率评测 | `load_qa_suite/` |
| Day 12 | 阶段二复盘与“低代码向 Pro-Code 迁移”策略 | 技术债与平台锁定评估 | 将复杂节点从 Dify 迁出为原生 FastAPI 代码，归档 #3 交付包 | `OmniRetail-FDE` 交付包 |
