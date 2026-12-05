# Day 09 讲师一步一步带练笔记（16:30 – 18:00 · 五步闭环教学法）

> **带练目标**：跑通 Headless BFF 流式卡片注入接口，验证缺少 Bearer JWT 时返回 401、违规刷单话术返回 400，并通过双引擎 SSE 测试。

---

## Step 1 · 先跑通基线（15分钟 · Green Run）

1. 进入 `curriculum/stage02_lowcode_coze_dify/day09_headless_bff_react_sse/code`。
2. 运行 BFF 演示：
   ```bash
   python3 bff_gateway.py
   ```
3. 运行单元测试：
   ```bash
   python3 -m pytest test_day09.py -v
   ```

---

## Step 2 & Step 3 · 拆解源码与故意造错（40分钟）

- 重点拆解为什么前端绝不能保存 `DIFY_API_KEY`（F12 抓包现场演示风险理念），以及 `event: product_card` 如何解决大模型编造商品价格的顽疾。
- 故意传入空 Header 或 `"刷单返现"` 触发 BFF 的 `401` 和 `400` 强拦截。

---

## Step 4 & Step 5 · 排查修复与当堂挑战（35分钟）

- **当堂挑战**：在 `SKU_CATALOG` 新增第 4 款商品“便携咖啡机”，确保提问“露营咖啡机”时仅精准推送该商品而不推送洗烘一体机，并补充一条单测！
