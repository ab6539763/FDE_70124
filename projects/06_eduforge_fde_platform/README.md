# 项目 #6：教育自适应辅导与批改平台 `EduForge-FDE`（Stage 7 · 架构与 PRD 交付蓝图）

> **关联阶段**：Stage 07（Day 57–63 全链路 AIOps/LLMOps、智能路由、语义缓存、红队安全与 A/B 实验）  
> **交付标准**：React 18 + TypeScript + Ant Design 5 + Python FastAPI + OpenTelemetry + Smart Model Router 前后端分离智慧教育平台。

## 1. FDE 系统架构拓扑

```mermaid
flowchart LR
  STU[学生端] & TEA[教研教师端] --> FE[React+TS 互动黑板 & 学情雷达]
  FE -->|SSE + A/B Tag| GW[FastAPI 智能教育网关]
  GW --> CACHE[语义缓存 Semantic Cache]
  GW --> ROUTER[复杂度路由器 Model Router<br/>简单追问→7B | 压轴批改→旗舰]
  ROUTER --> SOC[苏格拉底引导与防泄答案护栏]
  GW --> OTEL[OpenTelemetry + Langfuse + Prometheus<br/>日预算熔断 & A/B 采纳率归因]
```

## 2. AI PM 产品需求拆解（PRD 核心模块）
1. **学生端苏格拉底启发式互动黑板**：严禁直接吐出最终答案！AI 导师自动诊断学生解题卡点，每次仅推送 1 条分步提示卡（Hint）并追问思路，真正教会学生推导。
2. **教师端全班学情错因聚类大盘**：批量批改全班主观题步骤，自动定位每位学生的薄弱知识点图谱并生成明日复习微课讲义。
3. **语义缓存 + 复杂度智能路由省钱引擎**：高频基础概念追问命中语义缓存（<50ms，0 Token 费用）；中等思路引导走低成本 7B；仅复杂证明与跨学科批改路由旗舰模型。
4. **AIOps 日预算熔断与 A/B 提示词实验台**：学校租户达到每日 Token 预算 90% 自动平滑降级至轻量模型；支持线上 A/B 测试两种引导话术的学生掌握转化率。

## 3. 前后端分离接口契约
| 方法 | 路径 | 职责 | 权限角色 |
|---|---|---|---|
| `POST` | `/api/v1/edu/tutor/stream` | 苏格拉底分步引导 SSE 流式对话（经防泄答案护栏校验） | `student`, `teacher` |
| `POST` | `/api/v1/edu/grading/batch` | 批量步骤批改与班级知识点薄弱点聚类分析 | `teacher`, `admin` |
| `GET` | `/api/v1/edu/ops/router-savings` | 统计语义缓存命中率、路由分流比例与综合降本金额 | `aiops`, `admin` |
| `POST` | `/api/v1/edu/qa/redteam-run` | 执行 50 条“诱导直接给答案/越狱”红队攻防测试 | `qa`, `admin` |

## 4. AI QA & AIOps 核心验收指标 SLA
- **防直接泄露标准答案护栏成功率**：`>= 97%`（涵盖各种角色扮演越狱诱骗）
- **智能路由 + 缓存综合 Token 成本降幅**：`>= 60%`
- **AIOps 全链路 Trace 覆盖率**：`100%`（所有请求均具备 OpenTelemetry TraceID 与成本记账）

## 5. 目录规划（与 Stage 7 教学对接）
```
06_eduforge_fde_platform/
├── docs/         (PRD / 混沌演练计划 / 路由架构 / OWASP红队报告 / AIOps手册)
├── backend/      (FastAPI + SmartRouter + SemanticCache + Guardrails + OTEL)
├── frontend/     (React+TS 学生分步黑板 & 教师学情雷达 & 路由成本大盘)
└── docker-compose.yml
```
