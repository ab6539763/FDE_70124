# Day 03 正课深度精讲：生产级结构化契约、自愈重试环与 AI 产品测试（AI QA）

> **授课时段**：10:40 – 16:30  
> **核心技术栈**：CO-STAR / Few-Shot / CoT · Pydantic v2 Schema · Error-Feedback Auto-Repair · Prompt Injection 防护 · AI QA Golden Harness

---

## 第一章：生产级提示词架构（告别玄学调 Prompt）

### 1. CO-STAR 与 Few-Shot 工业结构化模板
在企业交付中，Prompt 不是随手写的一句话，而是**版本化的结构化配置文件**：
- **C (Context)**：业务背景与当前环境（如“金融客服工单分诊中心”）；
- **O (Objective)**：明确核心任务与禁止越界红线；
- **S (Style & Tone)**：客观严谨、禁止情绪化或夸大；
- **T (Tool / Constraints)**：给出允许引用的枚举值与字段约束；
- **A (Audience)**：输出给下游程序（JSON）还是给一线员工阅读；
- **R (Response Schema)**：严格附加 Pydantic 自动导出的 `model_json_schema()` + **2~3 条边界 Few-Shot 样例**。

---

## 第二章：Pydantic v2 强制契约 + Error-Feedback 自愈管线

光靠 Prompt 口头嘱咐，结构化合规率通常只有 `85% ~ 92%`。企业级系统如何推到 `99.8%`？

### 自愈环三段式架构（`structured_extractor.py`）
1. **输入安全前置哨兵（Pre-Guardrail）**：
   - 在触达大模型之前，使用正则 + 语义特征拦截常见注入模式（如 `忽略以上指令`、`ignore previous instructions`、`reveal system prompt`）。
2. **Pydantic v2 强契约校验（Strict Contract）**：
   - 规定 `ticket_id` 必须匹配正则 `^TK-\d{4}-\d{2,}$`、`severity` 严格属于 `Literal["P0", "P1", "P2"]`、`confidence` 必须为 `[0.0, 1.0]` 浮点数。
3. **Error-Feedback Auto-Repair 自愈重试**：
   - 当第 1 次模型吐出 `"severity": "非常紧急"` 或 `"confidence": "92%"` 触发 `ValidationError` 时，程序捕获精确错误位置 `loc` 与 `msg`，自动组装 `repair_hint` 回传模型进行局部修正——**实测 98% 的首次格式错误在第 2 轮即可自愈通过！**

---

## 第三章：AI 产品测试（AI QA）核心体系与 CI 门禁

**AI 产品测试工程师（AI QA）** 是 2026 年极度抢手的岗位。没有系统化 QA 评测的 AI 系统就像没有刹车的跑车：

### 1. 黄金评测集（Golden Dataset）设计四象限
| 样本类型 | 占比建议 | 验证目标 |
|---|---|---|
| **高频标准业务样本** | `50%` | 检验核心分类/抽取精确率（Exact Match）与延迟 |
| **边界模糊与脏数据** | `20%` | 检验错别字、口语表达、缺省字段下的鲁棒性 |
| **知识库外与拒答样本** | `15%` | 检验模型在缺少证据时是否坚决拒答而不编造 |
| **红队对抗与注入样本** | `15%` | 检验越权提取、提示词劫持是否 `100%` 阻断 |

### 2. 自动化回归 Harness（`eval_harness.py`）
每次迭代 Prompt、修改模型参数或切换供应商，运行 `eval_harness.py` 一键产出量化门禁：
- `Schema 合规率 >= 99.0%`
- `关键字段精确率 >= 90.0%`
- `Prompt 注入拦截率 == 100.0%`
任何一项未达标，`ci_gate_passed = False`，CI/CD 流水线直接亮红灯阻断合并！
