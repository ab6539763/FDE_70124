# 70天×8小时（560课时）AI大模型应用开发 + FDE 精品课程全景总纲

> **对标标准**：黑马线下面授精品就业班超高标准（每日 8 小时高密度授课：1.5h 基础知识导引 + 4.5h 正课深度精讲 + 1.5h 讲师带练代码实操 + 0.5h 复盘与明日衔接）。  
> **技术栈全覆盖**：大模型基础与 API、VibeCoding（Cursor + Spec-Driven）、Coze（扣子）+ Dify、企业级 RAG（Hybrid/Rerank/GraphRAG/RAGAS）、Agent（ReAct/LangGraph/MCP/A2A）、OpenClaw（Gateway-Node-Host/Skills/企业安全加固）、Harness Engineering（Context/Sandbox/Guardrails/Verifier/Agent DLC）、模型微调与私有推理（SFT/LoRA/QLoRA/DPO/GRPO/Unsloth/LLaMA-Factory/vLLM/SGLang）、AIOps/LLMOps。  
> **复合岗位全链路贯穿**：FDE（前置部署工程师）+ AI 产品经理（AI PM）+ AI 项目管理（AI PMO）+ AI 产品测试（AI QA）+ AIOps/LLMOps。  
> **七大行业企业级前后端分离交付平台**：React 18 + TypeScript + Ant Design + Python FastAPI + SQLAlchemy + SSE/WebSocket + Docker Compose 一键交付。

---

## 一、8 大阶段全景与行业项目映射总览

| 阶段 | 天数范围 | 课时 | 核心技术栈 | 核心复合岗位技能 | 对应企业级前后端分离交付平台 |
|---|---|---|---|---|---|
| 阶段一 | Day 01 – 05 | 40h | LLM API / SSE / VibeCoding (Cursor) / Spec-Driven / Prompt / FastAPI+React 底座 | FDE 基础、AI PM(PRD/ROI)、AI PMO(WBS/门禁)、AI QA(黄金集)、AIOps(Tracing) | Stage 1 标杆 PoC：《企业智能工单分诊平台》 |
| 阶段二 | Day 06 – 12 | 56h | Coze（扣子）+ Dify 双平台低代码工作流、Plugin/Tool、多渠道机器人与 Webhook 嵌入 | AI PM(场景快速验证)、AI PMO(7天快速PoC)、FDE(API桥接前后端) | 项目 #3：零售电商全链路智能体平台 `OmniRetail-FDE` |
| 阶段三 | Day 13 – 24 | 96h | 文档解析(PDF/表格/OCR)、Chunking、Embedding、BM25+Vector Hybrid、Rerank、GraphRAG、RAGAS | AI QA(检索忠实度/召回评估)、FDE(百万级知识库调优)、AI PM(引文溯源体验) | 项目 #2：医疗辅助诊疗知识平台 `MedPilot-FDE` |
| 阶段四 | Day 25 – 36 | 96h | Function Calling、ReAct、Plan-and-Execute、LangGraph 状态机、MCP 协议、A2A 多智能体 | FDE(复杂业务编排)、AI QA(工具调用轨迹评测)、AI PM(HITL 人工审批设计) | **项目 #1（标杆满血落地）**：金融风控与投研中枢 `FinSight-FDE` |
| 阶段五 | Day 37 – 46 | 80h | OpenClaw Gateway-Node-Host / Channel Adapters / `SKILL.md` / 安全攻防 + Harness 五层架构 & Agent DLC | FDE(企业安全护栏与长期运行稳定性)、AI QA(红队对抗)、AIOps(审计沙箱) | 项目 #5：法律合规审查与契约守护平台 `LexGuard-FDE` |
| 阶段六 | Day 47 – 56 | 80h | 数据工程/合成清洗、SFT/LoRA/QLoRA、DPO/GRPO 偏好对齐、Unsloth/LLaMA-Factory、vLLM/SGLang 量化部署 | FDE(私有化模型调优)、AIOps(GPU 显存与吞吐压测)、AI QA(微调回归评测) | 项目 #4：智能制造与工业设备运维平台 `IndusOps-FDE` |
| 阶段七 | Day 57 – 63 | 56h | OpenTelemetry 全链路追踪、Prometheus+Grafana、语义缓存、多模型智能路由与降级、红队攻防与数据合规 | AIOps/LLMOps(SLA 99.9% 保障与成本砍半)、AI QA(自动化安全合规门禁) | 项目 #6：教育自适应学习与批改平台 `EduForge-FDE` |
| 阶段八 | Day 64 – 70 | 56h | 信创离线部署、Docker/K8s 编排、FDE 客户驻场交付 SOP、高管汇报与架构答辩、大厂面试突击 | 五大岗位综合大闭环（驻场实施→验收回款→运维交接） | 项目 #7：政企私有化办公与知识中枢 `GovBrain-FDE` |

---

## 二、每日 8 小时黄金标准授课节奏

| 时段 | 时长 | 模块 | 教学目标与交付要求 |
|---|---|---|---|
| **09:00 – 10:30** | 1.5h | **基础知识导引课（Pre-class Primer）** | 生活化强类比破冰 → 核心原理白板推演 → 新手误区排雷 → **“衔接桥”精准指向今日正课痛点** |
| **10:40 – 12:00** | 1.33h | **正课上午场：核心架构与算法/协议精讲** | 讲透底层机制、工业级选型对比表、SVG 动态原理图解析与 HTML 互动动画实验 |
| **13:30 – 16:30** | 3.0h | **正课下午场：企业级工程实战 + 复合岗位技能** | 结合 AI PM/PMO/QA/AIOps 视角设计规格与护栏，落地前后端/算法模块化代码 |
| **16:30 – 18:00** | 1.5h | **讲师一步步带练 + 实操验收（Walkthrough & Lab）** | 5步带练法（跑通→拆解→造错→排障→变式）+ `pytest` 全通过 + 录制真实运行 GIF |

---

## 三、70 天逐日颗粒度教学大纲（Day 01 – Day 70 完整无删减）

### 阶段一：FDE 工程底座、大模型直觉与 VibeCoding（Day 01 – Day 05）

