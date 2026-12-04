# Day 05 正课深度精讲：FDE 72 小时客户现场 PoC 敏捷交付 SOP 与综合平台实战

> **授课时段**：10:40 – 16:30  
> **核心技术栈**：Stage 1 全栈合体 · 脏数据清洗 · 防注入护栏 · 超时规则降级 · SSE 推流 · Prometheus 验收 · 客户高管 15 分钟汇报话术

---

## 第一章：FDE 72 小时客户现场极限交付标准化 SOP

一名成熟的 FDE 进驻客户现场，必须在 3 个工作日内完成从“需求混沌”到“高管拍板立项 Pilot”：

1. **H00 – H04（AI PM 访谈定界）**：带 `roi_calculator.py` 现场输入日工单量与人工耗时，用 ROI 数据帮客户砍掉 80% 伪需求，只留最高价值 3 类场景。
2. **H04 – H12（AI PMO 签字定门禁）**：发出 3 页纸 PoC 范围备忘录，明确验收标准（如 5 条典型/脏数据/注入/超时用例准确率 `>= 90%`、单次耗时 `< 2s`）。
3. **H12 – H36（FDE Spec-Driven 极速搭台）**：复用标准 FastAPI + Pydantic + React 底座，完成分诊引擎、知识库引文绑定与 Dual-Mode 切换。
4. **H36 – H52（AI QA 黄金冒烟 + 脏数据排雷）**：清洗客户真实脱敏脏数据，跑通 `run_poc_acceptance.py`。
5. **H52 – H64（AIOps 监控压测加固）**：检验 `/metrics`、开启超时降级开关防止现场断网翻车。
6. **H64 – H72（高管 15 分钟征服式 Demo 演示）**：先讲业务收益账单 → 演示正常流程 + 知识引文 → **主动现场输入注入攻击并演示防线秒杀** → 展示 Prometheus 费用与 SLA 报告！

---

## 第二章：综合平台核心代码架构（`poc_service.py`）

Today's `fde_poc_triage/poc_service.py` 将 Day 01–04 精华凝练为一台麻雀虽小五脏俱全的生产 PoC 引擎：
- **输入安全网关**：`_detect_injection()` 先行扫描恶意提示词，零成本阻断并累计 `fde_poc_injections_blocked_total`。
- **脏数据预处理与确定性兜底分类**：清除控制字符与 `\ufffd` 乱码符号，在 `simulate_upstream_timeout=True` 时无感降级（`fallback_used=True`）保障高可用。
- **知识库强引文绑定**：每条分诊必须绑定 `[知识库 KB-xx §y.z]` 原文出处，为下周 Hybrid RAG 铺路。
- **双模响应界面**：同步 REST (`/api/poc/triage`) + 多事件 SSE (`/api/poc/triage/stream`) + 标准 Prometheus (`/metrics`)。

---

## 第三章：通往 Stage 2 与项目 #1《FinSight-FDE》的演进之路

Stage 1 打通了 **FDE 工程底座与 4+1 全岗位协同思维**。从下阶段 Day 06 起，我们将逐步把今天这个轻量 PoC 里的每个组件工业级放大：
- 把 `KNOWLEDGE_FAQ` 字典放大为 **Stage 3 百万级 Hybrid RAG + GraphRAG + Rerank**；
- 把 `_deterministic_classify` 放大为 **Stage 2 Coze/Dify** 与 **Stage 4 LangGraph/MCP 多智能体**；
- 把 `_detect_injection` 放大为 **Stage 4 `FinSight-FDE` 8 条金融红线护栏 + Stage 5 OpenClaw & Harness 五层架构**；
- 最终交付 **7 大主流行业企业级前后端分离平台**！
