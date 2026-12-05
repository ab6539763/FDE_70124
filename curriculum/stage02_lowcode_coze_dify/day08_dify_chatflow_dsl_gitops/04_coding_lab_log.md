# Day 08 代码实操记录与验收清单

> **实操环境**：Python 3.12 + PyYAML · 工作目录 `curriculum/stage02_lowcode_coze_dify/day08_dify_chatflow_dsl_gitops/code`  
> **配套录屏**：见同目录 `exports/day08_lab_demo.gif`

---

## 一、核心命令与实测输出日志

### 1. 运行 Dify YAML DSL GitOps 审计器
```bash
python3 dify_dsl_linter.py
```
预期关键输出：
- 基线 `omni_aftersale.yml` 扫描 `passed: true`, `node_count: 5`, `high_violations: 0`
- 高危样本检出 `DSL-SEC-01`、`DSL-OPS-02`、`DSL-REL-03` 全部违规项

### 2. 运行 Day 08 单元测试
```bash
python3 -m pytest test_day08.py -v
```
预期关键输出：`2 passed`（退出码 `0`）。
