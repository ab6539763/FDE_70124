# Day 09 代码实操记录与验收清单

> **实操环境**：Python 3.12 + FastAPI · 工作目录 `curriculum/stage02_lowcode_coze_dify/day09_headless_bff_react_sse/code`  
> **配套录屏**：见同目录 `exports/day09_lab_demo.gif`

---

## 一、核心命令与实测输出日志

### 1. 运行 Headless BFF 网关流式卡片注入演示
```bash
python3 bff_gateway.py
```
预期关键输出：
- 状态码 `200`, `Content-Type: text/event-stream; charset=utf-8`
- 依次输出 `event: step`、`event: product_card`（精准命中洗烘一体机 ¥3299）、`event: token` 与 `event: done`

### 2. 运行 Day 09 单元测试
```bash
python3 -m pytest test_day09.py -v
```
预期关键输出：`2 passed`（退出码 `0`）。
