# 05 · AIOps 生产运维与大促护航手册（AIOps Runbook）

> **文档角色**：AIOps / LLMOps 运维工程师  
> **目标**：保障大促峰值期间主交易与售后风控 99.99% 高可用

---

## 一、核心监控端点与 Prometheus 关键指标

- **健康探针**：`GET /health` → 返回 `{"status": "ok", "service": "omniretail-fde-backend", "fallback_mode": false}`。
- **实时看板 JSON**：`GET /api/v1/retail/ops/summary`
- **标准 Prometheus 输出**：`GET /metrics`
  - `omniretail_chat_requests_total`：总导购请求数
  - `omniretail_aftersale_evals_total`：总售后裁决执行次数
  - `omniretail_abuse_blocked_total`：防薅勒索成功阻断工单数
  - `omniretail_rate_limited_total`：令牌桶触发 429 拦截保护次数
  - `omniretail_fallback_total`：触发 `<100ms` 静态兜底切换次数

---

## 二、常见故障应急响应 SOP

1. **告警 P1：下游 Dify/Coze 大量报 504 或 P95 突破 2500ms**  
   - **一线动作**：登录 `admin` 账号进入【AIOps 运行监控台】，打开“大促护航降级演练模式”开关或直接调用 `POST /api/v1/retail/ops/chaos` 将 `force_fallback` 置为 `true`。  
   - **效果**：0.1 秒内所有导购与售后查询直接运行于进程内 `<1ms` 本地确定性状态机，全站毫秒级恢复丝滑体验。
2. **告警 P2：单租户异常并发脉冲打满资源**  
   - **一线动作**：检查 `/metrics` 中 `omniretail_rate_limited_total` 是否快速抬升；确认恶意 IP 后按需调整 `TokenBucketLimiter` 桶水位。