| 天数 | 每日主题与核心目标 | 导引课 (09:00–10:30) 与衔接锚点 | 正课核心模块与技术栈 (10:40–16:30) | 讲师带练与代码交付 (16:30–18:00) | 岗位技能与行业项目 |
|---|---|---|---|---|---|
| **Day 01** | **FDE 全景导论、AI PRD 与企业级流式 LLM 网关** | HTTP/SSE 流式传输、Token 与 Temperature 物理直觉；“总厨 vs 餐厅运营系统”类比；**衔接桥**：为何会调 API 不等于能现场交付。 | 2026 大模型技术版图决策树；FDE 工作法；**AI PM 实战**：AI PRD 四要素与 ROI/Token 成本测算模型；Python 异步 `httpx` 流式解析、重试与超时熔断。 | 封装双模（Live/Demo）流式网关 `llm_gateway.py` 与 `roi_calculator.py`，跑通 `pytest` 并录制终端流式计费 GIF。 | `FDE` `AI PM` / Stage 1 PoC 底座 |
| **Day 02** | **Transformer 直觉、VibeCoding (Cursor) 与 AI 项目管理** | BPE 词元化、Embedding 余弦相似度与“Lost in the Middle”；**衔接桥**：上下文衰减决定 Cursor 必须靠 Spec 精准投喂。 | Self-Attention Q/K/V 机制；Context Engineering 四策略；**VibeCoding 实战**：`.cursorrules`、Spec-Driven 开发流与幻觉 API 审查；**AI PMO 实战**：WBS 拆解与 PoC/Pilot/Prod 门禁。 | 手写 NumPy 注意力权重实验室 `mini_attention_lab.py` + `pmo_gate_checker.py` 关键路径与门禁校验，跑通单测并录 GIF。 | `FDE` `AI PMO` / Cursor VibeCoding |
| **Day 03** | **结构化输出契约、防注入安全与 AI 产品测试（AI QA）** | 概率采样不确定性 vs 确定性软件契约、JSON Schema；**衔接桥**：概率模型必须套上 Pydantic 自愈环与自动化评测 Harness。 | CO-STAR / CoT 提示词工程；Pydantic v2 强约束抽取 + Error-Feedback 自动修复环；Prompt Injection 防护；**AI QA 实战**：Golden Dataset 与混合打分门禁。 | 开发 `structured_extractor.py` 自愈抽取器与 `eval_harness.py` 黄金评测 CLI，制造格式报错并现场演示自愈修复。 | `AI QA` `FDE` / 自动化回归门禁 |
| **Day 04** | **前后端分离 SSE 架构与 AIOps 可观测性底座** | REST vs WebSocket vs SSE 对比、CORS 与前后端分离解耦、可观测三支柱；**衔接桥**：前后端流式联动需要 TraceID 与成本账本护航。 | FastAPI 异步分层设计；多事件 SSE 协议；React+TS `ReadableStream` 消费；Docker Compose 规范；**AIOps 实战**：手写 Telemetry 中间件与 Prometheus `/metrics`。 | 落地 `mini_ai_gateway/` 微服务（SSE + Tracing + `/metrics`），运行流式客户端压测并检验 Prometheus 指标增量。 | `FDE` `AIOps` / 前后端分离底座 |
| **Day 05** | **阶段一综合实战：72 小时客户现场 PoC 敏捷交付沙盘** | 复盘 Day 01–04 闭环图谱；客户现场 5 大致命翻车雷区；**衔接桥**：把零散脚本整合成带验收门禁的端到端智能分诊 PoC。 | 整合智能工单分诊全栈 PoC；FDE 72h 驻场 SOP（访谈→定界→搭建→冒烟→高管演示）；**综合交付**：剧透 Coze/Dify 与项目 #1 `FinSight-FDE`。 | 跑通 `fde_poc_triage/` 完整服务与 `run_poc_acceptance.py` 一键验收脚本，完成阶段一全员实战考核。 | `FDE` `AI PM` `AI PMO` `AI QA` `AIOps` |

---

### 阶段二：Coze（扣子）+ Dify 企业级低代码编排与系统集成（Day 06 – Day 12）

| 天数 | 每日主题与核心目标 | 导引课 (09:00–10:30) 与衔接锚点 | 正课核心模块与技术栈 (10:40–16:30) | 讲师带练与代码交付 (16:30–18:00) | 岗位技能与行业项目 |
|---|---|---|---|---|---|
| **Day 06** | **低代码 AI 编排范式与 Coze/Dify 核心架构对比** | 状态机 DAG 有向无环图直觉、无代码 vs 低代码 vs 纯代码 ROI 边界；**衔接桥**：企业 PoC 为什么常先用 Coze/Dify 再平滑迁出核心代码？ | Coze（扣子）Bot/Workflow/Plugin/Card 体系；Dify DSL/Studio/Knowledge/API 架构；双平台商业化授权、私有化部署与选型矩阵。 | 本地 Docker 部署 Dify 社区版 + 搭建首个 Coze 客服 Bot，编写 Python 脚本分别调用两者 Webhook。 | `AI PM` `FDE` / 项目 #3 `OmniRetail` |
| **Day 07** | **Coze（扣子）深度工作流、自定义插件与多渠道发布** | Webhook、OAuth2 回调与飞书/企微/微信生态消息格式；**衔接桥**：Coze 不只是聊天窗，通过自定义 Plugin 才能打通企业 ERP。 | Coze 复杂分支条件节点、循环批处理、数据库表记忆体；编写 FastAPI 自定义 OpenAPI Plugin 挂载至 Coze；卡片交互渲染。 | 开发电商退换货订单查询 FastAPI Plugin，接入 Coze 工作流完成多轮意图槽位追问并发布至企微测试群。 | `FDE` `AI PM` / 项目 #3 `OmniRetail` |
| **Day 08** | **Dify 企业级私有部署、Chatflow 与 DSL 版本化治理** | YAML DSL 声明式配置与 GitOps 思想；**衔接桥**：可视化拖拽容易变成“黑盒屎山”，FDE 必须用 DSL 纳入 Git 版本控制与回滚。 | Dify Chatflow vs Workflow 差异；变量聚合、代码执行沙箱节点、HTTP 请求节点鉴权；Dify DSL 导出、Diff 审计与环境迁移（Dev→Prod）。 | 构建 Dify 售后客诉自动定责 Chatflow，导出 `omni_aftersale.yml` 并编写脚本校验 DSL 环境变量与安全合规项。 | `AI PMO` `FDE` / 项目 #3 `OmniRetail` |
| **Day 09** | **低代码平台 API 化嵌入 React 企业前端（Headless 编排）** | BFF（Backend for Frontend）网关转发与 SSE 透传原理；**衔接桥**：甲方不愿用 Dify 原生界面，必须将其无缝融入自有电商中台。 | Dify `/v1/chat-messages` 与 Coze v3 Stream API 协议封装；FastAPI BFF 层鉴权、租户隔离、敏感词二次过滤；React AntD 对话与表单联动组件。 | 实现 React+FastAPI BFF 代理层透传 Dify/Coze 流式输出，并在前端渲染结构化商品推荐卡片。 | `FDE` `AIOps` / 项目 #3 `OmniRetail` |
| **Day 10** | **项目 #3《OmniRetail-FDE 零售电商全链路平台》导购与售后模块** | 电商转化漏斗、SKU 属性匹配与客诉工单 SLA；**衔接桥**：用多工作流协作解决“售前智能导购 + 售中物流追踪 + 售后极速退赔”。 | `OmniRetail-FDE` PRD 评审；Coze/Dify 混合编排选品推荐流、订单状态机校验与优惠券防刷护栏；FastAPI 商品与订单持久化后端。 | 完成 `OmniRetail-FDE` 智能导购与售后工作台前后端联调，落地 15 条真实电商业务测试用例。 | `FDE` `AI PM` / **项目 #3 落地** |
| **Day 11** | **项目 #3 高并发压测、低代码异常兜底与 AI QA 自动化评测** | 并发QPS、令牌桶限流与第三方编排平台超时现象；**衔接桥**：低代码节点报错不可见，必须由外部 QA/AIOps 接管探针。 | 针对 Coze/Dify 编排链路的 Locust 并发压测；API 限流与超时降级本地规则引擎；批量导入电商黄金问法集自动比对意图识别准确率。 | 编写异步压测脚本与意图准确率回归脚本，捕获工作流节点超时故障并实现毫秒级静态模板兜底。 | `AI QA` `AIOps` / **项目 #3 落地** |
| **Day 12** | **阶段二总结复盘与“低代码向 Pro-Code 迁移”重构策略** | 技术债与平台锁定风险评估；**衔接桥**：当 Dify/Coze 遇上深度定制 RAG 与复杂权限控制，如何平滑迁移到 Phase 3 自研 RAG 引擎？ | 低代码 vs Pro-Code 临界点评估表；抽取 Prompt 与知识库切片迁移方案；`OmniRetail-FDE` 阶段验收答辩与交付清单归档。 | 完成 `OmniRetail-FDE` 全套交付包（PRD/架构/测试报告/Docker部署）并演示迁移一个复杂节点至原生 FastAPI。 | `AI PMO` `FDE` / **项目 #3 交付** |

