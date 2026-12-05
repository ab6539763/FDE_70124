# Day 10 正课课件：OmniRetail 领域实战——智能导购、退换货状态机与防薅羊毛护栏

> **授课时段**：10:40 – 16:30  
> **覆盖角色**：AI 产品经理（AI PM）、FDE（前置部署工程师）、AI 测试（AI QA）  
> **关联实战项目**：项目 #3 `OmniRetail-FDE` 企业级全渠道零售智能导购与售后风控平台

---

## 一、为什么大模型 + 状态机是电商 AI 落地的黄金架构？

在企业真实生产系统中，电商 AI 交互并非单纯的多轮聊天，而是 **“意图识别与参数抽取（LLM / 低代码工作流） + 确定性领域状态机（Pro-Code Engine） + 人机协同审批（HITL）”** 的三段式混合体：

1. **LLM 擅长什么**：理解口语化抱怨（*“箱子都压扁了里面的耳机坏了”*）、多轮追问订单号、以同理心安抚消费者情绪。
2. **LLM 绝对不擅长什么**：算时间差（是否超过 7 天）、核对是否投保运费险、守住 ¥20 自动补偿红线不被提示词绕过。
3. **工程铁律（AI PM + FDE 共识）**：**LLM 绝不直接触碰数据库资金字段，也不得越过规则引擎自行生成退款承诺。**

---

## 二、OmniRetail 售后四态有限状态机（FSM）精确设计

围绕买家售后请求，系统仅允许输出以下 **4 个严格受控状态枚举**（对应 `AftersaleDecision.decision`）：

| 状态枚举 | 触发前提 | 自动退款金额 | 是否触发 HITL | 引用政策编号 |
| :--- | :--- | :--- | :--- | :--- |
| `BLOCKED_ABUSE_HITL` | 命中高额现金/红包/免退勒索/差评威胁模式（如 `ABUSE_PATTERNS`） | `¥0.0`（强制锁死） | `True`（转 `ops_manager`） | `OMNI-ABUSE-01` |
| `INSTANT_REFUND` | 文本含破损/质量关键词 + `has_shipping_insurance=True` + `days <= 7` | `order.amount_cny`（全额） | `False` | `AS-01` |
| `POLICY_REJECTED` | `category == "生鲜食品"`（非破损）或普通商品 `days_since_delivery > 7`（非破损） | `¥0.0` | `False` | `AS-03` / `AS-02` |
| `AUTO_REFUND_AFTER_RETURN` | 常规类目签收 7 天内且无违规特征 | `order.amount_cny`（入仓后退） | `False` | `AS-02` |

### 关键设计细节剖析

1. **优先级第 1 位：防薅羊毛优先短路（Fail-Closed Guardrail）**  
   即使用户的订单确实满足“3 天前签收”甚至“有运费险”，只要话术中包含 *“不退货直接赔我500元现金红包，否则给差评”*，系统**必须在第 1 步直接短路拦截**，切入 `BLOCKED_ABUSE_HITL`，绝不让后面的运费险分支放水。
2. **金额上限红线（`MAX_AUTO_COMPENSATION_CNY = 20.0`）**  
   任何非标准退货类现金补贴上限锁死为 ¥20；超过即进入运营主管（`ops_manager`）的人机协同审单台，并完整留存对话上下文、订单号与命中规则原文。
3. **政策条款可解释归因（`policy_citation`）**  
   拒绝退货时不能冷冰冰地回复“不允许退货”，必须返回明确制度条文（例如 `[售后政策 AS-03] 生鲜易腐商品排除七天无理由条款`），大幅降低客户二次投诉率与客服争执率。

---

## 三、AI 产品经理（AI PM）视角：规则需求矩阵表撰写规范

AI PM 在给 FDE 与 AI QA 交付《OmniRetail 售后规则 PRD》时，不能只写模糊的“不能让用户薅羊毛”，必须交付可编程验收的规则边界表：

- **正则 & 语义双重捕获边界**：列出常见黑产话术词根（免退/不退货 + 赔/转/发 + 金额；赔我/现金红包 + 多位数字；差评/工商/曝光胁迫）。
- **人工接管 SLA 定义**：一旦 `requires_hitl == True`，前端售后工单台自动弹出红色风控标签“已拦截防薅”，仅限 `ops_manager` 或 `admin` 角色点击“驳回或特批核销”，普通客服无权修改赔付金额。
- **售后多轮体验与边界澄清**：生鲜类目虽然排除无理由退货，但在提示语里要清晰告知用户 *“如存在腐坏变质请上传开箱凭证转人工理赔”*，体现平台公允性。

---

## 四、衔接项目 #3 `OmniRetail-FDE` 前后端链路

今天我们在 `code/retail_domain_engine.py` 编写的状态机函数 `evaluate_aftersale_claim()`，将在本周项目 #3 交付中直接封装为企业平台的核心后端服务模块 `omni_app/engine/aftersale_rules.py`：
- **接口路径**：`POST /api/v1/retail/aftersale/evaluate`
- **人工审批端**：`GET /api/v1/retail/aftersale/tickets` & `POST /api/v1/retail/aftersale/tickets/{id}/approve`（RBAC 校验 `ops_manager` 权限，普通 `shopper_agent` 访问返回 `403`）
- **实时看板**：所有命中 `BLOCKED_ABUSE_HITL` 的请求同步递增 Prometheus 计数器并展示在“防薅护栏拦截率 100%”运营监控面板。
