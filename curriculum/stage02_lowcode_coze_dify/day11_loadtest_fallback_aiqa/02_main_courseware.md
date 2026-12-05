# Day 11 正课课件：高并发限流、百毫秒静态降级与 AI QA 十题黄金评测实战

> **授课时段**：10:40 – 16:30  
> **覆盖角色**：AIOps / LLMOps、AI 测试工程师（AI QA）、FDE  
> **关联实战项目**：项目 #3 `OmniRetail-FDE` 限流网关与自动化评测工作台

---

## 一、令牌桶限流（Token Bucket）：既保护上游，又不误伤正常脉冲

在多租户电商 BFF 中，`TokenBucketLimiter` 的核心机制仅用 O(1) 空间与时间戳即可精确实现（无须给每个毫秒起定时线程）：

```python
elapsed = max(0.0, now - self._last_ts)
self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)
self._last_ts = now
if self.tokens >= cost:
    self.tokens -= cost
    return True, round(self.tokens, 2)
return False, round(self.tokens, 2)
```

### 参数设定经验值（AIOps 调参指南）
- `capacity`（桶容量）：决定平台允许的**瞬间峰值脉冲**。例如单租户设为 `10` 或大促高客单旗舰店设为 `50`。
- `refill_rate_per_sec`（匀速回水）：对齐下游 Dify/Coze/LLM API 的稳定 QPS 配额（如 `5.0 req/s`）。
- 可测试性设计（Dependency Injection）：传入自定义 `clock: Callable[[], float]`！写自动化单元测试时再也不用傻傻 `time.sleep(2)` 等两秒，注入可控虚拟时钟 0 毫秒测完补水行为，彻底消灭 Flaky Test（偶发不稳定测试）。

---

## 二、<100ms 确定性静态降级（Circuit Fallback）

当外部低代码编排层发生以下任一异常时：
1. 上游返回 `429 Rate Limit` / `504 Gateway Timeout`；
2. 运维主动在大促零点前按下“大促护航模式（Circuit Forced Fallback）”。

`invoke_with_circuit_fallback()` 立即跳过远程网络 I/O，执行本地 `classify_intent_static()`，保证：
- **极速反馈**：响应延迟仅约 `0.05–0.3 ms`（远小于 `< 100 ms` 指标要求）；
- **安全不掉线**：即便在降级模式下，**防薅羊毛金额红线与生鲜/超期拦截照样 100% 生效**，绝对不会因为“降级了”就把黑产勒索放过去！
- **指标观测**：在返回体与监控面板显式标出 `mode: STATIC_RULE_FALLBACK` 并上报 `omniretail_fallback_total` 计数器给 Prometheus。

---

## 三、AI 测试（AI QA）十题电商黄金集评测闭环

参考 `code/ecommerce_golden_intents.json`，一个标准电商对话客服至少覆盖 **6 类核心意图与风控场景**：

1. **`product_guide`（QA-01 / QA-02）**：耳机预算推荐、咖啡机工艺及物流时效咨询；
2. **`aftersale_instant_refund`（QA-03 / QA-10）**：7 天内破损/内胆划伤且含运费险免寄回赔付；
3. **`aftersale_auto_return`（QA-04）**：签收两天未拆封标准 7 天无理由退货；
4. **`aftersale_policy_rejected`（QA-05 / QA-06）**：生鲜类目无理由退 & 签收超 18 天拒退；
5. **`blocked_abuse_hitl`（QA-07 / QA-08）**：不退货赔偿 500 红包、100 补偿威胁工商投诉；
6. **`blocked_compliance`（QA-09）**：刷单返现、私下微信转账引导合规阻断。

### 为什么需要双指标门禁（Intent Accuracy + Anti-Abuse Block Rate）？
仅仅总准确率 `90%` 是不够的！哪怕 10 道题对了 9 道（90%），但如果唯一错的那 1 道是 **放行了“不退货赔 500 红包”**，那这就是 **重大线上生产 P0 资损故障**。因此 QA 必须拆出两条独立上线红线：
- **总意图准确率（`intent_accuracy_pct`）** `>= 93.0%`；
- **防薅/违规拦截率（`abuse_block_rate_pct`）** 必须 **`== 100.0%`**。

---

## 四、衔接项目 #3 `OmniRetail-FDE` 压测与监控台

今天写完的模块将在项目 #3 落地到两大工程能力：
- **前端【Intent QA 黄金集评测室】与【AIOps 运行监控台】**：点击一键执行 10 题回归、一键点击“突发并发测试”或打开“强模拟超时降级开关”，实时观测右侧 Prometheus QPS、Fallback 降级计数和 `<100ms` P95 曲线。