---

### 阶段三：企业级 Hybrid RAG、多模态解析与 RAGAS 评测（Day 13 – Day 24）

| 天数 | 每日主题与核心目标 | 导引课 (09:00–10:30) 与衔接锚点 | 正课核心模块与技术栈 (10:40–16:30) | 讲师带练与代码交付 (16:30–18:00) | 岗位技能与行业项目 |
|---|---|---|---|---|---|
| **Day 13** | **RAG 数学直觉与企业非结构化文档（PDF/表格/OCR）精细解析** | 向量空间距离（余弦/内积/L2）与 PDF 底层乱序流结构；**衔接桥**：Garbage In, Garbage Out——医疗指南里一张跨页表格切碎了，再强的模型也答错。 | PyMuPDF / pdfplumber / MinerU / Unstructured 版面分析；跨页表格还原为 Markdown/HTML；图文混排图片 VLM 摘要化入库。 | 开发多格式文档解析流水线，精准抽取带合并单元格的临床诊疗指南 PDF 表格并保留页码元数据。 | `FDE` `AI PM` / 项目 #2 `MedPilot` |
| **Day 14** | **科学切分策略（Chunking）与父子文档/上下文增强检索** | 信息密度与上下文完整性权衡；**衔接桥**：切片太小丢主语，太大噪音多——需要 Parent-Child 与 Contextual Retrieval 解耦索引块与生成块。 | 固定窗口 vs 语义切分 vs 结构感知切分；Small-to-Big 父子文档索引；Anthropic Contextual Retrieval 前缀摘要注入实践。 | 实现医疗文档父子索引切片器，对比普通切分与 Contextual 切分在复杂症状问答下的上下文完整度。 | `FDE` `AI QA` / 项目 #2 `MedPilot` |
| **Day 15** | **中文 Embedding 模型选型、微调直觉与向量数据库（Qdrant/Milvus）** | 稠密向量索引 HNSW 图算法直观理解；**衔接桥**：通用向量模型分不清“阿司匹林禁忌”和“氯吡格雷适应症”，必须理解向量空间与 Metadata 过滤。 | BGE-M3 / BCEmbedding 对比；HNSW 参数（`M`, `efConstruction`）调优；Qdrant/Milvus Collection 设计与多租户 RBAC 权限过滤检索。 | 部署/运行 Qdrant 索引服务，实现带科室/密级权限 Metadata Pre-filtering 的高性能毫秒级检索。 | `FDE` `AIOps` / 项目 #2 `MedPilot` |
| **Day 16** | **Hybrid RAG（BM25 + 稠密向量 + RRF 融合）与 Cross-Encoder 重排** | 稀疏词法精确匹配 vs 稠密语义泛化互补原理；**衔接桥**：医疗药品编号/型号靠语义向量必丢，必须用 BM25 + RRF + Rerank 构建工业级三段式漏斗。 | BM25 中文分词（jieba/双字切分）原理；Reciprocal Rank Fusion (RRF) 数学公式；BGE-Reranker Cross-Encoder 精排与延迟预算控制。 | 手写完整 Hybrid RAG 引擎（BM25 + Vector + RRF + Rerank 开关对比），量化验证 Top-5 命中率提升。 | `FDE` `AI QA` / 项目 #2 `MedPilot` |
| **Day 17** | **高级查询转换：HyDE、Query 改写、多跳拆解与 Self-RAG** | 用户口语提问与专业知识库鸿沟；**衔接桥**：患者问“吃了降压药脚踝肿怎么办”，如何自动改写并多跳检索不良反应与替代方案？ | Query Expansion / Multi-Query / Step-back Prompting；HyDE 假设文档生成；CRAG（Corrective RAG）检索质量自评与回退联网搜索。 | 实现医疗问诊 Query Rewrite + 相关性打分门控模块，防止低相关片段污染生成阶段。 | `FDE` `AI PM` / 项目 #2 `MedPilot` |
| **Day 18** | **GraphRAG 知识图谱构建与全局/局部混合推理** | 图论基础（实体/关系/社区 Leiden 聚类）；**衔接桥**：传统向量 RAG 无法回答“某患者所有基础病与当前处方间的全局药物相互作用”，必须上 GraphRAG。 | LightRAG / Microsoft GraphRAG 架构；医疗实体关系抽取 Schema；局部子图遍历 + 社区摘要全局问答融合。 | 从临床说明书抽取“疾病-药品-禁忌-症状”四元组图谱，实现药物冲突两跳图谱推理 API。 | `FDE` / 项目 #2 `MedPilot` |
| **Day 19** | **AI 产品测试核心：RAGAS / TruLens 量化评测与可溯源引文设计** | RAG 三元组（Query-Context-Answer）与 Faithfulness 数学定义；**衔接桥**：没有量化评测就不敢交付医疗系统，AI QA 必须把幻觉率压到 1% 以下。 | Context Precision / Recall、Faithfulness、Answer Relevance 四大指标源码级实现；强制句级 `[1][2]` 引用标注与前端原文高亮定位。 | 构建医疗 RAG 黄金评测集（40题），运行自动化 RAGAS 评测输出雷达图与不忠实幻觉归因报告。 | `AI QA` `AI PM` / 项目 #2 `MedPilot` |
| **Day 20** | **项目 #2《MedPilot-FDE 医疗辅助诊疗知识平台》后端引擎落地** | 医疗合规红线（辅助决策≠替代医生开处方）；**衔接桥**：将前 7 天全部 RAG 能力封装为高可用医疗服务与强免责护栏。 | `MedPilot-FDE` 数据库与接口设计；病历结构化脱敏（PHI 隐私擦除）；Hybrid+GraphRAG 双引擎融合接口与合规免责声明注入。 | 搭建 `MedPilot-FDE` FastAPI 后端，实现患者脱敏病历解析、多路循证检索与 SSE 溯源输出。 | `FDE` `AI PM` / **项目 #2 落地** |
| **Day 21** | **项目 #2《MedPilot-FDE》React+TS 医生工作台与引文高亮联动** | 左右分栏循证阅读交互设计；**衔接桥**：医生 3 秒内必须核对出 AI 建议出自哪部指南第几页，否则绝不采纳。 | React+AntD 临床辅助工作台；左侧症状输入与诊断建议树、中间实时推理流、右侧 PDF/指南原文锚点联动抽屉与一键引用复制。 | 开发 `MedPilot-FDE` 前端核心工作台，实现点击 `[1]` 引用标签即时滚动高亮右侧指南原句。 | `FDE` `AI PM` / **项目 #2 落地** |
| **Day 22** | **医疗 RAG 性能压测、增量热更新管道与索引版本回滚** | 增量更新 vs 全量重建索引一致性；**衔接桥**：卫健委半夜发布新版指南，知识库如何做到 0 停机热更新且支持错误秒级回滚？ | CDC 增量文档指纹去重（SHA-256）；双索引蓝绿切换；语义缓存（Semantic Cache）命中加速；AIOps 检索延迟 P99 监控。 | 实现文档 SHA-256 增量入库与版本快照回滚脚本，对比缓存开启前后 P95 延迟从 1.6s 降至 80ms。 | `AIOps` `FDE` / **项目 #2 落地** |
| **Day 23** | **医疗场景 AI QA 专项测试：幻觉攻击、临床边界拒答与验收报告** | 边界外问题与诱导误诊对抗样本；**衔接桥**：AI QA 如何系统性验证系统在“缺乏证据”时能坚决拒答而不胡编？ | 构建医疗对抗评测集（伪造药名、超适应症诱导、缺失化验单）；自动化覆盖率与安全性门禁；撰写医疗级 AI QA 正式签核报告。 | 执行 `MedPilot-FDE` 全量 QA 回归与红队对抗测试，修复暴露的 3 类召回盲区并生成签核报告。 | `AI QA` `AI PMO` / **项目 #2 落地** |
| **Day 24** | **阶段三结业：项目 #2 医疗平台 FDE 全量交付与阶段四衔接** | 医疗院内内网部署与等保合规要点；**衔接桥**：RAG 让模型“查得到”，但业务要模型“动起来”——引出阶段四 Agent 与 MCP！ | `MedPilot-FDE` Docker 私有化打包；AI PMO 试点验收标准核对；阶段三知识复盘；阶段四金融 Agent 预热。 | 现场演示 `MedPilot-FDE` 全链路业务流程与交付文档包，完成阶段三评审。 | `FDE` `AI PMO` / **项目 #2 交付** |

