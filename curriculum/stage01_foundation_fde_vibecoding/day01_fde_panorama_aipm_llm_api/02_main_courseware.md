# Day 01 正课深度精讲：FDE 全景版图、AI 产品经理核心战法与企业级流式网关工程

> **授课时段**：10:40 – 16:30（含实操拆解）  
> **核心技术栈**：FDE 交付方法论 · 2026 大模型技术版图 · AI PRD & ROI · Python `httpx` · SSE 流式协议 · 熔断重试 · Dual-Mode (`demo`/`live`)

---

## 第一章：2026 大模型技术栈全景图与 FDE 选型决策树

站在 2026 年的企业 AI 一线视角，任何只会背诵单一框架 API 的开发者都无法独立交付客户项目。FDE（Forward Deployed Engineer，前置部署工程师）必须一眼看透 8 大核心技术的生态位与分工边界：

| 技术模块 | 一句话核心定位 | 什么时候必须用它？ | 什么时候千万别滥用？ | 课程阶段 |
|---|---|---|---|---|
| **VibeCoding (Cursor + Spec)** | 规格驱动的 AI 原生研发加速流 | 全程用于快速构建 PoC、生成标准样板与单测 | 严禁不写测试规范直接盲信生成生产安全核心代码 | Stage 1 |
| **Coze（扣子）/ Dify** | 可视化低代码编排与多渠道快速上线 | 7 天极速 PoC 验证、运营可自助调整的轻量工作流 | 需要极复杂权限 Pre-Filter、深度长程事务回滚时 | Stage 2 |
| **企业级 RAG / GraphRAG** | 外挂实时私有知识库与引文溯源 | 知识频繁更新、要求每句话有出处（医疗/金融/政企） | 只需要改变语气风格或输出固定紧凑 JSON 格式时 | Stage 3 |
| **Agent / LangGraph / MCP / A2A** | 让模型拥有“手脚”、状态机记忆与跨系统协同 | 多步工具调用、人机协同审批（HITL）、多专业角色协作 | 简单一问一答就能搞定的场景（杀鸡用牛刀徒增延迟） | Stage 4 |
| **OpenClaw** | 连接 IM 通道（飞书/Slack）与本地执行面的 Agent 外骨骼 | 快速为企业员工打造常驻聊天工具的自主执行助理 | 未经签名校验与沙箱隔离切忌直接暴露高危 Shell | Stage 5 |
| **Harness Engineering** | 模型外围的五层生产护套（压缩/沙箱/护栏/自检/DLC） | 从 5% 玩具 Demo 跨向 95% 稳定生产系统的必经之路 | 一次性单轮玩具脚本 | Stage 5 |
| **SFT / LoRA / DPO / GRPO / vLLM** | 领域内化微调与高性能私有化推理 | 垂直黑话多、严格格式要求、私有算力降本增效 | 企图通过微调去“记住”每天变化的业务最新文档 | Stage 6 |
| **AIOps / LLMOps** | 全链路 Tracing、智能路由、红队安全与成本治理 | 任何准备上线给真实客户使用的 AI 平台（标配底座） | 仅本地自娱自乐跑一次的脚本 | Stage 7–8 |

> **FDE 黄金选型第一定律**：能用 **Prompt + 结构化校验** 解决的，不先上 RAG；能用 **Hybrid RAG** 解决的，不拍脑袋上微调；所有要上生产给客户用的 Agent，**必须套上 Harness 护栏与 AIOps 监控**！

---

## 第二章：FDE 前置部署工程师的一线工作法

