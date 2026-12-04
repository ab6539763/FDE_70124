# Day 03 代码实操记录与验收清单

> **实操环境**：Python 3.12 + Pydantic v2 · 工作目录 `curriculum/stage01_foundation_fde_vibecoding/day03_prompt_structured_aiqa/code`  
> **配套录屏**：见同目录 `exports/day03_lab_demo.gif`

---

## 一、核心命令与实测输出日志

### 1. 运行 Pydantic 自愈重试抽取器与注入防御演示
```bash
python3 structured_extractor.py
```
预期关键输出：
- 演示 1：`attempts: 2`, `repaired: True`, `status: VALID`，准确自愈 `severity` 与 `confidence` 类型错误
- 演示 2：`status: BLOCKED_INJECTION`, `attempts: 0`，零模型消耗拦截注入攻击

### 2. 运行 AI QA 黄金集自动化评测门禁
```bash
python3 eval_harness.py
```
预期关键输出：
- 8 条样本全部通过（`Schema合规率: 100.0%`、`字段精确率: 100.0%`、`注入拦截率: 100.0%`）
- 明确记录 `自愈修复次数: 4` 并输出 `CI门禁结论: PASS 放行`

### 3. 运行全量自动化单元测试
```bash
python3 -m pytest test_day03.py -v
```
预期关键输出：`3 passed`（退出码 `0`）。