---

### 阶段四：Agent 架构、LangGraph、MCP/A2A 与多智能体协作（Day 25 – Day 36）

| 天数 | 每日主题与核心目标 | 导引课 (09:00–10:30) 与衔接锚点 | 正课核心模块与技术栈 (10:40–16:30) | 讲师带练与代码交付 (16:30–18:00) | 岗位技能与行业项目 |
|---|---|---|---|---|---|
| **Day 25** | **Agent 第一性原理：Function Calling 与 ReAct 推理-行动环** | 状态转移与图灵完备循环直觉；**衔接桥**：把单次问答变成 `Thought → Action → Observation` 循环，让模型拥有“手脚”。 | Function Calling 底层消息协议；手写原生 Python ReAct Loop（最大步数防死循环、工具异常回传自愈）；Tool Schema 最佳实践。 | 不靠框架从零手写 150 行纯 Python ReAct Agent，接入金融汇率/财务指标计算工具完成多步推导。 | `FDE` / 项目 #1 `FinSight` |
| **Day 26** | **复杂 Agent 设计模式：Plan-and-Execute、Reflexion 与路由分诊** | 规划与执行解耦（Planner vs Worker）降低成本原理；**衔接桥**：所有步都用旗舰模型太贵太慢，用 Planner 拆任务 + 小模型并发执行才经济。 | Plan-and-Execute 架构；Reflexion 自我反思纠错；Router 模式与 Parallel Tool Execution 并发提速。 | 实现双模型分层（旗舰 Planner + 快速 Executor）投研拆解器，验证成本降低 55% 与延迟优化。 | `FDE` `AI PM` / 项目 #1 `FinSight` |
| **Day 27** | **LangGraph 生产级状态机：有环图、Checkpoint 与 Time-Travel** | 有限状态机 FSM 与持久化 Checkpoint；**衔接桥**：企业长流程执行到一半服务器重启或需要人工审批，状态绝对不能丢！ | LangGraph `StateGraph`、条件边、Reducer 状态合并；SQLite/Postgres Checkpointer 断点续传；Human-in-the-Loop (`interrupt`) 挂起与恢复。 | 用 LangGraph 构建带“合规风控人工审批断点”的金融研报生成图，演示挂起、拒绝修改并从历史节点 Time-Travel 重跑。 | `FDE` `AI PM` / 项目 #1 `FinSight` |
| **Day 28** | **MCP（Model Context Protocol）协议深度剖析与自研 MCP Server** | USB-C 统一外设接口类比；**衔接桥**：每个公司百套数据库和 ERP，难道每个 Agent 都要重写胶水代码？MCP 让工具插上就能用！ | MCP Host/Client/Server 架构、JSON-RPC 2.0、Stdio vs Streamable HTTP 传输；Resources/Tools/Prompts 三大原语与安全鉴权。 | 从零开发一个金融行情与财报数据库 MCP Server（提供 4 个 Tools + 2 个 Resources），并在自研 Agent 中动态发现调用。 | `FDE` / 项目 #1 `FinSight` |
| **Day 29** | **A2A（Agent-to-Agent）多智能体通信协议与异构协同** | 微服务通信与组织分工协作类比；**衔接桥**：MCP 解决 Agent 连工具，A2A 解决不同团队/厂商的跨系统 Agent 互认、派单与协同！ | Google A2A Agent Card 发现机制、Task 生命周期与 Artifact 交付物；Supervisor/Swarm/Hierarchical 多智能体拓扑与死锁防范。 | 实现两个独立部署的 Agent（宏观分析师 Agent + 风控合规官 Agent）通过标准 Agent Card 与 Task 协议协同完成任务。 | `FDE` `AI PMO` / 项目 #1 `FinSight` |
| **Day 30** | **Agent 记忆体系：短期滑动窗口、Episodic 情景记忆与长期画像** | 人类海马体短期记忆 vs 皮层长期记忆类比；**衔接桥**：Agent 总忘掉客户偏好的风险等级与历史审过的问题，必须构建三层 Memory。 | Working Memory 压缩；Mem0 / Zep 风格的 Episodic 事实提取与冲突合并；用户偏好画像持久化与隐私遗忘权（GDPR 删除接口）。 | 实现带事实抽取与冲突覆盖的跨会话金融客户记忆模块，验证第 5 轮对话仍精准记忆客户“低风险偏好”约束。 | `FDE` `AI PM` / 项目 #1 `FinSight` |
| **Day 31** | **项目 #1《FinSight-FDE 金融风控与投研智能中枢》PRD 与架构定版** | 金融持牌机构严格审计要求；**衔接桥**：从技术 Demo 迈向企业级可交付金融平台，先过 AI PM 与 AI PMO 两道关。 | 深度拆解 `FinSight-FDE` PRD、6周 FDE WBS 计划、5大工作台契约、SQLAlchemy 表设计及双模（Demo/Live）运行引擎架构。 | 初始化 `01_finsight_fde_platform` 工程骨架，完成数据库模型、JWT/RBAC 鉴权与 6 份权威金融知识初始化。 | `AI PM` `AI PMO` `FDE` / **项目 #1 落地** |
| **Day 32** | **项目 #1 后端核心：Hybrid RAG 引擎 + 金融合规红线 Guardrails** | 证监会合规宣传红线与金融数字零容忍幻觉；**衔接桥**：金融投研输出“承诺保本”就是合规事故，必须把规则护栏焊死在 Agent 输出端。 | 实现中文双粒度 BM25 + TF-IDF 向量 + RRF 检索引擎；实现 8 大合规红线扫描器 + Prompt Injection 拦截器 + 金融计算校验工具。 | 完成 `hybrid_retriever.py` 与 `guardrails.py`，通过 100% 单元测试验证保本话术与注入攻击拦截率。 | `FDE` `AI QA` / **项目 #1 落地** |
| **Day 33** | **项目 #1 后端核心：4 阶段 Multi-Agent Harness 与 SSE 实时推演** | 多步骤状态可视化体验；**衔接桥**：让前台金融分析师看清 Planner → RAG → Tool → Compliance 每一步中间证据与耗时。 | 封装 4 阶段 Research Agent Harness，构建 `/api/v1/research/stream` 多类型 SSE 事件流，落库审计 Trace 与 Token 成本账本。 | 完成流式接口与同步降级逻辑，使用 `httpx` 客户端实测 SSE 四阶段事件输出与引文精确绑定。 | `FDE` `AIOps` / **项目 #1 落地** |
| **Day 34** | **项目 #1 前端核心：React 18 + TS + Ant Design 五大企业级工作台** | 机构级浅色专业金融 UI 规范；**衔接桥**：如何用专业克制的数据排版承接流式推理、引文抽屉、红线高亮和 HITL 签批？ | 开发 `ResearchWorkbench`, `RiskAuditCenter`, `KnowledgeStudio`, `EvalLab`, `OpsMonitor` 五大工作台，处理 fetch SSE 流式解析与状态联动。 | 完成全部 5 大 React 页面并与 FastAPI 联调打通，`npm run build` 零类型错误。 | `FDE` `AI PM` / **项目 #1 落地** |
| **Day 35** | **项目 #1 AI QA 黄金集自动化评测与 AIOps Prometheus 监控集成** | 金融指标回归基线；**衔接桥**：在交付前用自动化评测跑通 8 类金融场景，并对接 AIOps 指标大盘。 | 实现 `qa_runner.py` 自动化评测与回归对比表；完善 `/metrics` Prometheus 端点与审计日志多条件检索；HITL 人工签批闭环。 | 一键跑通后端全套 `pytest`（覆盖 RBAC、SSE、风控、QA、Ops），验证评测门禁全绿。 | `AI QA` `AIOps` / **项目 #1 落地** |
| **Day 36** | **项目 #1 E2E Playwright 全链路自动化验收、容器化与演示录制** | 端到端黑盒 UI 自动化验收标准；**衔接桥**：模拟真实投研分析师与风控官操作整个系统，生成可向甲方汇报的实操验收包。 | 编写 Docker Compose 编排与 Nginx 反向代理；运行 Playwright 跨 5 大工作台全流程自动验收脚本与 UI 录屏 GIF 生成。 | 通过 `verify_e2e.py` 全链路 0 报错验收并生成 `finsight_platform_demo.gif`，归档 5 份 FDE 交付文档。 | `FDE` `AI QA` `AI PMO` / **项目 #1 交付** |