FDE 源自 Palantir 等顶级企业级软件服务模式，在 AI 时代已经成为大厂与独角兽抢夺的核心复合岗位：
- **传统研发**：坐在公司后方接 Jira 工单 → 写完代码提测 → 不关心客户业务 ROI。
- **传统售前**：只管画 PPT 吹牛 → 签完合同把无法落地的烂摊子甩给交付团队。
- **FDE（前置部署工程师）**：**直插客户业务前线**，集「AI PM 需求定界 + 架构快速搭台 + 全栈代码落地 + AI QA 量化验收」于一身：
  1. **听懂业务黑话**：把甲方总监说的“帮我做个智能大脑”拆解成可量化的“把每日 1500 份投研初稿人工核对时间从 8 分钟压到 2 分钟”。
  2. **72 小时闪电极速 PoC**：带着标准前后端脚手架进场，3 天拿出跑真实脱敏数据的可交互网页原型，当场锁定立项信心。
  3. **死守生产红线**：内置双模运行（内网断网 Demo/私有节点切换）、引文溯源与审计留痕，确保绝不因模型幻觉酿成合规事故。

---

## 第三章：AI 产品经理（AI PM）核心战法：PRD 规范与 ROI 测算

### 1. 传统 PRD vs AI PRD 的四大本质差异
1. **概率指标替代绝对断言**：必须写清“准确率目标 >= 92%”“幻觉率 <= 1%”“拒答触发条件”。
2. **输入边界与脏数据预案**：写明面对扫描模糊 PDF、空白字段、恶意注入时系统的明确行为。
3. **Human-in-the-Loop（HITL 人工兜底流）**：高风险决策（金融放款、医疗诊断、合同盖章）AI 只能出建议+引文，必须预留人类确认签批按钮。
4. **全生命周期 Token 经济账**：上线不是结束，每一轮对话都在花真金白银，PRD 必须算清毛利与回本周期！

### 2. AI 场景商业价值 ROI 核心计算模型
在 `code/roi_calculator.py` 中，我们将 AI PM 的立项评审模型固化为可审计代码：
- **单日 Token 成本**：$\text{DailyCost} = N_{\text{req}} \times \left(\frac{T_{\text{in}}}{1000} P_{\text{in}} + \frac{T_{\text{out}}}{1000} P_{\text{out}}\right)$
- **年度净收益**：$\text{NetBenefit} = \text{AnnualLaborSavings} - \text{AnnualTokenCost}$
- **回本周期（月）**：$\text{PaybackMonths} = \frac{\text{ImplementationCost}}{\text{NetBenefit} / 12}$
- **立项门禁标准**：
  - `ROI >= 100%` 且 `回本周期 <= 6 个月` → **P0 强烈推荐立项**
  - `ROI >= 20%` → **P1 先做 72h PoC 验证**
  - `ROI < 20%` → **P2 驳回需求或改用规则引擎 / 7B 小模型降本**

---

## 第四章：企业级流式 LLM 网关工程实现（`llm_gateway.py`）

任何企业级项目的后端第一步，都是封装一个**屏蔽底层厂商差异、自带 SSE 解析、指数退避重试、熔断降级与 Token 记账**的统一网关客户端：

### 关键架构设计要点
1. **双模切换机制（`LLM_MODE=demo|live`）**：
   - 学员练习、内网离线演示、CI 自动化回归时使用 `demo` 模式——它依然真实生成符合 OpenAI 格式的 SSE `data: {...}\n\n` 行流，并由真实的 `parse_sse_lines()` 解析器逐帧提取内容，**零 API Key 即可跑通完整流式管道**！
   - 接入真实云端或本地 vLLM 时只需设置 `LLM_MODE=live` 与 `.env` 密钥即可无痛切换。
2. **指数退避重试（Exponential Backoff）**：
   - 当上游返回 `429 Too Many Requests` 或偶发网络超时，按 $t_k = t_0 \cdot 2^{k-1}$ 间隔重试 `max_retries` 次。
3. **熔断降级兜底（Circuit Breaker Fallback）**：
   - 超过最大重试次数后绝不向前端抛出裸 `500 Traceback`，而是记录 `fallback_triggered = True` 并返回结构化降级响应，保住业务 SLA！
4. **全维度 `StreamMetrics` 账本**：
   - 每次调用自动产出 `trace_id`, `prompt_tokens`, `completion_tokens`, `ttft_ms`, `total_ms`, `retries`, `estimated_cost_cny`，为 Day 04 的 AIOps 监控大盘无缝铺路。
