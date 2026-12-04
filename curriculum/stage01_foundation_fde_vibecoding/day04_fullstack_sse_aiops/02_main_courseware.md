# Day 04 正课深度精讲：前后端分离 SSE 架构与 AIOps 可观测性底座

> **授课时段**：10:40 – 16:30  
> **核心技术栈**：FastAPI 异步架构 · 多事件 SSE 协议 · React `ReadableStream` · CORS & Nginx 无缓冲 · Tracing 中间件 · Prometheus `/metrics`

---

## 第一章：企业级 FastAPI 异步微服务分层与多事件 SSE 协议

在大型企业项目中，一个生产级 AI 接口不能只吐纯字符串，而应该采用**结构化多事件 SSE 协议**：

```text
event: step
data: {"trace_id": "tr-demo-01", "stage": "auth_context", "message": "鉴权通过并组装系统上下文"}

event: token
data: {"delta": "前后端采用 ", "index": 0}

event: metrics
data: {"trace_id": "tr-demo-01", "ttft_ms": 14.2, "total_ms": 48.5, "tokens": 112, "cost_cny": 0.000896, "fallback": false}

event: done
data: {"trace_id": "tr-demo-01", "status": "completed"}
```

### 为什么这么设计？
1. **步骤透明化（`step`）**：用户等待大模型推理时，前端即时展示“正在检索金融财报 → 正在执行财务校验”，大幅缓解焦虑感。
2. **增量吐字（`token`）**：实时拼接正文并支持中途停止生成（AbortController）。
3. **实时账本（`metrics`）**：流结束瞬间把本轮真实耗时、Token 与估算成本送达前端或审计台。

---

## 第二章：React + TypeScript 工业级消费端关键细节

由于浏览器原生 `EventSource` 不支持 `POST` Body 传参和携带 `Authorization: Bearer <token>` 请求头，企业级 React 前端统一使用 **`fetch` + `ReadableStream`**：
- 读取 `const reader = response.body.getReader();` 和 `TextDecoder("utf-8")`；
- 手动按 `\n\n` 边界切分完整事件帧（防止 TCP 拆包导致半个 JSON 字符串解析出错！）；
- 按 `event:` 类型分发更新 React 组件的 `steps`、`answerText`、`metrics` 状态。

---

## 第三章：AIOps 可观测性底座（Tracing + Prometheus `/metrics`）

在 `code/mini_ai_gateway/app.py` 中，我们从零手写了全企业可复用的可观测底座：
1. **`trace_id_middleware` 中间件**：
   - 自动提取上游传入的 `X-Trace-ID` 或生成唯一 `tr-xxxxxxxxxx`；
   - 计算整次请求耗时写入响应头 `X-Process-Time-Ms`，即使流式请求也能精准贯穿审计。
2. **结构化指标采集账本 `TelemetryStore`**：
   - 实时记录 `total_requests`、`fallback_count`（熔断降级次数）、`total_tokens`、`total_cost_cny` 与延迟列表。
3. **标准 Prometheus Exposition Format（`/metrics`）**：
   - 输出标准 `counter` / `gauge` 文本指标（`fde_gateway_requests_total`, `fde_gateway_fallbacks_total`, `fde_gateway_tokens_total`, `fde_gateway_cost_cny_total`, `fde_gateway_avg_latency_ms`），可零改造直接被企业现有的 Prometheus + Grafana 抓取告警！