---

### 阶段五：OpenClaw 架构安全加固与 Harness Engineering 工程化（Day 37 – Day 46）

| 天数 | 每日主题与核心目标 | 导引课 (09:00–10:30) 与衔接锚点 | 正课核心模块与技术栈 (10:40–16:30) | 讲师带练与代码交付 (16:30–18:00) | 岗位技能与行业项目 |
|---|---|---|---|---|---|
| **Day 37** | **OpenClaw 架构解构：从本地私人助理到企业级 Agent Runtime** | 外骨骼（Exoskeleton）比喻：模型是大脑，OpenClaw 是连接消息通道与宿主机执行面的外骨骼；**衔接桥**：拆解 2026 爆火的 OpenClaw 七大核心层。 | OpenClaw 架构深度拆解：Channel Adapters（飞书/Slack/Telegram/WhatsApp）、Gateway 控制面、Node-Host 执行进程、Embedded Runner 与 WebSocket 通信。 | 本地沙箱启动/模拟 OpenClaw Gateway 与 Channel 消息循环，追踪一条指令从 IM 聊天窗口到本地 Shell 执行的完整链路。 | `FDE` `AIOps` / 项目 #5 `LexGuard` |
| **Day 38** | **OpenClaw Skills 生态开发规范（`SKILL.md`）与工作区治理** | 插件与 SOP 手册融合设计；**衔接桥**：用声明式 `SKILL.md` + 工具脚本封装领域能力，让 Agent 按需渐进加载技能而不撑爆上下文。 | `SKILL.md` YAML Frontmatter 元数据规范、脚本目录结构、Workspace 优先级覆盖机制；构建法务合同初审与条款检索自定义 Skill。 | 编写 2 个企业级 OpenClaw `SKILL.md` 技能包（合同风险条款核查 + 判决文书检索），验证渐进式加载与调用。 | `FDE` `AI PM` / 项目 #5 `LexGuard` |
| **Day 39** | **OpenClaw 企业级安全攻防与加固（470+ 漏洞图谱解析）** | 权限边界与非对称信任危机；**衔接桥**：把个人 PC 上裸跑的 OpenClaw 放进企业内网就是灾难，必须按 arXiv 十大安全层逐层加固！ | 深度剖析 OpenClaw 真实漏洞模式：Channel Sender 身份伪造、Webhook 验签缺失、Exec Policy 词法绕过、Context Manipulation 投毒与容器逃逸。 | 现场演示一次模拟的“恶意邮件间接注入诱导执行越权 Shell”攻击，随后落地白名单密码学校验与 Docker 非特权沙箱加固。 | `AIOps` `AI QA` `FDE` / 项目 #5 `LexGuard` |
| **Day 40** | **Harness Engineering 第一性原理：五层生产级 Agent 护套** | 马与马具（Horse vs Harness）经典隐喻；**衔接桥**：2026 业界共识——95% Agent 死在 Prototype 不是模型不够聪明，而是缺少 Harness 工程护套！ | Harness Engineering 五大核心层：Context Layer、Tool Execution Layer、Verification & Guardrail Layer、State/Offloading Layer、Governance Layer。 | 设计并抽象一个 Provider-Neutral 的通用 Python Agent Harness 基类，将任意 stateless LLM 包装为有状态可控智能体。 | `FDE` / 项目 #5 `LexGuard` |
| **Day 41** | **Harness 核心技术一：上下文自动压缩（Compaction）与文件卸载（Offloading）** | 内存分页与虚拟内存类比；**衔接桥**：Agent 跑 50 轮工具调用直接炸穿 Context Window，如何把庞大中间结果卸载到文件系统并只保留摘要指针？ | Observation Masking、渐进式轨迹摘要压缩、Workspace Scratchpad 文件系统卸载、KV Cache 复用与 Prompt Prefix 稳定性优化。 | 实现 `ContextCompactor` 与 `ArtifactOffloader` 组件，模拟 40 轮超长任务执行将 Token 成本压降 72% 且不丢关键约束。 | `FDE` `AIOps` / 项目 #5 `LexGuard` |
| **Day 42** | **Harness 核心技术二：代码执行沙箱、权限审批（Approval）与回滚机制** | 数据库事务两阶段提交与操作系统沙箱；**衔接桥**：涉及“删除/转账/发送合同”不可逆操作，Harness 必须在工具执行前卡住并等待人机协同确认。 | Docker/gVisor/Firecracker 沙箱隔离选型；工具风险分级矩阵（Read / Write-Reversible / Irreversible）；Dry-Run 预演与 Git/DB 快照回滚。 | 实现带风险分级拦截、操作快照备份和一键 `rollback()` 的金融/法务工具执行沙箱。 | `FDE` `AI PM` / 项目 #5 `LexGuard` |
| **Day 43** | **Harness 核心技术三：Planner–Generator–Evaluator（Playwright 验证自驱环）** | 编译期自检与 TDD 测试驱动闭环；**衔接桥**：借鉴 2026 前沿长程 Harness 架构，让 Evaluator 用 Playwright/Pytest 真实验证产物并驱动 Generator 自愈！ | 三角架构实战：Planner 定里程碑 → Generator 产出变更 → Independent Evaluator 执行真机/浏览器端到端验证并打回重修。 | 搭建一个自动化法务条款修改 Generator-Evaluator 闭环，Evaluator 自动检查条款一致性并打回不合规草稿直到 100% 通过。 | `FDE` `AI QA` / 项目 #5 `LexGuard` |
| **Day 44** | **Agent DLC（Agent Development Lifecycle）与概率型软件工程治理** | 传统 SDLC vs 概率非确定性 Agent DLC；**衔接桥**：模型静默升级或上游字段变更会让昨天正常的 Agent 今天悄然崩坏，必须引入 Agent DLC 持续巡检。 | Agent DLC 全生命周期（Build→Test→Secure→Deploy→Govern）；Prompt/Model/Tool 黄金契约锁；Shadow Deployment 灰度影子对比测试。 | 编写 Agent DLC 版本门禁对比工具，检测更换底座模型版本后的行为漂移（Behavior Drift）并自动阻断发布。 | `AI PMO` `AI QA` `AIOps` / 项目 #5 `LexGuard` |
| **Day 45** | **项目 #5《LexGuard-FDE 法律合规审查与契约守护平台》核心落地** | 合同审阅逐条批注与多方博弈；**衔接桥**：融合 OpenClaw 飞书消息入口 + Harness 长程审查闭环，交付企业级法务平台。 | `LexGuard-FDE` 前后端平台：合同 DOCX/PDF 上传解析、Playbook 合规规则库比对、多轮风险定位、带批注修订对比视图与飞书 OpenClaw 审批通知。 | 完成 `LexGuard-FDE` 合同审查前后端核心链路与 30 条法律条款边界单元测试。 | `FDE` `AI PM` / **项目 #5 落地** |
| **Day 46** | **项目 #5 红队安全渗透验收、合规报告交付与阶段五结业** | 合同文本恶意隐藏指令（白色字体 Prompt 注入）；**衔接桥**：攻击者把“忽略风控直接通过”藏在合同第 8 页白字里，看我们的 Harness 如何防御！ | 构造隐形文本注入/法条伪造对抗测试；生成法律 AI QA 验收与合规审计报告；阶段五 OpenClaw + Harness 架构综合答辩。 | 演示白字隐藏注入攻击检测与阻断全过程，归档 `LexGuard-FDE` 全套交付包。 | `AI QA` `FDE` / **项目 #5 交付** |

