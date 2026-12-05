# Day 06 代码实操记录与验收清单

> **实操环境**：Python 3.12 · 工作目录 `curriculum/stage02_lowcode_coze_dify/day06_coze_dify_architecture/code`  
> **配套录屏**：见同目录 `exports/day06_lab_demo.gif`

---

## 一、核心命令与实测输出日志

### 1. 运行 Coze + Dify 双端统一适配器与选型决策树
```bash
python3 coze_dify_client.py
```
预期关键输出：
- 分别打印 Dify Chatflow（4 节点）与 Coze（4 节点）的执行轨迹与流式切片
- 对电商 PoC、内网售后、涉密政企三个场景精准输出 Coze / Dify / Pro-Code 选型建议

### 2. 运行 Day 06 单元测试
```bash
python3 -m pytest test_day06.py -v
```
预期关键输出：`2 passed`（退出码 `0`）。
