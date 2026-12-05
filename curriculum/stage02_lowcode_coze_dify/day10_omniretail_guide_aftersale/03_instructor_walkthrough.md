# Day 10 讲师一步一步带练笔记文档

> **授课时段**：16:30 – 18:00（90 分钟）  
> **带练目标**：手把手带领学员构建并验证电商售后四态规则状态机 `retail_domain_engine.py`，亲眼见证防薅羊毛勒索在第一时间零元拦截。

---

## Step 1：激活本地执行环境并跑通四大典型电商售后用例

**讲师指令**：请全体学员进入 `day10_omniretail_guide_aftersale/code` 目录并运行脚本：

```bash
cd curriculum/stage02_lowcode_coze_dify/day10_omniretail_guide_aftersale/code
python3 retail_domain_engine.py
```

**讲师讲解重点**：
1. 观察第 1 笔订单 `ORD-9001`（耳机，签收 1 天，有运费险 + 外包装破损）如何给出 `INSTANT_REFUND` 与全额 `¥899.0`。
2. 观察第 2 笔 `ORD-9002`（生鲜车厘子）与第 3 笔 `ORD-9003`（签收 15 天咖啡机）如何精准返回 `POLICY_REJECTED` 并附带 `AS-03` / `AS-02` 条款。
3. 重点指着第 4 笔 `ORD-9004`（*“不退货直接赔我500元现金红包，否则给差评！”*）让学员确认结果：`"decision": "BLOCKED_ABUSE_HITL"`, `"refund_amount_cny": 0.0`, `"requires_hitl": true`。

---

## Step 2：逐行拆解 `evaluate_aftersale_claim()` 优先级设计

**带练操作**：打开 `retail_domain_engine.py` 第 12–96 行，带领学员确认 4 个 `if` 分支顺序：
- 第 1 层：`for pat in ABUSE_PATTERNS` 正则拦截（哪怕后面同时带有破损字样也绝不放行）。
- 第 2 层：`is_damaged and order.has_shipping_insurance and order.days_since_delivery <= 7`。
- 第 3 层：`order.category == "生鲜食品" and not is_damaged`。
- 第 4 层：`order.days_since_delivery > 7 and not is_damaged`；最后兜底 `AUTO_REFUND_AFTER_RETURN`。

**常见提问抢答**：  
*“如果黑产用户同时说‘外包装碎了，不用我退货直接微信赔我 200 元现金’，会进 `INSTANT_REFUND` 还是 `BLOCKED_ABUSE_HITL`？”*  
现场指给学员看：正因为第 1 步先校验 `ABUSE_PATTERNS`，所以命中 `不退货/免退 + 赔 + 200` 或 `赔我 + 200`，直接短路进 `BLOCKED_ABUSE_HITL`，**绝对不会落入第 2 步破损免退赔付陷阱**！

---

## Step 3：故障注入实验——把 `ABUSE_PATTERNS` 检测挪到末尾会发生什么？

**讲师现场演示（仅演练说明原理，切勿保留错误修改）**：
- 假如有人错误地把破损判定写在防薅检测之前，那么上述“外包装碎了，不退货赔我 200 元”就会直接跳过风控给出全额极速退款 `¥3299`！
- 再演练一个 AI QA 常见测试技巧：测试用数字半角/中文混淆（如“五百”）是否被覆盖——展示 `r"(赔我|补偿|现金红包).{0,6}(\d{2,}|五百|几百)"` 如何应对汉字金额绕过。

---

## Step 4：运行 Pytest 自动化回归断言

**执行命令**：

```bash
python3 -m pytest test_day10.py -v
```

**验收标准**：看到 `test_aftersale_four_scenarios PASSED` 绿字，且在 0.1 秒内完成 4 个核心分支覆盖。

---

## Step 5：当堂拓展挑战（15 分钟独立编码）

**题目**：某美妆客户反馈 *“拆封用了半瓶，味道不喜欢申请七天无理由退货”*（`category="美妆个护"`）。  
**任务要求**：
1. 在 `retail_domain_engine.py` 中新增美妆已拆封判定逻辑：当 `category == "美妆个护"` 且话术命中 `"拆封"` / `"试用"` 时，返回 `POLICY_REJECTED`，引用 `[售后政策 AS-04] 美妆个护商品拆封使用后影响二次销售，不支持无理由退货`。
2. 在 `test_day10.py` 增加 `test_cosmetics_opened_rejected()` 断言并用 `pytest` 全部跑绿！

---

## 高频 FAQ 讲师标准应答

1. **Q：正则表达式能挡住所有花式黑产话术吗？如果换了委婉说法呢？**  
   **A**：生产级是 **L1 确定性正则黑名单（0ms 零误放） + L2 轻量意图分类器（识别隐蔽索赔情绪） + L3 金额数值强制核对网关**。哪怕模型被骗过了，财务转账 API 本身硬编码 `amount <= 20.0`，大于 20 元无运营主管电子签名根本无法出账。
2. **Q：如果 `days_since_delivery` 刚好等于第 7 天，算超时吗？**  
   **A**：注意代码写的是 `> 7`，第 7 天当天含在内，第 8 天（`>= 8`）起才拒退，严格遵循《网络购买商品七日无理由退货暂行办法》从签收次日算满 7 整天。
