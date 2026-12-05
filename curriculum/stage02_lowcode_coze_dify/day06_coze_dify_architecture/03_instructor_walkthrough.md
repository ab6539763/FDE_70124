# Day 06 讲师一步一步带练笔记（16:30 – 18:00 · 五步闭环教学法）

> **带练目标**：跑通 Coze + Dify 双端统一适配器与低代码选型评估器，理解面向接口封装防止厂商锁定的架构设计。

---

## Step 1 · 先跑通基线（15分钟 · Green Run）

1. 进入 `curriculum/stage02_lowcode_coze_dify/day06_coze_dify_architecture/code`。
2. 运行双平台统一客户端与选型脚本：
   ```bash
   python3 coze_dify_client.py
   ```
   - 引导学员观察同一个用户对象分别经由 Dify Chatflow DAG 与 Coze Bot Workflow 后的节点轨迹差异。
3. 运行单元测试：
   ```bash
   python3 -m pytest test_day06.py -v
   ```

---

## Step 2 · 逐层拆解核心逻辑（20分钟 · Anatomy）

1. 拆解 `EngineResponse` 数据类：为什么必须把 Dify 和 Coze 的异构返回统一归一化成 `intent`、`answer_chunks` 和 `dsl_node_trace`？
2. 拆解 `recommend_orchestration()` 三个 `if/elif/else` 判断门槛，带学员对照项目 #1 金融、#3 电商、#7 政企的真实约束验证选型结果。

---

## Step 3 · 故意制造典型报错（20分钟 · Controlled Failure）

1. **故障场景**：假设客户原本承诺“用 Coze SaaS 就行”，第 3 天法务部门突然发文“所有客户订单禁止走公网云端 SaaS，必须内网 Docker 部署”！
2. 现场展示：由于我们在 `UnifiedLowCodeClient` 做了统一抽象，前端与下游逻辑**一行不用改**，只需将路由参数从 `"coze"` 切至私有化的 `"dify"` 即可无缝平滑过渡！

---

## Step 4 · 排查定位与修复演练（15分钟 · Debug & Recover）

核对 `test_day06.py` 断言逻辑，确保无论输入导购还是售后/查单语义都能稳定命中正确路由与意图。

---

## Step 5 · 当堂变式挑战（20分钟 · Challenge）

- 在 `recommend_orchestration()` 中新增一个条件字段 `monthly_calls_millions: float`：当月调用量超过 `500 万次` 且允许自研时，自动推荐迁移至 `Pro-Code`（提示低代码 SaaS 费用或转发开销临界点），并补充一条单测验证！
