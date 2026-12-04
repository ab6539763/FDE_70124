# Day 01 代码实操记录与验收清单

> **实操环境**：Python 3.12 · 工作目录 `curriculum/stage01_foundation_fde_vibecoding/day01_fde_panorama_aipm_llm_api/code`  
> **配套录屏**：见同目录 `exports/day01_lab_demo.gif`（由工具链真机执行以下全部命令实时录制）。

---

## 一、核心命令与实测输出日志

### 1. 运行企业级流式 LLM 网关（含正常 SSE 与 429 自动重试）
```bash
python3 llm_gateway.py
```
预期关键输出：
- 成功解析分块流式文本并返回完整响应
- 输出完整 `StreamMetrics`：`TraceID`、`Prompt` / `Completion` Token 数、`TTFT`、`Total ms`、`Cost(¥)`
- 模拟 1 次 `429` 故障后自动完成 `retries=1` 并成功恢复，`fallback_triggered=False`

### 2. 运行 AI PM 商业价值与 Token ROI 测算器
```bash
python3 roi_calculator.py
```
预期关键输出：
- 自动折算日 Token 成本与年 Token 成本
- 计算年度人工工时节省、净收益、回本周期（月）与 ROI 百分比
- 输出立项推荐评级：`P0 强烈推荐立项`

### 3. 运行全量自动化单元测试
```bash
python3 -m pytest test_day01.py -v
```
预期关键输出：
- `test_sse_parser_extracts_content_and_stops_on_done` PASSED
- `test_gateway_stream_and_cost_tracking` PASSED
- `test_gateway_retries_and_recovers` PASSED
- `test_gateway_circuit_breaker_fallback` PASSED
- `test_ai_pm_roi_evaluation` PASSED
- `5 passed`（退出码 `0`）

---

## 二、课堂实操验收核对表

- [ ] 能够向非技术客户解释 Token 计费、TTFT 与 TPOT 的含义
- [ ] 能够使用 `roi_calculator.py` 评估一个 AI 需求的商业回本周期
- [ ] 理解 SSE `data: {...}\n\n` 与 `[DONE]` 结束标志，能够处理断流与 JSON 异常
- [ ] 验证通过指数退避重试与熔断降级兜底机制
