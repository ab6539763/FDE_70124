# Day 02 正课深度精讲：Transformer 注意力、Context Engineering、VibeCoding 与 AI PMO

> **授课时段**：10:40 – 16:30  
> **核心技术栈**：Scaled Dot-Product Attention · Context Engineering · Cursor + Spec-Driven VibeCoding · AI PMO (WBS & Stage-Gate)

---

## 第一章：Transformer Self-Attention 数学公式与 Context 工程四策略

### 1. Scaled Dot-Product Attention 核心公式
$$\text{Attention}(Q, K, V) = \text{softmax}\left(\frac{Q K^T}{\sqrt{d_k}}\right) V$$
- **为什么要除以 $\sqrt{d_k}$？** 当向量维度 $d_k$ 很大时，点积数值方差会随之放大，直接送入 `softmax` 会导致梯度饱和（某些位置趋近 1，其余全为 0）。除以 $\sqrt{d_k}$ 把方差拉回 `1`，保证注意力分布平缓可控。

### 2. Context Engineering 工业级四大策略（对抗上下文腐烂）
1. **Write（外置写入）**：不要把长历史全留在 Prompt 里，把计划书、中间产物写进外部文件（Scratchpad / State）。
2. **Select（精准筛选）**：只注入当前任务必需的接口签名与核心文件，避免无关文件稀释 Attention。
3. **Compress（置顶锚点压缩）**：历史轮次摘要折叠，**核心规范与红线必须置顶（Pinned）或置底**以对抗 Lost in the Middle。
4. **Isolate（上下文隔离）**：把大任务拆给子智能体（Subagent），每个子任务在干净短上下文里独立完成再汇报摘要。

---

## 第二章：VibeCoding（Cursor + Spec-Driven）工业级工程流

业余玩家用 Cursor 是“一句话盲抽代码，报错就贴回去再抽”；**企业级 FDE 用 VibeCoding 遵循严格的 Spec-Driven Development 四步铁律**：

1. **Step 1 · 固化 `.cursorrules` 项目宪章**：
   - 在项目根目录显式写明：技术栈锁定（如 React 18 + AntD 5 + FastAPI + Pydantic v2）、禁止引入未授权库、统一报错格式、禁止硬编码密钥。
2. **Step 2 · Spec & Test-First（先写契约与可失败测试）**：
   - 让 AI 先根据 PRD 写出 Pydantic Schema 接口定义与 `pytest` 边界断言，人工确认接口无误后再让它生成实现体！
3. **Step 3 · 定向 Context 投喂（`@file` 精准引用）**：
   - 使用 `@` 仅挂载相关契约文件与测试文件，每次聚焦单个模块（≤ 300 行改动），绝不一次生成整个工程。
4. **Step 4 · 幻觉 API 审查与自动化回归**：
   - AI 常犯错：编造不存在的库参数（如老版本 Pydantic v1 `dict()` vs v2 `model_dump()`）、跳过异常分支。每次生成必须立刻跑通 `pytest` 与类型检查。

---

## 第三章：AI 项目管理（AI PMO）核心实操：WBS 与三阶段门禁

### 1. AI 项目与传统软件项目风险对比
- **传统软件**：需求明确后，开发工期高度可预测；Bug 复现即修复。
- **AI 交付项目**：存在 **三大隐藏工期黑洞**：
  1. **数据泥潭（占时 40%）**：客户给的 PDF 扫描歪斜、合并表格错行、权限标签缺失。
  2. **长尾幻觉调优**：前 80% 准确率只需 3 天，从 85% 提到 95% 往往要花 2 周。
  3. **模型静默变动**：供应商更新权重导致原有 Prompt 格式偏移。

### 2. PoC → Pilot → Prod 三阶段量化门禁（`pmo_gate_checker.py`）

| 阶段门禁 | 最低业务准确率 | 最高允许幻觉率 | P95 延迟上限 | 最少黄金集样本 | 强制安全/运维门槛 |
|---|---|---|---|---|---|
| **PoC（概念验证）** | `>= 80%` | `<= 8%` | `<= 3000ms` | `20 条` | 脱敏样本验证核心链路 |
| **Pilot（灰度试点）** | `>= 88%` | `<= 3%` | `<= 1800ms` | `50 条` | 必须通过红队安全与权限审计 |
| **Prod（全量投产）** | `>= 93%` | `<= 1%` | `<= 1200ms` | `100 条` | 安全审计 + AIOps 运维与降级演练 |

> **AI PMO 管理铁律**：达不到门禁数字，**绝对禁止带着侥幸心理带病进生产**！门禁报告就是 FDE 拒绝甲方不合理赶工的科学护身符。