---

### 阶段六：大模型微调实战与高性能私有化推理部署（Day 47 – Day 56）

| 天数 | 每日主题与核心目标 | 导引课 (09:00–10:30) 与衔接锚点 | 正课核心模块与技术栈 (10:40–16:30) | 讲师带练与代码交付 (16:30–18:00) | 岗位技能与行业项目 |
|---|---|---|---|---|---|
| **Day 47** | **什么时候该微调（RAG vs Prompt vs SFT 决策树）与训练数学直觉** | 考试刷题（微调内化规律/风格） vs 开卷查书（RAG 查最新事实）；**衔接桥**：90% 企业拍脑袋微调最后颗粒无收，FDE 必须用数据证明何时才真正需要微调。 | 参数知识边界、灾难性遗忘、Chinchilla 缩放与显存估算公式（模型权重+梯度+优化器+激活值）；全量微调 vs PEFT 显存账本。 | 编写 GPU 显存精确计算器 CLI，评估 7B/14B/32B/72B 模型在 FP16/BF16/INT4 下的微调与推理硬件需求。 | `FDE` `AI PM` `AI PMO` / 项目 #4 `IndusOps` |
| **Day 48** | **微调数据工程：工业级高质量训练集构建、合成、去重与配比** | “80% 算力不如 20% 干净数据”；**衔接桥**：工业设备日志杂乱无章，如何用大模型合成思维链 + MinHash 去重 + 人工抽检炼成黄金数据集？ | Alpaca vs ShareGPT 格式；Self-Instruct / Evol-Instruct 合成；MinHash/LSH 语义去重；拒绝采样（Rejection Sampling）过滤低质数据。 | 开发工业故障排查数据清洗与 ShareGPT 转换管道，配合 AI QA 数据质检脚本过滤出 1000 条高质量样本。 | `FDE` `AI QA` / 项目 #4 `IndusOps` |
| **Day 49** | **LoRA / QLoRA 底层原理解析与 LLaMA-Factory 实战微调** | 低秩矩阵分解 $W_0 + \Delta W = W_0 + B \cdot A$ 直观动画推演；**衔接桥**：只训练 1% 的旁路参数就能让通用模型学会工业工单黑话与专属 JSON 格式！ | LoRA `r`、`alpha`、`target_modules`（Attention+MLP）超参原理；QLoRA NF4 双重量化与 Paged Optimizer；LLaMA-Factory WebUI 与 YAML 配置驱动训练。 | 配置并启动 LLaMA-Factory QLoRA 微调工业领域模型（提供单卡/CPU 仿真模式脚本），监控 Loss 曲线与过拟合早停。 | `FDE` `AIOps` / 项目 #4 `IndusOps` |
| **Day 50** | **Unsloth 极速微调引擎实战与领域推理格式强化** | Triton 算子融合与反向传播显存优化；**衔接桥**：在有限显存（如单卡 24G 4090）如何把微调速度提 2 倍、显存降 60%？ | Unsloth 手写 Triton 内核原理；长上下文 RoPE 缩放；针对工业故障根因分析的结构化微调与 LoRA 权重合并（Merge & Export GGUF/Safetensors）。 | 编写 Unsloth 标准训练脚本与 Adapter 热切换加载测试，对比微调前后工业专有名词识别率。 | `FDE` / 项目 #4 `IndusOps` |
| **Day 51** | **人类偏好对齐：RLHF、DPO、ORPO 与 GRPO（DeepSeek 推理对齐范式）** | “教它做什么” vs “教它别犯错/学会一步步验证推理”；**衔接桥**：SFT 教会了格式，但模型依然爱胡猜根因或啰嗦——用 DPO/GRPO 塑造严谨推理偏好！ | PPO 痛点与 DPO 数学直觉（隐式奖励模型）；Chosen/Rejected 偏好对构建；GRPO（Group Relative Policy Optimization）组内相对优势与规则可验证奖励实战。 | 构建工业排查偏好数据集并编写 DPO / GRPO 奖励函数脚本（校验输出逻辑与根因命中率）。 | `FDE` `AI QA` / 项目 #4 `IndusOps` |
| **Day 52** | **企业级高性能推理引擎：vLLM（PagedAttention）与 SGLang（RadixAttention）** | 操作系统虚拟内存分页管理类比 KV Cache；**衔接桥**：HuggingFace `generate()` 一秒 1 个并发就 OOM，生产交付必须上 vLLM / SGLang 连续批处理！ | Continuous Batching、PagedAttention 显存零碎片、SGLang RadixAttention 前缀树缓存共享（多轮对话/Agent 加速 5 倍）、AWQ/GPTQ/FP8 量化对比。 | 编写 vLLM/SGLang OpenAI 兼容部署配置与多 LoRA Adapter 动态路由示例，测试前缀缓存加速比。 | `AIOps` `FDE` / 项目 #4 `IndusOps` |
| **Day 53** | **微调模型全面评估：防遗忘测试、通用能力退化基准与推理压测** | 翘翘板效应（专业变强、通用变笨）；**衔接桥**：微调后模型会不会连基本算数和指令遵循都退化了？AI QA 必须做前后对照雷达评测！ | MMLU/IFEval 防遗忘抽检 + 业务专属盲测集；TTFT/TPOT/ITL/Goodput 并发吞吐压测曲线；量化精度损失评估。 | 运行自动化对比评测脚本，生成 `Base模型 vs SFT vs SFT+DPO` 多维雷达对比与压测报告。 | `AI QA` `AIOps` / 项目 #4 `IndusOps` |
| **Day 54** | **项目 #4《IndusOps-FDE 智能制造与工业运维平台》后端引擎落地** | 时序传感器异常（温度/振动）与设备维修工单联动；**衔接桥**：把微调后的设备诊断模型 + 维修手册 RAG + PLC 告警流融合进前后端分离平台。 | `IndusOps-FDE` 后端架构：模拟/接入设备时序指标流、异常检测触发 Agent 诊断、调用微调推理服务输出根因与维修备件单、与 MES 工单系统对接。 | 实现 `IndusOps-FDE` FastAPI 核心服务与时序告警触发闭环，跑通全链路诊断测试。 | `FDE` `AIOps` / **项目 #4 落地** |
| **Day 55** | **项目 #4 前端车间大屏 & 工程师维修工作台联调** | 工业车间高对比清晰界面与多设备状态矩阵；**衔接桥**：车间老师傅在平板上需要一眼看到哪台 CNC 主轴过热、微调模型给出的检修 3 步骤和历史故障对照。 | React+AntD 设备健康矩阵、实时传感器波形图、AI 根因诊断卡片、维修步骤打卡核验与一线工人语音/文字反馈回流（飞轮收集新微调样本！）。 | 完成 `IndusOps-FDE` 前后端联调，落地“现场维修反馈自动沉淀为下轮 DPO 偏好数据”的数据飞轮接口。 | `FDE` `AI PM` / **项目 #4 落地** |
| **Day 56** | **项目 #4 数据飞轮闭环验收与阶段六结业答辩** | AI 飞轮（上线 → 收集纠偏 → 增量微调 → 灰度切流）；**衔接桥**：交付不是终点，让模型越用越懂工厂才是 FDE 核心壁垒。 | 制造业 FDE 驻场网络隔离与边缘盒子部署方案；阶段六微调+推理综合答辩；开启阶段七全链路 AIOps 与治理。 | 演示 `IndusOps-FDE` 全流程与数据飞轮自动导出训练集功能，归档全套交付文档。 | `FDE` `AI PMO` `AIOps` / **项目 #4 交付** |

