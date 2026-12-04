# Day 02 讲师一步一步带练笔记（16:30 – 18:00 · 五步闭环教学法）

> **带练目标**：亲手运行 NumPy Scaled Dot-Product Attention 注意力矩阵计算、Context 置顶压缩脚本与 AI PMO 关键路径/门禁校验器，并通过全部 `pytest` 用例。

---

## Step 1 · 先跑通基线（15分钟 · Green Run）

1. 进入目录 `curriculum/stage01_foundation_fde_vibecoding/day02_transformer_vibecoding_pmo/code`。
2. 运行注意力与上下文工程实验：
   ```bash
   python3 mini_attention_lab.py
   ```
   - 引导学员观察：BPE 分词如何把 `VibeCoding` / `大模型` 保持完整、Attention 权重每行严格求和为 `1.0`、以及置顶压缩如何节省 60%+ 上下文字符。
3. 运行 AI PMO 关键路径与门禁校验器：
   ```bash
   python3 pmo_gate_checker.py
   ```
   - 观察输出：WBS 关键路径识别出最耗时的“数据清洗链路（`T1 -> T2 -> T4 -> T5`，共 8.0 天）”，同时校验候选系统满足 Prod 门禁。
4. 运行全量测试：
   ```bash
   python3 -m pytest test_day02.py -v
   ```

---

## Step 2 · 逐层拆解核心逻辑（20分钟 · Anatomy）

1. 打开 [`mini_attention_lab.py`](./code/mini_attention_lab.py) 对照数学公式讲解 `scaled_dot_product_attention(q, k, v)` 的 3 行核心矩阵运算与数值稳定性 `x - np.max(x)` 防溢出技巧。
2. 讲解 `compress_context_with_pins()` 为什么要把 `pinned_rules` 强行放在最顶部，而把早期多轮日志折叠为摘要。
3. 打开 [`pmo_gate_checker.py`](./code/pmo_gate_checker.py) 讲解 DFS 关键路径算法与 `GATE_THRESHOLDS` 门禁规则表设计。

---

## Step 3 · 故意制造典型报错（20分钟 · Controlled Failure）

1. **故障 A：不减最大值直接算 Softmax 触发指数溢出 `nan`**
   - 执行单行命令让学员看大数值进入原始 `np.exp` 时产生的 `RuntimeWarning: overflow` 与 `nan`，再对比我们的稳定版 `softmax()` 如何稳如泰山。
2. **故障 B：带病上线生产被 AI PMO 门禁无情拦截**
   - 现场执行：
     ```bash
     python3 -c "from pmo_gate_checker import GateMetrics, evaluate_stage_gate; print(evaluate_stage_gate(GateMetrics('Prod', 0.89, 0.025, 1600, 40, False, False)))"
     ```
   - 输出直接列出 6 条不合格原因并给出 `BLOCKED 门禁驳回整改`！

---

## Step 4 · 排查定位与修复演练（15分钟 · Debug & Recover）

带领学员逐项补齐缺失的黄金测试样本、修复安全审计开关与运维手册标识，观察门禁从 `BLOCKED` 变为 `PASS 批准晋级下一阶段`。

---

## Step 5 · 当堂变式挑战（20分钟 · Challenge）

- 在 `pmo_gate_checker.py` 中，为 `WbsTask` 增加一个“前端 React 工作台并行开发任务（工期 4.5 天，依赖 T1 并汇入 T4）”，重跑 `compute_critical_path()` 观察关键路径是否发生动态转移！

---

## 学员高频报错急救包（FAQ）

| 报错现象 | 根本原因 | 一分钟解决指令 |
|---|---|---|
| `ModuleNotFoundError: No module named 'numpy'` | 未安装 toolchain 依赖 | `python3 -m pip install -r toolchain/requirements.txt` |
| 关键路径出现 `RecursionError` | WBS 任务配置了环形依赖（A 依赖 B 且 B 依赖 A） | 检查 `deps` 保证为有向无环图 DAG |
