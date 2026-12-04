# Day 04 讲师一步一步带练笔记（16:30 – 18:00 · 五步闭环教学法）

> **带练目标**：亲手跑通 FastAPI 多事件 SSE 微服务，触发注入故障验证降级链路，并实时核验 `/metrics` Prometheus 文本指标增量。

---

## Step 1 · 先跑通基线（15分钟 · Green Run）

1. 进入 `curriculum/stage01_foundation_fde_vibecoding/day04_fullstack_sse_aiops/code/mini_ai_gateway`。
2. 运行流式与监控演示客户端：
   ```bash
   python3 demo_client.py
   ```
   - 引导学员核对三部分输出：正常 SSE 多事件推流、故障注入降级 Metrics、以及标准 Prometheus `/metrics` 指标文本。
3. 运行全量接口测试：
   ```bash
   python3 -m pytest test_day04.py -v
   ```

---

## Step 2 · 逐层拆解核心逻辑（20分钟 · Anatomy）

1. 打开 [`app.py`](./code/mini_ai_gateway/app.py)，重点剖析 `@app.middleware("http")` 的 `X-Trace-ID` 透传机制与 `StreamingResponse` 必须附带的 `Cache-Control: no-cache`、`X-Accel-Buffering: no`。
2. 讲解 `TelemetryStore.to_prometheus_text()` 如何输出规范的 `# HELP`、`# TYPE` 与指标数值。

---

## Step 3 · 故意制造典型报错（20分钟 · Controlled Failure）

1. **故障 A：模拟上游模型限流（`simulate_fault=True`）**
   - 观察 `event: step` 推送 `circuit_breaker` 通知，最终仍返回正常可解析的降级答案和 `fallback: true` 埋点。
   - 同时查看 `/metrics` 中 `fde_gateway_fallbacks_total` 计数立即 `+1`！
2. **故障 B：缺少 `X-Accel-Buffering: no` 导致的线上“假流式”事故复盘**
   - 用白板画出 Nginx Proxy Buffering 把所有 chunk 攒到最后 1ms 一起吐给前端的常见线上坑。

---

## Step 4 · 排查定位与修复演练（15分钟 · Debug & Recover）

带领学员检查 `test_day04.py` 如何在测试前清空 `STORE` 状态避免测试间互相污染，并验证接口返回码、响应头与指标增量 100% 精准。

---

## Step 5 · 当堂变式挑战（20分钟 · Challenge）

- 在 `TelemetryStore` 中增加一个按模型名称统计调用次数的字段，并在 `/api/ops/summary` 接口中返回各模型使用分布，再补充一条 `pytest` 断言验证！