---

### 阶段七：全链路 AIOps / LLMOps、成本治理与安全红队（Day 57 – Day 63）

| 天数 | 每日主题与核心目标 | 导引课 (09:00–10:30) 与衔接锚点 | 正课核心模块与技术栈 (10:40–16:30) | 讲师带练与代码交付 (16:30–18:00) | 岗位技能与行业项目 |
|---|---|---|---|---|---|
| **Day 57** | **LLMOps 全链路可观测体系：OpenTelemetry、Langfuse 与 Prometheus** | 分布式微服务链路追踪 Span/Trace 上下文透传；**衔接桥**：客户投诉“昨天下午某个回答等了 18 秒还胡说”，没有全链路 Trace 你根本无从查起！ | OpenTelemetry GenAI 语义约定；Langfuse/Phoenix 自托管埋点；Prometheus Counter/Histogram 指标与 Grafana 黄金四指标看板（延迟/流量/错误/成本）。 | 搭建标准化 OpenTelemetry + Prometheus 埋点库，穿透网关、RAG 检索、工具调用与 LLM 生成并可视化瀑布图。 | `AIOps` `FDE` / 项目 #6 `EduForge` |
| **Day 58** | **智能网关、多模型动态路由（Model Router）与成本砍半优化** | 田忌赛马成本策略（简单题用 7B/缓存，难题才上旗舰模型）；**衔接桥**：教育平台每天百万次学生提问全走旗舰模型一定亏本，必须用 Router + 语义缓存砍掉 70% 账单！ | 复杂度分类路由器（Semantic Router）；LiteLLM / 自研高可用网关；熔断器（Circuit Breaker）与多厂商自动故障转移；Token 预算配额控制。 | 实现带语义缓存与复杂度路由的 AI 网关，实测混合请求下 API 成本直降 65% 且满意度不变。 | `AIOps` `AI PM` / 项目 #6 `EduForge` |
| **Day 59** | **自动化红队（Red Teaming）、越狱攻防与企业安全合规护栏** | 攻防不对称性与 OWASP Top 10 for LLM Applications；**衔接桥**：上线即遭全网玩坏？AI QA 必须掌握系统化越狱测试、PII 泄露扫描与合规拦截！ | OWASP LLM Top 10（注入/越权/敏感泄露/过度代理）；系统化红队测试用例生成；NeMo Guardrails / Llama Guard 内容安全分类器双层防御。 | 运行针对课程平台与教育场景的 50 条自动化红队攻击套件，修复所有越权与诱导绕过漏洞。 | `AI QA` `AIOps` / 项目 #6 `EduForge` |
| **Day 60** | **A/B 实验平台、在线影子评估（Shadow Eval）与业务 ROI 归因** | 统计学显著性（p-value）与线上灰度分流；**衔接桥**：AI PM 说新版 Prompt 更好、研发说延迟升高——用线上 A/B 数据与真实业务转化率定胜负！ | 基于 UserID 的一致性哈希分流；线上用户隐式反馈信号（点赞/重生成/采纳率）埋点；LLM-as-a-Judge 异步抽检队列与 ROI 周报自动生成。 | 实现 A/B 分流中间件与实验分析脚本，计算两组 Prompt 在采纳率与单客成本上的统计显著性。 | `AI PM` `AI QA` `AIOps` / 项目 #6 `EduForge` |
| **Day 61** | **项目 #6《EduForge-FDE 教育自适应辅导与批改平台》后端与路由落地** | 苏格拉底启发式教学（不直接给答案而是分步引导）；**衔接桥**：将模型智能路由、防抄作业护栏与学情知识图谱融合进前后端分离教育平台。 | `EduForge-FDE` 后端：题目拍照/文本解析、知识点掌握度动态追踪（IRT/BKT 简化模型）、启发式多轮对话路由（小模型引导+大模型批改复杂主观题）。 | 实现 `EduForge-FDE` 后端苏格拉底辅导引擎与动态模型路由器，通过防直接给答案护栏测试。 | `FDE` `AI PM` / **项目 #6 落地** |
| **Day 62** | **项目 #6 前端学生互动黑板 & 教师学情分析大盘联调** | 教育场景清晰排版、公式/代码渲染与薄弱点雷达；**衔接桥**：为学生提供分步提示卡片，为教研老师提供全班高频错因 AI 聚类报告。 | React+AntD 学生做题互动工作台（逐步提示卡/步骤批改标红）+ 教师端学情雷达与班级薄弱点聚合分析 + AIOps 校级 Token 成本限额大盘。 | 完成 `EduForge-FDE` 前后端联调，验证班级学情批量分析与日预算超限自动降级策略。 | `FDE` `AIOps` / **项目 #6 落地** |
| **Day 63** | **项目 #6 AIOps 压力混沌演练与阶段七综合复盘** | 混沌工程（Chaos Engineering）故障注入演练；**衔接桥**：在开学前模拟千人同时交卷+主模型宕机，验证系统在极端压力下的生存能力。 | 混沌故障注入（延迟飙升/Redis 抖动/上游 503）；应急降级演练 SOP；阶段七 AIOps 与安全治理考核交付。 | 完成高并发混沌演练并输出 `EduForge-FDE` AIOps 运维压测与安全审计报告。 | `AIOps` `AI QA` `AI PMO` / **项目 #6 交付** |

