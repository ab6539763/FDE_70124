# Day 08 讲师一步一步带练笔记（16:30 – 18:00 · 五步闭环教学法）

> **带练目标**：审计标准合规的 `omni_aftersale.yml` 文件，故意在测试 YAML 中埋入硬编码密钥、零超时与缺失兜底，看 Linter 如何精准抓出 3 类高危缺陷。

---

## Step 1 · 先跑通基线（15分钟 · Green Run）

1. 进入 `curriculum/stage02_lowcode_coze_dify/day08_dify_chatflow_dsl_gitops/code`。
2. 运行 Dify DSL Linter 扫描器：
   ```bash
   python3 dify_dsl_linter.py
   ```
   - 对比输出：合规基线 `omni_aftersale.yml` 输出 `passed: true, high_violations: 0`；高危测试文本精准报出 3 类 HIGH 违规！
3. 运行单元测试：
   ```bash
   python3 -m pytest test_day08.py -v
   ```

---

## Step 2 & Step 3 · 拆解源码与故意造错（40分钟）

- 带领学员拆解 `SECRET_PATTERNS` 为什么会跳过 `{{#env.` 行，以及如何遍历 `workflow.graph.nodes` 核对 `http-request` 与 `code` 节点属性。
- 故意删除 `omni_aftersale.yml` 里 `node_code_rule` 的 `error_strategy` 一行再重跑扫描器，体会 CI 卡点的严密守护。

---

## Step 4 & Step 5 · 修复与当堂变式挑战（35分钟）

- **当堂挑战**：新增规则 `DSL-GRAPH-02`——检测工作流图中是否存在孤立节点（即既不在 `edges` 起点也不在终点的幽灵节点），并补充单测验证！
