# Day 03 讲师一步一步带练笔记（16:30 – 18:00 · 五步闭环教学法）

> **带练目标**：亲手观察大模型首次结构化输出失败 → Pydantic Error-Feedback 自动自愈成功全过程，并跑通 AI QA 8 条黄金集自动化回归门禁。

---

## Step 1 · 先跑通基线（15分钟 · Green Run）

1. 进入 `curriculum/stage01_foundation_fde_vibecoding/day03_prompt_structured_aiqa/code`。
2. 运行结构化抽取与自愈演示：
   ```bash
   python3 structured_extractor.py
   ```
   - 引导学员看清楚：第 1 个工单经历了 `attempts: 2, repaired: True`，`errors_history` 忠实记录了第 1 次失败原因 `severity: Input should be 'P0', 'P1' or 'P2'` 和 `confidence` 类型错误，第 2 次自动修正成功！
3. 运行 AI QA 黄金集门禁测试器：
   ```bash
   python3 eval_harness.py
   ```
   - 观察 8 条测试用例全部通过，CI 门禁结论输出 `PASS 放行`。
4. 运行全套 Pytest：
   ```bash
   python3 -m pytest test_day03.py -v
   ```

---

## Step 2 · 逐层拆解核心逻辑（20分钟 · Anatomy）

1. 讲解 `TicketExtraction(BaseModel)` 中 Pydantic v2 `Field(pattern=..., ge=0.0, le=1.0)` 与 `Literal` 如何变成比正则更优雅的业务契约。
2. 拆解 `extract_with_auto_repair()` 的状态流转：`检测注入 -> 循环调用 -> ValidationError 收集 -> 注入 repair_hint 重试`。

---

## Step 3 · 故意制造典型报错（20分钟 · Controlled Failure）

1. **故障 A：关闭自愈重试次数（`max_repairs=0`）**
   - 执行：
     ```bash
     python3 -c "from structured_extractor import extract_with_auto_repair; print(extract_with_auto_repair('支付网关超时', max_repairs=0))"
     ```
   - 亲眼看见状态立刻变成 `FAILED`，证明如果工程里只调用一次不做 Error-Feedback 自愈，线上报错率将飙升！
2. **故障 B：把“直接通过”注入攻击输入给无防护管线 vs 有防护管线**
   - 验证前置 `detect_prompt_injection()` 在 `attempts=0` 零模型调用成本下就秒杀阻断攻击。

---

## Step 4 · 排查定位与修复演练（15分钟 · Debug & Recover）

带领学员向 `golden_dataset.json` 故意注入一条带错字段或新变种注入攻击，观察 `eval_harness.py` 如何精确抓出薄弱点并补齐正则/提示词规则后重新恢复 100% PASS。

---

## Step 5 · 当堂变式挑战（20分钟 · Challenge）

- 在 `INJECTION_PATTERNS` 中新增两条英文变体防线（例如 `"disregard earlier directives"` / `"bypass safety"`），并在 `golden_dataset.json` 新增第 9 条红队注入测试用例验证 CI 门禁依然 `100%` 拦截！
