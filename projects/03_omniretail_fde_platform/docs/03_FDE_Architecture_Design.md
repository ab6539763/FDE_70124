# 03 · FDE 企业级前后端分离架构设计说明书（OmniRetail-FDE）

> **文档角色**：FDE（前置部署工程师）  
> **技术栈**：React 18.3 + TypeScript 5.6 + Vite 6 + Ant Design 5.22 + Tailwind CSS 3.4 ｜ Python 3.12 + FastAPI + SQLAlchemy (SQLite/PostgreSQL) + PyJWT

---

## 一、系统三层 Headless 解耦拓扑

```
  [浏览器 React 18 工作台 (Vite/Nginx)]
         │  携带平台自有 HS256 JWT + 消费多事件 SSE
         ▼
  [FastAPI Headless BFF 网关 (/api/v1/retail/*)]
    ├── security.py      JWT 验签 + 三级 RBAC (shopper_agent / ops_manager / admin)
    ├── rate_limit.py    TokenBucketLimiter (按租户突发限流防雪崩)
    ├── orchestrator.py  Dify/Coze 双引擎路由 + 违规拦截 + 真库 SKU 卡片注入 + <100ms 兜底
    ├── aftersale_rules  电商四态 FSM 状态机 + ¥20 防薅红线 + HITL 工单入库
    ├── dsl_linter.py    Dify YAML DSL 合规检查与孤岛/明文密钥扫描
    ├── qa_runner.py     10 题电商黄金评测集打分引擎
    └── telemetry.py     Prometheus /metrics 计数器与降级延时采集
         │
         ▼
  [数据与无头编排底座]
    ├── SQLite / PostgreSQL (SKUs, Orders, AftersaleTickets, EvalRuns, AuditLogs)
    └── Coze / Dify 无头编排工作流 (workflows/*.yml, *.yaml)
```

---

## 二、核心数据库模型（`omni_app/db/models.py`）

1. **`RetailSku`**：真实在库商品表（`sku_code`, `name`, `category`, `price_cny`, `stock`, `highlights`, `shipping_tag`），杜绝 LLM 胡编价格。
2. **`RetailOrder`**：真实用户订单（`order_id`, `sku_code`, `item_name`, `category`, `amount_cny`, `days_since_delivery`, `has_shipping_insurance`, `status`）。
3. **`AftersaleTicket`**：售后裁决与 HITL 待审工单表（`ticket_no`, `order_id`, `claim_text`, `decision`, `refund_amount_cny`, `requires_hitl`, `hitl_status`, `policy_citation`, `reason`, `reviewed_by`）。
4. **`EvalRunRecord`**：AI QA 黄金集历史回归打分记录。

---

## 三、多事件 SSE 与 Headless 安全基线

- **导购流式接口**：`POST /api/v1/retail/chat/stream` 按严格帧序推送：
  1. `event: step`（汇报鉴权、引擎选型 `dify`/`coze` 或 `STATIC_RULE_FALLBACK` 状态）
  2. `event: product_card`（携带真实数据库匹配出的 `RetailSku` 卡片 JSON 数组）
  3. `event: token`（分块推送自然语言导购说明）
  4. `event: done`（归档延时、模式并解除前端按钮禁用态）
- **第三方密钥永不出后端**：Coze Personal Access Token 与 Dify App Key 仅存在后端环境变量，React 客户端只认识当前登录平台颁发的企业级 JWT。
