# FinSight-FDE 系统架构设计说明书（03_FDE_Architecture_Design.md）

---

## 一、前后端分离企业级总体架构

```
┌────────────────────────────────────────────────────────────────────────────┐
│  React 18 + TypeScript + Ant Design 5 + Tailwind CSS 前端工作台 (:5173/80)   │
│  [投研多智能体]  [合规红线审查 HITL]  [Hybrid RAG调试]  [AI QA评测]  [AIOps大盘] │
└───────────────────────────────┬────────────────────────────────────────────┘
                                │ HTTP REST + Fetch SSE (JWT Bearer + X-Trace-ID)
┌───────────────────────────────▼────────────────────────────────────────────┐
│           Nginx / Vite 反向代理 (proxy_buffering off 保障毫秒流式吐字)         │
└───────────────────────────────┬────────────────────────────────────────────┘
                                │
┌───────────────────────────────▼────────────────────────────────────────────┐
│             Python 3.12 + FastAPI 企业级后端引擎 (:8000)                     │
│  • Core: JWT RBAC (analyst / risk_officer / admin) + Telemetry 中间件       │
│  • Hybrid RAG: 中文双粒度分词 + BM25Okapi + TF-IDF 余弦向量 + RRF 融合重排    │
│  • Agent Harness: Planner → HybridRAG → FinancialTool → Guardrail & Synth  │
│  • Guardrails: Prompt Injection 防御 + PII 脱敏 + 8条金融合规红线扫描         │
│  • Evals & Ops: 8场景金融黄金评测器 + Prometheus /metrics + SQLite 审计库     │
└────────────────────────────────────────────────────────────────────────────┘
```

---

## 二、数据库表模型（SQLAlchemy ORM）

1. **`documents`**：存储入库金融研究报告/监管条例原文、文档分类、章节标签与来源页码元数据。
2. **`risk_audits`**：持久化合规红线扫描历史、命中高/中/低风险条款 JSON、人工风控官签批状态 (`PENDING` / `APPROVED` / `REJECTED`) 及审批备注。
3. **`eval_runs`**：存储每次 AI QA 黄金评测集执行结果（Faithfulness、Citation Accuracy、Risk Recall、Guardrail Pass Rate、Gate 结论与逐条明细）。
4. **`audit_logs`**：记录全系统所有请求的 `trace_id`、操作角色、接口路径、延迟毫秒数、Token 消耗、估算成本及护栏拦截状态。

---

## 三、核心 REST & SSE 接口契约

| 接口 | 方法 | 权限控制 | 职责说明 |
|---|---|---|---|
| `/api/v1/auth/login` | `POST` | 公开 | 签发 JWT 令牌与用户角色声明 |
| `/api/v1/research/stream` | `POST` | 已认证用户 | SSE 推送 4 阶段 Harness 进度、流式正文与 `[1][2]` 引文 |
| `/api/v1/research/query` | `POST` | 已认证用户 | 同步投研问答接口（供程序/评测调用） |
| `/api/v1/risk/scan` | `POST` | 已认证用户 | 执行 8 条金融红线与输入注入扫描并落库待审 |
| `/api/v1/risk/audits/{id}/decision` | `POST` | 仅 `risk_officer` / `admin` | 风控官 HITL 人工复核批准/驳回（普通分析师调用返回 403） |
| `/api/v1/knowledge/docs` | `GET`/`POST` | 读全员 / 写全员认证 | 查看知识文档或动态新增并即时重建 Hybrid RAG 索引 |
| `/api/v1/knowledge/search` | `POST` | 已认证用户 | 调试返回 BM25、Vector、RRF 三路分项得分对照 |
| `/api/v1/evals/run` | `POST` | 已认证用户 | 执行 8 条金融黄金评测集并保存回归历史 |
| `/api/v1/ops/summary` | `GET` | 已认证用户 | 汇总请求、P95 延迟、Token 费用、拦截统计与审计流水 |
| `/metrics` | `GET` | 内网探针 | 标准 Prometheus Text 0.0.4 指标输出 |
