# Day 12 正课课件：Stage 02 复盘与“低代码向 Pro-Code 平滑迁移”架构实战

> **授课时段**：10:40 – 16:30  
> **覆盖角色**：FDE（前置部署工程师）、AI PMO（AI 项目经理）、AI 产品经理（AI PM）  
> **阶段收官**：正式交付项目 #3《全渠道零售导购与售后风控智能平台 `OmniRetail-FDE`》

---

## 一、从盲目排斥到科学量化：五维技术债评估模型（`migration_assessor.py`）

为了告别技术架构会上的“我觉得 Dify 不行 / 我觉得写代码太慢”主观吵架，FDE 必须用量化评分模型评估工作流 `WorkflowProfile`：

| 评估维度 | 评分权重 | 核心量化标准 | 对应迁移动作 |
| :--- | :---: | :--- | :--- |
| **编排复杂度 (`node_count`)** | `+25 / +10` | `> 12` 节点蜘蛛网加 25 分；`> 6` 加 10 分 | 拆出复杂分支进入 Python 领域状态机 |
| **并发吞吐 (`avg_qps_peak`)** | `+25 / +10` | `>= 20 QPS` 加 25 分；`>= 5 QPS` 加 10 分 | 拆出转发损耗进入 FastAPI `async` 连接池 |
| **状态循环 (`has_cyclic_loops`)** | `+20` | 存在反复校验、工具重查与自我修正回环 | 采用 LangGraph `StateGraph` 原生支持有向有环图 |
| **权限与事务 (`needs_strict_rbac_and_tx`)** | `+20` | 强依赖企业内部数据库事务锁或细粒度 RBAC | 资金、风控、审批核心逻辑下沉本地可控微服务 |
| **极限延迟 SLA (`target_p95_ms`)** | `+10` | 严格要求 `<= 250 ms`（大促/高频即时反馈） | 热路径使用 BFF 直连与静态兜底规避多跳损耗 |

### 三档决策判定阈值（`debt_score` 0–100）
- **`0 – 34` 分 → `KEEP_LOWCODE`**：坚决不折腾代码化！留在 Coze/Dify 用几分钟迭代 Prompt 是最高 ROI。
- **`35 – 64` 分 → `HYBRID_BFF_EXTRACT`（推荐黄金过度态）**：采用我们在 Day 09–11 构建的 **`OmniRetail-FDE` 混合架构**——让 FastAPI BFF 扛下鉴权、防薅、SKU 拼盘、限流和降级；仅让 Dify 担当下游无头语义节点。
- **`65 – 100` 分 → `MIGRATE_TO_PROCODE`**：明确触及低代码吞吐、状态循环与财务可控极限，启动 **绞杀者模式（Strangler Fig Pattern）** 分五阶段稳步迁出。

---

## 二、绞杀者模式（Strangler Fig）：零停机迁出核心节点实战步奏

绝对不要搞“停掉 Dify 一夜重写出新系统”的 Big-Bang 冒险重写！因为我们已经在 Day 09 建好了 **FastAPI Headless BFF 网关**，迁移对前端 React 商城是 **100% 透明零感知**的：

1. **Step 1（网关前置固定）**：React 商城永远只调企业内部 `/api/v1/retail/chat/stream`，永远不直接连 Dify。
2. **Step 2（逻辑抽离试跑）**：把最耗钱、最脆弱的节点（比如退款金额判定、多轮参数抽取）写成 `aftersale_rules.py` 与 Stage 04 要学的 LangGraph 原生代码模块。
3. **Step 3（Shadow Traffic 影子流量比对）**：同一个用户请求同时过 Dify 旧路与 Pro-Code 新路，AI QA 对比双方结果差异（`>=99%` 一致且延迟暴降 70%）。
4. **Step 4（灰度切换开关）**：按租户 ID 从 5% → 50% → 100% 把 BFF 内部路由指针从 HTTP 调 Dify 切成进程内直接调用 Pro-Code Python 协程函数。
5. **Step 5（下线冗余节点与成本结算）**：低代码平台仅保留给运营人员做营销文案快速实验，核心主链路平台授权费用直降 ~42%，P95 延迟从 ~700ms 降至 ~180ms 级别。

---

## 三、AI PMO 与项目复盘：Stage 02（7 天）全景串联

回顾我们在 **Stage 02（Day 06 – Day 12 · 56 课时）** 亲手搭建并验证的企业工程积木：
1. **Day 06**：Coze / Dify 技术选型雷达与统一 Python 客户端适配；
2. **Day 07**：Coze 自定义 FastAPI OpenAPI Plugin 挂载与多轮缺失槽位追问；
3. **Day 08**：Dify `omni_aftersale.yml` 导出、GitOps DSL Linter 与明文密钥门禁阻断；
4. **Day 09**：Headless BFF 网关落地，React 商城 SSE 混合推送 `product_card` 彻底消灭价格幻觉；
5. **Day 10**：OmniRetail 电商售后四态状态机与 ¥20 防薅红线 HITL 人机协同审批；
6. **Day 11**：TokenBucket 限流、`<100ms` 静态降级兜底与 10 题电商黄金集 AI QA 自动打分；
7. **Day 12**：低代码向 Pro-Code 迁移评估 & **端到端交付企业级双端分离平台《项目 #3 OmniRetail-FDE》**！

> **无缝衔接 Stage 03 预告（Day 13 起）**：在《OmniRetail-FDE》中面对几十万字《退换货大法与黑卡会员条例》时，Coze/Dify 内置默认分段切分召回常常不够精准！明天进入 **Stage 03 企业级 RAG 高级检索架构（Day 13 – Day 22）**，用 BM25 + 向量混合检索、Cross-Encoder 重排、GraphRAG 与 RAGAS 实战搭建项目 #4！
