# 项目 #3：零售电商全链路智能体平台 `OmniRetail-FDE`（Stage 2 · 架构与 PRD 交付蓝图）

> **关联阶段**：Stage 02（Day 06–12 Coze 扣子 + Dify 低代码工作流编排 & Headless BFF 接入）  
> **交付标准**：React 18 + TypeScript + Ant Design 5 + Python FastAPI Headless BFF 网关 + Coze/Dify DSL 双编排可切换前后端分离平台。

## 1. FDE 系统架构拓扑

```mermaid
flowchart LR
  C[消费者 / 电商客服 / 运营主管] --> FE[React+TS 导购与售后中台]
  FE -->|JWT + SSE| BFF[FastAPI Headless BFF 网关<br/>租户鉴权 · 限流 · 静态兜底]
  BFF -->|DSL / Workflow API| DIFY[Dify Chatflow 私有化引擎]
  BFF -->|Bot v3 API| COZE[Coze 扣子工作流引擎]
  DIFY & COZE -->|OpenAPI Plugin| ERP[FastAPI 商品SKU & 订单ERP后端]
  BFF --> OBS[意图准确率 QA & 限流降级监控]
```

## 2. AI PM 产品需求拆解（PRD 核心模块）
1. **多轮智能导购与结构化商品卡片**：识别预算、场景、尺码与偏好，动态调用商品搜索 Plugin，并在 React 前端渲染可加购的结构化 SKU 卡片。
2. **售后退换货自动定责工作台**：自动核验订单签收天数、商品类目与物流破损凭证，按平台规则判定“极速退赔 / 寄回检测 / 人工升级”。
3. **Coze / Dify 双编排热切换与 DSL Git 治理**：后端 BFF 抽象统一对话协议，支持一线运营在后台灰度切换 Dify 或 Coze 编排流，并提供 DSL 环境变量与密钥静态扫描器。
4. **高并发限流与毫秒级静态兜底**：当大促并发激增触发第三方编排限流或超时（>3s）时，BFF 自动降级为本地高频 FAQ 规则引擎，保障用户端零白屏。

## 3. 前后端分离接口契约
| 方法 | 路径 | 职责 | 权限角色 |
|---|---|---|---|
| `POST` | `/api/v1/retail/chat/stream` | Headless BFF 透传 Dify/Coze 流式输出并注入商品卡片事件 | `customer`, `agent` |
| `POST` | `/api/v1/retail/plugins/order-check` | 供 Coze/Dify 调用的订单状态与退赔资格核验 OpenAPI Plugin | `service` |
| `POST` | `/api/v1/retail/dsl/lint` | 审计 Dify YAML DSL 隐私密钥与超时配置合规性 | `pmo`, `admin` |
| `POST` | `/api/v1/retail/evals/intent` | 批量跑电商黄金问法集检验导购/售后意图识别准确率 | `qa`, `admin` |

## 4. AI QA 核心验收指标 SLA
- **导购与售后意图识别准确率**：`>= 93%`
- **优惠券/退赔金额防越权准确率**：`100%`（金额校验完全由 FastAPI 确定性代码控制，不信任模型算术）
- **外部编排超时自动降级耗时**：`< 100ms`

## 5. 目录规划（与 Stage 2 教学对接）
```
03_omniretail_fde_platform/
├── docs/          (PRD / 7天PoC排期 / BFF架构 / QA报告 / 降级手册)
├── workflows/     (Dify YAML DSL + Coze OpenAPI Plugin Schema)
├── backend/       (FastAPI Headless BFF + 商品/订单 SQLite + 压测脚本)
├── frontend/      (React+TS 导购商品卡 & 售后定责工作台)
└── docker-compose.yml
```
