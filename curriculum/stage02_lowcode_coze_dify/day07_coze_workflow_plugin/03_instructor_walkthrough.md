# Day 07 讲师一步一步带练笔记（16:30 – 18:00 · 五步闭环教学法）

> **带练目标**：导出标准 OpenAPI Schema、跑通三轮槽位收集调用 FastAPI 订单插件，并亲手制造“跨用户越权查单”与“非法插件密钥”故障验证 403/401 防线。

---

## Step 1 · 先跑通基线（15分钟 · Green Run）

1. 进入 `curriculum/stage02_lowcode_coze_dify/day07_coze_workflow_plugin/code`。
2. 运行插件与槽位追问演示：
   ```bash
   python3 coze_order_plugin.py
   ```
   - 核对第 1 段打印的 OpenAPI 标题与路径 `/plugins/order-check`，第 2 段 3 轮对话齐备后成功查出 `899.0` 元耳机订单与破损状态。
3. 运行单元测试：
   ```bash
   python3 -m pytest test_day07.py -v
   ```

---

## Step 2 · 逐层拆解核心逻辑（20分钟 · Anatomy）

重点拆解 `SlotConversationState.handle_user_message()` 如何用正则抽取订单号、累计保存跨轮次槽位，以及 FastAPI `OrderCheckRequest` 字段验证机制。

---

## Step 3 · 故意制造典型报错（20分钟 · Controlled Failure）

1. **事故 A（跨用户越权偷窥他人订单）**：`u-101` 尝试查询属于 `u-999` 的车厘子订单 `ORD-2026-003`。验证后端返回 `403 Forbidden: 越权拒绝`。
2. **事故 B（格式胡填）**：传入 `"order_id": "12345"` → Pydantic 自动返回 `422 Unprocessable Entity` 阻止非法参数打进数据库。

---

## Step 4 & Step 5 · 排查修复与当堂挑战（35分钟）

- 检查 `test_day07.py` 对 `403`、`401` 和 `200` 三态的锁死断言。
- **当堂挑战**：在 `SlotConversationState` 中补充一条追问分支——当用户表达“我想改收货地址”时识别为 `CHANGE_ADDRESS` 并在返回卡片中追加 `"修改配送地址"` 按钮！
