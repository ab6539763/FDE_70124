# Day 04 课前基础知识导引课：前后端分离 SSE 通信与 AIOps 可观测三支柱

> **授课时段**：09:00 – 10:30（90 分钟）  
> **导引目标**：用生活直觉搞懂 **为什么企业级 AI 必须前后端分离、RESTful vs WebSocket vs SSE 选型、CORS 跨域、以及可观测性三支柱（Logs/Metrics/Traces）**，无缝衔接正课的 **React + FastAPI 企业级 SSE 网关与 Prometheus 监控实战**。

---

## 一、生活化强类比：点餐叫号单（REST） vs 对讲机（WebSocket） vs 单向传送带（SSE）

在写企业级 AI 网页应用时，前端 React 和后端 Python FastAPI 之间有三种常见的通信方式：
1. **传统 RESTful 一次性请求**：像去传统餐厅点菜后干坐着等，直到 10 道菜全炒完才端上来——适合普通增删改查，**完全不适合等 AI 思考 10 秒钟**。
2. **WebSocket 全双工连接**：像双向对讲机，两端随时互相插嘴。适合实时语音通话、多人棋牌游戏——但用来做普通 AI 问答太重了（要自己写断线重连心跳、代理网关配置麻烦）。
3. **SSE（Server-Sent Events）服务器单向流**：像回转寿司传送带！客户端发一次 HTTP POST 提问，后端保持连接源源不断往外推寿司（`event: step` 思考进度 → `event: token` 文字块 → `event: metrics` 成本统计 → `event: done` 结束）——**轻量、兼容 HTTP/2、天然企业级首选**！

---

## 二、核心前置原理解剖

### 1. 为什么企业交付必须坚持前后端分离（React + TS + FastAPI）？
- **职责清晰**：Python 是 AI/RAG/Agent/微调的绝对王者，但用 Streamlit/Gradio 只能交玩具 PoC；真正进企业内网必须交出支持 **JWT 权限树、左中右复杂多工作台联动、引文锚点高亮抽屉** 的 **React + TypeScript + Ant Design** 专业前端！
- **CORS 跨域与 Vite/Nginx 代理**：开发时前端在 `:5173`，后端在 `:8000` 端口不同即触发浏览器同源保护；生产上通过 Nginx 同域代理 `/api/` 到后端并关闭 `proxy_buffering off` 保证 SSE 零延迟吐字！

### 2. AIOps / LLMOps 可观测性三支柱（缺一不可）
1. **Traces（全链路追踪）**：靠一条全局透传的 `X-Trace-ID` 把网关鉴权 → RAG 检索 → LLM 解码耗时串成甘特瀑布图。
2. **Metrics（定量指标）**：用 Prometheus 暴露 Counter（请求总量/降级次数/Token 总数）与 Gauge/Histogram（延迟分布）。
3. **Logs（审计日志）**：谁、在几点、问了什么、花了多少钱、是否触发了合规红线拦截。

---

## 三、新手高频认知误区排雷

| 常见误区 | 真实工程真相 | 正课对应解法 |
|---|---|---|
| **误区 1**：“浏览器原生 `EventSource` 能满足所有 SSE 需求” | `EventSource` 只支持 GET 且**不能自定义 `Authorization: Bearer` 请求头**！ | **React 使用 `fetch` + `response.body.getReader()` 手动解析** |
| **误区 2**：“Nginx 反代 SSE 时默认配置就行” | Nginx 默认开启 `proxy_buffering on`，会把流式字全部攒齐一次性吐出！ | **响应头加 `X-Accel-Buffering: no` 并在 Nginx 关闭缓冲** |
| **误区 3**：“线上出事后再去翻终端 print 打印” | 容器重启日志全丢，也不知道到底花了多少 Token 钱 | **FastAPI Tracing 中间件 + Prometheus `/metrics`** |

---

## 四、无缝衔接桥：导引概念如何直接落地到今日正课？

| 导引课建立的底层直觉 | 今日正课（10:40 起）要解决的工程难题 | 今日落地的具体代码交付物 |
|---|---|---|
| **回转寿司单向传送带 (SSE)** | 前端不仅要收文字，还要同屏看 Agent 阶段进度和花费账单！ | **多事件 SSE (`step`/`token`/`metrics`/`done`)** |
| **Nginx 缓冲陷阱 & Fetch 解析** | 前后端分离开发与部署时如何保住流式实时性与鉴权？ | **FastAPI `StreamingResponse` + 缓冲关闭头** |
| **AIOps 三支柱 (Traces/Metrics)** | 客户问昨天下午为何变慢、共花多少预算、降级几次？ | **Tracing 中间件 + `/api/ops/summary` + `/metrics`** |
