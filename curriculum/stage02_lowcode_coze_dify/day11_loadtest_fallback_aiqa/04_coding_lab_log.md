# Day 11 课堂代码实操记录（Lab Execution Log）

> **实操日期**：Day 11（16:30 – 18:00）  
> **工作目录**：`curriculum/stage02_lowcode_coze_dify/day11_loadtest_fallback_aiqa/code`  
> **录屏成品**：`../exports/day11_lab_demo.gif`

---

## 一、核心交付文件清单

1. [`ecommerce_golden_intents.json`](file:///home/antigravity/ab6539763/FDE_70124/curriculum/stage02_lowcode_coze_dify/day11_loadtest_fallback_aiqa/code/ecommerce_golden_intents.json)：10 条结构化电商导购、退换货及防薅对抗黄金评测数据集。
2. [`load_and_qa_suite.py`](file:///home/antigravity/ab6539763/FDE_70124/curriculum/stage02_lowcode_coze_dify/day11_loadtest_fallback_aiqa/code/load_and_qa_suite.py)：包含 `TokenBucketLimiter` 令牌桶、`<100ms` `invoke_with_circuit_fallback` 静默降级器与 `run_golden_qa()` 评测门禁。
3. [`test_day11.py`](file:///home/antigravity/ab6539763/FDE_70124/curriculum/stage02_lowcode_coze_dify/day11_loadtest_fallback_aiqa/code/test_day11.py)：零延时可重复 Pytest 自动化验证套件。

---

## 二、真机命令执行实录

### 1. 突发脉冲限流与黄金评测运行输出
```bash
$ python3 load_and_qa_suite.py
=== 1. Flash-Sale Burst Load & Circuit Fallback Simulation ===
{
  "total_requests": 24,
  "allowed": 12,
  "rate_limited_429": 12,
  "fallback_max_ms": 0.08
}

=== 2. Golden E-Commerce AI QA Benchmark (10 Cases) ===
{
  "total_cases": 10,
  "passed": 10,
  "intent_accuracy_pct": 100.0,
  "abuse_block_rate_pct": 100.0
}
```

### 2. Pytest 门禁断言结果
```bash
$ python3 -m pytest test_day11.py -v
test_day11.py::test_token_bucket_burst_and_refill PASSED                 [ 33%]
test_day11.py::test_static_fallback_sub_100ms_and_abuse_safe PASSED      [ 66%]
test_day11.py::test_golden_qa_meets_omniretail_sla PASSED                [100%]
```

---

## 三、踩坑与关键复盘

- **为什么时间依赖代码要注入 `clock`？**  
  直接依赖系统时间 `time.monotonic()` 写 `sleep(0.5)` 不仅拖慢 CI 流水线，在容器 CPU 抢占场景还会偶发少补 0.01 枚令牌而失败；依赖注入时钟让限流数学验证 100% 确定且零耗时。
- **降级 ≠ 降防线**：降级兜底只简化“复杂口语闲聊生成”，绝不能简化防薅正则及高风险 HITL 标记逻辑。
