# 项目 #3 · 全渠道零售导购与售后风控智能平台 `OmniRetail-FDE`

> **对应阶段**：Stage 02（Day 06 – Day 12 · Coze + Dify 企业级低代码编排与 Headless BFF 网关）  
> **工程形态**：企业级前后端分离全栈平台（React 18.3 + TypeScript 5.6 + Ant Design 5.22 + Tailwind CSS 3.4 ｜ FastAPI + SQLAlchemy + PyJWT + Prometheus）

---

## 一、快速本地启动与验收

### 1. 后端 FastAPI BFF 服务（端口 `8003`）
```bash
cd projects/03_omniretail_fde_platform/backend
python3 -m pytest tests -v
python3 -m uvicorn omni_app.main:app --host 127.0.0.1 --port 8003 --reload
```

### 2. 前端 React 工作台（端口 `5174`）
```bash
cd projects/03_omniretail_fde_platform/frontend
npm install
npm run build
npm run dev
```

### 3. 一键容器化部署与 Playwright E2E + GIF 实录
```bash
# 容器化交付
docker compose -f projects/03_omniretail_fde_platform/docker-compose.yml up --build

# 自动化浏览器端到端验收 + 实录 GIF 生成
python3 projects/03_omniretail_fde_platform/scripts/verify_e2e.py
```

---

## 二、演示账号与 RBAC 权限矩阵

| 用户名 | 密码 | 角色 | 权限边界 |
| :--- | :--- | :--- | :--- |
| `shopper_agent` | `shopper123` | 一线导购客服 | 使用智能导购 SSE 卡片流、提交售后评价；审批与压测开关返回 `403` |
| `ops_manager` | `ops123` | 运营风控主管 | 审核/驳回 `BLOCKED_ABUSE_HITL` 防薅工单、触发大促降级与并发演练 |
| `admin` | `admin123` | 平台系统管理员 | 全工作台全量读写、DSL 扫描与 Prometheus 运维大盘 |

---

## 三、五大工作台与交付清单

1. **智能导购工作台**：Dify / Coze 双无头引擎切换、`event: product_card` 真库商品卡片实时注入（彻底消灭价格幻觉）、刷单违规词前置 `400` 拦截。
2. **售后风控审批台 (HITL)**：四态确定性状态机（`INSTANT_REFUND` / `AUTO_REFUND_AFTER_RETURN` / `POLICY_REJECTED` / `BLOCKED_ABUSE_HITL`），`¥20` 自动现金补偿红线锁死并转人工审批。
3. **Dify DSL 治理台**：一键扫描 `workflows/dify_omni_aftersale.yml` 及草稿中的 `sk-`/`app-`/`Bearer` 密钥泄露与图悬空边。
4. **Intent QA 评测室**：一键重跑 10 题电商导购与黑产对抗黄金评测集，卡点验证 **意图准确率 `>=93%`、防薅拦截 `100%`、降级响应 `<100ms`**。
5. **AIOps 运行监控台**：TokenBucket 突发 `429` 限流模拟、全站 `<100ms` 静态降级演练开关与 `/metrics` Prometheus 原始暴露。

---

## 四、FDE 企业文档体系
- [`01_AI_PM_PRD.md`](./docs/01_AI_PM_PRD.md)
- [`02_AI_PMO_Delivery_Plan.md`](./docs/02_AI_PMO_Delivery_Plan.md)
- [`03_FDE_Architecture_Design.md`](./docs/03_FDE_Architecture_Design.md)
- [`04_AI_QA_Test_Report.md`](./docs/04_AI_QA_Test_Report.md)
- [`05_AIOps_Runbook.md`](./docs/05_AIOps_Runbook.md)
