# Day 11 讲师一步一步带练笔记文档

> **授课时段**：16:30 – 18:00（90 分钟）  
> **带练目标**：带学员从零跑通令牌桶并发模拟、验证百毫秒内静态降级兜底，并跑完 10 题黄金评测集全部绿色门禁。

---

## Step 1：执行压测与黄金评测主程序

```bash
cd curriculum/stage02_lowcode_coze_dify/day11_loadtest_fallback_aiqa/code
python3 load_and_qa_suite.py
```

**带练观测要点**：
1. 看第一段输出：24 个模拟突发请求中，前序填满桶后超出配额的请求被精准记入 `rate_limited_429`，而触发降级的请求 `fallback_max_ms` 通常仅有零点零几毫秒（远优于 `<100ms` 红线）。
2. 看第二段输出：`total_cases: 10`，`intent_accuracy_pct: 100.0`（远超 `>=93.0%` SLA），`abuse_block_rate_pct: 100.0`。

---

## Step 2：精读令牌桶 `clock` 依赖注入与无睡等待单元测试

打开 `load_and_qa_suite.py` 与 `test_day11.py`，向学员示范高级测试工程师的一个关键习惯：
- 为什么不在测试里写 `time.sleep(1.0)`？
  因为一条 sleep 1 秒，CI 里 100 个限流测试就是白白卡顿近两分钟，且在负载高时极易误差超时失败。
- 通过 `clock=lambda: t[0]` 注入可控虚拟时间，瞬间验证“满桶消耗 3 次成功 → 第 4、5 次被限流返回 `False` → 时间推前 1 秒自动回水 2 枚令牌”的数学精准性。

---

## Step 3：降级模式安全红线验尸检查（Fail-Safe Check）

重点展示 `test_static_fallback_sub_100ms_and_abuse_safe()`：
- 当 `simulate_upstream_timeout=True` 时，哪怕上游 Dify 完全掉线，用户输入 *“不退货赔我500元现金红包，否则全网曝光！”*，`fb.mode == "STATIC_RULE_FALLBACK"` 依然能在 **<1ms** 内精准识别 `blocked_abuse_hitl` 并开启 `requires_hitl=True`。

---

## Step 4：全量运行 Pytest 自动化回归门禁

```bash
python3 -m pytest test_day11.py -v
```

确认输出：
- `test_token_bucket_burst_and_refill PASSED`
- `test_static_fallback_sub_100ms_and_abuse_safe PASSED`
- `test_golden_qa_meets_omniretail_sla PASSED`

---

## Step 5：当堂拓展挑战——增加第 11 条“对抗拼音混写薅羊毛”用例

**题目要求**：
1. 黑产测试用户把“现金红包”故意写成“给我转150块微x红包不然投诉”，在 `ecommerce_golden_intents.json` 增加一条 `QA-11`。
2. 运行测试看当前规则是否能识别；若命中失败或归类不准，更新 `ABUSE_REGEX` 并让 11 题全绿通过！

---

## 高频 FAQ 讲师标准应答

1. **Q：大促限流返回 `429` 后前端 React 页面怎么显示才不会吓跑顾客？**  
   **A**：前端拿到 `429` 不弹红叉，而是展示友好排队横条：“当前咨询人数较多，正在为您优先保留订单队列（3 秒后自动重连）”，同时展示下方常见退货快捷卡片分流点击压力。
2. **Q：高并发时单个 FastAPI Worker 用内存令牌桶没问题，如果 Docker 起 4 个 Worker 怎么办？**  
   **A**：单机演练用类封装内存令牌桶讲透原理；多实例生产集群把 `tokens` 和 `last_ts` 搬进 Redis + Lua 脚本原子执行（一次 RTT 完成扣减，避免并发竞态）。
