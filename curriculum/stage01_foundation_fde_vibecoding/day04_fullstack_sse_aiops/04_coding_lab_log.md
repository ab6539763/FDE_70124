# Day 04 代码实操记录与验收清单

> **实操环境**：Python 3.12 + FastAPI + Uvicorn + TestClient · 工作目录 `curriculum/stage01_foundation_fde_vibecoding/day04_fullstack_sse_aiops/code/mini_ai_gateway`  
> **配套录屏**：见同目录 `exports/day04_lab_demo.gif`

---

## 一、核心命令与实测输出日志

### 1. 运行多事件 SSE 客户端与 Prometheus 指标核验
```bash
python3 demo_client.py
```
预期关键输出：
- 响应头回显自定义 `X-Trace-ID: tr-demo-normal-01`
- 完整解析 `step`、`token`、`metrics`、`done` 多事件流
- 故障注入请求触发 `fallback: true` 并打印最新 `fde_gateway_requests_total 2` 与 `fde_gateway_fallbacks_total 1`

### 2. 运行全量 FastAPI 接口自动化测试
```bash
python3 -m pytest test_day04.py -v
```
预期关键输出：`2 passed`（退出码 `0`）。