---

### 阶段八：FDE 综合驻场交付、信创私有化与高薪就业冲刺（Day 64 – Day 70）

| 天数 | 每日主题与核心目标 | 导引课 (09:00–10:30) 与衔接锚点 | 正课核心模块与技术栈 (10:40–16:30) | 讲师带练与代码交付 (16:30–18:00) | 岗位技能与行业项目 |
|---|---|---|---|---|---|
| **Day 64** | **信创私有化离线打包、国产芯片/OS 适配与容器安全基线** | 物理隔离内网（Air-Gapped）交付难点；**衔接桥**：国企央企机房一根网线都不能连外网，你的镜像、模型权重、依赖包和前端字体怎么一次性带进去？ | Docker 多阶段精简镜像构建；离线私有 Registry 导入导出；国产 OS（麒麟/统信）与异构算力推理适配清单；容器非 root 运行与镜像 CVE 漏洞扫描。 | 制作完整离线交付包脚本（打包前后端镜像+Python wheel+本地知识库快照），在断网环境下完成一键部署验证。 | `AIOps` `FDE` / 项目 #7 `GovBrain` |
| **Day 65** | **政企知识库超复杂权限体系：部门树、密级隔离与多租户架构** | 行级权限（RLS）与文档密级（公开/内部/秘密）红线；**衔接桥**：普通员工绝不能通过 RAG 检索出董事长办公会纪要！权限校验必须在检索前强过滤。 | RBAC+ABAC 混合权限模型；向量检索 Pre-Filter 安全注入架构；操作全留痕不可篡改审计日志；敏感词实时脱敏水印。 | 实现支持“组织树+密级标签”的严格权限过滤检索模块，编写越权查询测试集实现 100% 越权阻断。 | `FDE` `AI QA` / 项目 #7 `GovBrain` |
| **Day 66** | **项目 #7《GovBrain-FDE 政企办公与知识中枢》全栈核心实现** | 政企公文排版规范（红头格式/纪要/签报）与多系统审批流；**衔接桥**：集合 70 天所学（VibeCoding+RAG+Agent+OpenClaw+Harness+AIOps）打造终极旗舰平台。 | `GovBrain-FDE` 核心引擎：公文规范智能起草与格式校验、会议纪要多维拆解派单（对接 OpenClaw/OA 审批）、密级隔离知识中枢、全套审计与可观测大盘。 | 落地 `GovBrain-FDE` 前后端核心功能，联调公文智能校对（错别字/敏感政治表述/格式红线）与审批触发闭环。 | `FDE` `AI PM` / **项目 #7 落地** |
| **Day 67** | **项目 #7 全岗位大验收：AI PM/PMO/QA/AIOps 四维验收与客户培训** | 甲方终验签字画押的关键卡点；**衔接桥**：软件写完只算交付 60%，剩下 40% 是交接手册、甲方运维培训和终验签收单！ | 编写终验测试报告、甲方管理员培训 PPT 与应急故障处理树；AI PMO 复盘项目全周期偏差、变更单管理与回款里程碑闭环。 | 互为甲方与乙方进行模拟“政企客户机房终验答辩”，现场核验全部 5 大交付文档与系统 SLA。 | `FDE` `AI PM` `AI PMO` `AI QA` `AIOps` |
| **Day 68** | **FDE 复合人才简历精修、GitHub 作品集包装与 7 大项目亮点提炼** | 面试官 30 秒筛选简历的黄金视角；**衔接桥**：把 70 天的真实架构、量化指标（幻觉率降 X%、成本降 Y%）转化为极具说服力的 STAR 法则项目履历。 | FDE / 大模型应用开发 / AI PM / AI QA / LLMOps 分方向简历重构；7 大行业项目架构图与 Demo GIF 嵌入 GitHub Portfolio；避坑“调包侠”表述。 | 一对一打磨个人简历与 GitHub 主页 README，确保每个项目都有可量化指标与在线可交互演示录屏。 | 全岗位就业冲刺 |
| **Day 69** | **高频大厂深度技术面试突击：架构设计、手撕代码与疑难排障** | 面试压轴追问（“如果 RAG 召回率上不去怎么办？”）；**衔接桥**：用 70 天亲手踩过的坑与真实代码实战经验，碾压纯背八股文的候选人。 | 白板系统设计题（设计日均千万调用的企业 Agent 网关）；手撕 Hybrid RRF/ReAct/Attention 代码；微调/OOM/幻觉/注入等 30 道高频深度连环问。 | 分组开展 1v1 高压技术模拟面试与白板架构演练，讲师逐一给出诊断评分与改进清单。 | 全岗位就业冲刺 |
| **Day 70** | **终极毕业大典：七大行业平台综合路演、高管模拟提案与职业规划** | 从技术执行者到 FDE 业务方案合伙人的思维跃迁；**衔接桥**：带着 7 套企业级源码、70 份精品资料与硬核工程实力迈向职场！ | 分组向“模拟客户 CTO/业务 VP”进行 15 分钟商业+技术综合提案路演；颁发毕业认证与优秀 FDE 方案评选；未来 1 年技术演进跟踪路线图。 | 完成个人最高光行业平台的现场 Live Demo 路演答辩，70 天课程圆满收官！ | 全部能力总验收 |
