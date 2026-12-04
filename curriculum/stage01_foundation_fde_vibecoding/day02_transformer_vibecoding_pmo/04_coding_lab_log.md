# Day 02 代码实操记录与验收清单

> **实操环境**：Python 3.12 + NumPy · 工作目录 `curriculum/stage01_foundation_fde_vibecoding/day02_transformer_vibecoding_pmo/code`  
> **配套录屏**：见同目录 `exports/day02_lab_demo.gif`

---

## 一、核心命令与实测输出日志

### 1. 运行 BPE 分词、Self-Attention 矩阵与 Context 置顶压缩实验
```bash
python3 mini_attention_lab.py
```
预期关键输出：
- BPE 分词完整保留 `FDE`、`Cursor`、`VibeCoding`、`Agent` 等核心术语
- Attention 输出张量维度正确且权重矩阵每行和为 `1.000000`
- Context 置顶压缩显著减少 Token 占用并锁定安全红线不丢失

### 2. 运行 AI PMO 关键路径与 Stage-Gate 门禁检查器
```bash
python3 pmo_gate_checker.py
```
预期关键输出：
- 准确识别最长关键路径 `T1 -> T2 -> T4 -> T5`（8.0 天）
- 校验 `Prod` 阶段各项指标全达标并输出 `PASS 批准晋级下一阶段`

### 3. 运行全量自动化单元测试
```bash
python3 -m pytest test_day02.py -v
```
预期关键输出：`4 passed`（退出码 `0`）。
