# Stage 04 · Agent 架构、LangGraph、MCP / A2A 与多智能体协作（Day 25 – Day 36 · 96 课时）

## 阶段目标
从第一性原理手写 ReAct 循环、掌握 LangGraph 有环状态机与 HITL 审批断点、自研 MCP Server 与 A2A 多智能体协议，并用 6 天连续冲刺完整落地 **项目 #1《金融风控与投研智能中枢 `FinSight-FDE`》**（本仓库已满血落地）。

## 前置依赖
- 完成 Stage 01–03：掌握 Hybrid RAG、结构化输出自愈与前后端 SSE 消费。

## 每日课节与实验清单
| 天数 | 主题 | 导引课聚焦 | 正课与实验核心 | 交付物 |
|---|---|---|---|---|
| Day 25 | Agent 第一性原理：Function Calling & ReAct | 状态转移与图灵完备循环 | 150 行纯 Python 手写 ReAct Loop（最大步数保护 + 工具异常自愈） | `pure_react_agent.py` |
| Day 26 | Plan-and-Execute、Reflexion 与路由模式 | 规划与执行大小模型解耦 | 旗舰模型 Planner + 快速模型 Executor 并发提速降本 55% | `plan_exec_router.py` |
| Day 27 | LangGraph 生产级状态机与 HITL 断点 | FSM 状态机与持久化 Checkpoint | SQLite Checkpointer + `interrupt` 人工审批挂起 + Time-Travel 重跑 | `langgraph_hitl.py` |
| Day 28 | MCP (Model Context Protocol) 与自研 Server | USB-C 统一外设协议类比 | 开发金融行情与财报 MCP Server（4 Tools + 2 Resources）动态挂载 | `fin_mcp_server/` |
| Day 29 | A2A (Agent-to-Agent) 异构多智能体协同 | 组织分工与跨系统协作协议 | 宏观分析师 Agent 与风控官 Agent 通过 Agent Card & Task 协同 | `a2a_collab_demo/` |
| Day 30 | Agent 三层记忆体系与遗忘权治理 | 短期窗口 vs 情景长期记忆 | 事实抽取、偏好冲突覆盖与 GDPR 隐私遗忘接口 | `agent_memory_store.py` |
| Day 31 | `FinSight-FDE` PRD、PMO 计划与 DB 骨架 | 持牌金融机构审计规范 | 初始化 FastAPI 骨架、JWT/RBAC 三角色与 6 份金融知识入库 | `01_finsight_fde_platform` |
| Day 32 | `FinSight-FDE` Hybrid RAG + 合规红线护栏 | 证监会宣传红线与零容忍幻觉 | 中文 BM25+Vector+RRF 检索器 + 8 条金融红线与注入拦截器 | `hybrid_retriever.py` |
| Day 33 | `FinSight-FDE` 4 阶段 Research Agent SSE | 多步推理可视化与审计埋点 | Planner→RAG→FinancialTool→Compliance SSE 流式推演与账本 | `research_agent.py` |
| Day 34 | `FinSight-FDE` React 18+TS+AntD 五大工作台 | 机构级金融浅色专业 UI | 投研/风控HITL/知识库实验室/QA评测/AIOps大盘全页面联调 | `frontend/src/pages/` |
| Day 35 | `FinSight-FDE` AI QA 黄金集与 Prometheus | 金融黄金评测门禁与指标 | 8 场景金融黄金集回归评分 + `/metrics` + `pytest` 全量验证 | `test_finsight_api.py` |
| Day 36 | `FinSight-FDE` E2E Playwright 验收与容器交付 | 端到端自动化黑盒验收 | Docker Compose + Playwright 5 大工作台自动操作与 GIF 录制 | `verify_e2e.py` & GIF |
