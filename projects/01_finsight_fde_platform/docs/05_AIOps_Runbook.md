# FinSight-FDE AIOps 可观测性与生产运维手册（05_AIOps_Runbook.md）

---

## 一、Prometheus 指标字典（`/metrics`）

| 指标名称 | 类型 | 含义 | 告警建议阈值 |
|---|---|---|---|
| `finsight_requests_total` | Counter | 平台总处理请求数 | 突发下跌至 0 触发断流告警 |
| `finsight_tokens_total` | Counter | 累计输入+输出 Token 消耗量 | 单日超预算 85% 邮件/企微预警 |
| `finsight_cost_cny_total` | Counter | 累计折算人民币模型费用 | 异常尖峰触发限流保护 |
| `finsight_guardrail_blocks_total` | Counter | 注入与合规红线拦截总次数 | 10 分钟激增 > 20 次触发安全溯源 |
| `finsight_avg_latency_ms` | Gauge | 平均响应处理耗时 (ms) | 持续 > 1500ms 排查知识库/上游 API |

---

## 二、高频故障排障与应急降级 SOP

1. **上游 LLM API 超时 / 429 限流**：
   - 将环境变量切换至 `LLM_MODE=demo`（或开启自动降级开关），后端立即依托本地 Hybrid RAG 真实原文检索与确定性财务工具保障投研查证不中断。
2. **SSE 前端吐字卡顿、整段一次性弹出**：
   - 检查 `frontend/nginx.conf` 是否保留 `proxy_buffering off;` 及 `proxy_cache off;`。
3. **RBAC 越权投诉排查**：
   - 使用 `admin` 账号进入「AIOps 可观测与审计大盘」过滤 `status_code=403` 或根据用户提供的 `TraceID` 定位访问链路与审批流水。
