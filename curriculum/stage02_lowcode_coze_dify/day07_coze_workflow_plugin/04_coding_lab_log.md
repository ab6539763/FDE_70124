# Day 07 代码实操记录与验收清单

> **实操环境**：Python 3.12 + FastAPI + Pydantic v2 · 工作目录 `curriculum/stage02_lowcode_coze_dify/day07_coze_workflow_plugin/code`  
> **配套录屏**：见同目录 `exports/day07_lab_demo.gif`

---

## 一、核心命令与实测输出日志

### 1. 运行 Coze 订单插件 OpenAPI 导出与三轮槽位收集演示
```bash
python3 coze_order_plugin.py
```
预期关键输出：
- 导出 OpenAPI Paths: `['/plugins/order-check']`
- 3 轮对话逐步填满 `order_id` 与 `issue_type` 后成功调用 FastAPI Plugin 返回 `ORD-2026-002` 与 `card_actions`

### 2. 运行 Day 07 自动化安全与功能测试
```bash
python3 -m pytest test_day07.py -v
```
预期关键输出：`2 passed`（退出码 `0`）。
