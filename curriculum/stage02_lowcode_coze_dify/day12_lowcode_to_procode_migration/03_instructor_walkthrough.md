# Day 12 讲师一步一步带练笔记文档

> **授课时段**：16:30 – 18:00（90 分钟）  
> **带练目标**：带着学员跑通 `migration_assessor.py` 迁移量化雷达，完成 Stage 02 全体单元测试回归，并正式串联部署《项目 #3 OmniRetail-FDE》！

---

## Step 1：执行三类真实企业工作流评估示例

```bash
cd curriculum/stage02_lowcode_coze_dify/day12_lowcode_to_procode_migration/code
python3 migration_assessor.py
```

**讲师带读输出对比**：
1. `FAQ_Weekend_Activity`（4 节点、1.5 QPS、无循环）：`debt_score = 0`，推荐 **`KEEP_LOWCODE`**——告诫学员千万不要过度设计。
2. `OmniRetail_Guide_Hybrid`（10 节点、12 QPS、有 RBAC）：`debt_score = 40`，推荐 **`HYBRID_BFF_EXTRACT`**——恰恰印证了我们 Stage 02 搭建的“FastAPI BFF + 无头 Dify”最佳实践！
3. `OmniRetail_Core_Double11`（22 节点、80 QPS、有循环、200ms P95）：`debt_score = 100`，推荐 **`MIGRATE_TO_PROCODE`**，预计 P95 从 ~1024ms 暴降至 ~219ms，平台额外账单下降 `-42.0%`。

---

## Step 2：结合《OmniRetail-FDE》项目解释“为什么我们天生能随时平滑迁移？”

领着学生打开项目 #3 目录 `projects/03_omniretail_fde_platform/`：
- 指出其中的 `backend/omni_app/engine/` 目录：我们从第一天就没有把代码逻辑写死在浏览器点击里，而是用 Headless BFF 隔开了 React 与 Dify/Coze；今天即使把底层从 Coze 换成自写状态机或 Stage 04 的 LangGraph，前端 React 五大工作台 **不用修改一行 API URL**！

---

## Step 3：调整参数推演临界跃迁点（35 分与 65 分阈值）

现场引导提问：
- 如果给一个只有 5 个节点的客服工作流突然加上“严苛的金融财务事务一致性 + 每秒 25 次并发 + 要求 200ms SLA”，`debt_score` 会瞬间飙升到多少？
  `25 (QPS>=20) + 20 (RBAC/TX) + 10 (P95<=250) = 55` → 自动进入 **`HYBRID_BFF_EXTRACT`**（先把高风险事务和限流抽入 FastAPI BFF，工作流语言节点再按需逐步下沉）。

---

## Step 4：运行 Day 12 与 Stage 02 全阶段 Pytest 验收

```bash
python3 -m pytest test_day12.py -v
```
进一步回到仓库根目录运行整个 Stage 02（Day 06 – Day 12）联合测试：
```bash
python3 -m pytest curriculum/stage02_lowcode_coze_dify -v
```

---

## Step 5：课堂结业任务——为本项目《OmniRetail-FDE》输出正式“架构迁移备忘录”

**交付要求**：
1. 选定你所在公司或面试拟讲的一个真实 AI 场景，定义其 `WorkflowProfile` 数据并写入 `test_day12.py` 新增一条用例。
2. 思考：若将其拆为 Pro-Code，哪两个 Stage 03 / Stage 04 技术栈工具会立刻派上用场？（引导提前预习 Hybrid RAG 与 LangGraph `StateGraph`）。

---

## 高频 FAQ 讲师标准应答

1. **Q：面试官问“你既学了 Coze/Dify 又学了 LangGraph/FastAPI，在实际公司里到底怎么选？”怎么答最加分？**  
   **A**：直接亮出我们今天的“35/65 量化评估矩阵”和“绞杀者渐进迁出架构”！*“第 1 周用 Coze/Dify 验证 PMF 跑通业务闭环；一旦发现节点超过 12 个、峰值过 20 QPS 或涉资费防薅，立即先套 FastAPI Headless BFF 把鉴权、SKU 卡与状态机抽到 Pro-Code（混合过渡）；真到超百 QPS 核心交易再把长程循环迁进 LangGraph——让 React 前端全程无感知升级！”*
