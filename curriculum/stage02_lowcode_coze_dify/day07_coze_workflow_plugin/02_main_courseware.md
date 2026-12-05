# Day 07 正课深度精讲：Coze 深度工作流、自定义 OpenAPI Plugin 与渠道发布

> **授课时段**：10:40 – 16:30  
> **核心技术栈**：Coze Workflow 分支与循环 · Slot Filling 槽位追问 · OpenAPI 3.1 Schema · FastAPI 鉴权插件 · 飞书/企微卡片交互

---

## 第一章：Coze 自定义 Plugin 的工程最佳实践

在企业实战中，Coze 插件市场里的通用联网搜索远远不够用，FDE 最核心的价值在于**把企业内部 ERP / 订单系统 / WMS 库存包装成安全的 OpenAPI Plugin**：
1. **契约先行（Pydantic 模型生成 OpenAPI Schema）**：
   - 使用 `OrderCheckRequest` 明确限定 `order_id` 格式 `^ORD-\d{4}-\d{3}$` 与 `user_id`；
   - FastAPI 启动即自动生成标准化 JSON/YAML OpenAPI 3.1 规范，直接粘贴导入 Coze「基于已有服务创建插件」。
2. **双层安全拦截**：
   - **第一层（网关密钥校验）**：核验请求头 `X-Plugin-Key`（或 OAuth2 Bearer Token），未授权返回 `401`。
   - **第二层（行级归属越权校验）**：核验 `order["user_id"] == req.user_id`，即使大模型被 Prompt Injection 诱导传入别人订单号，Plugin 后端依然铁面无私返回 `403`！

---

## 第二章：多轮槽位追问与卡片交互设计（`SlotConversationState`）

在 `code/coze_order_plugin.py` 中我们复现了 Coze 工作流最常用的“追问-收集-触发”状态机：
- Turn 1 用户只说“买的耳机有问题” → 缺 `order_id` → 阻塞触发，追问订单号；
- Turn 2 用户补充“ORD-2026-002” → 命中正则填充 `order_id`，但缺 `issue_type` → 继续追问具体原因；
- Turn 3 用户补充“外包装破损” → `ready_for_plugin = True` → 触发 FastAPI 插件返回结构化数据与快捷操作卡片按钮（`["申请极速售后", "查看物流轨迹", "转人工专员"]`）。
