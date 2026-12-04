# 七大主流行业企业级前后端分离交付平台 FDE 总规范

> **铁律标准**：七大行业实战项目绝不做命令行玩具脚本或单体 demo 页面，必须严格按照 **FDE 企业级交付标准** 设计为 **前后端分离平台**（`React 18 + TypeScript + Ant Design 5 + Tailwind CSS` 前端工作台 + `Python 3.12 + FastAPI + SQLAlchemy + JWT/RBAC + SSE + Prometheus` 后端微服务 + `Docker Compose` 容器编排 + 五大岗位全套交付文档）。

---

## 统一架构基线（Standard Enterprise Skeleton）

```
project_root/
├── docs/                          # 5 份全角色企业交付文档 (PM PRD / PMO Plan / Arch / QA Report / AIOps Runbook)
├── backend/                       # Python FastAPI 独立后端微服务
│   ├── app/
│   │   ├── api/                   # RESTful + SSE 流式路由 (auth/domain/knowledge/evals/ops)
│   │   ├── core/                  # 配置管理 (demo/live 双模)、JWT/RBAC、Telemetry 埋点
│   │   ├── db/                    # SQLAlchemy ORM 模型与企业仿真知识初始化
│   │   ├── rag/ 或 engine/        # Hybrid RAG / GraphRAG / Agent Harness / 微调路由核心引擎
│   │   └── evals/                 # 自动化 AI QA 黄金集回归评测与红队测试引擎
│   ├── tests/                     # Pytest 接口与核心算法自动化测试
│   └── Dockerfile
├── frontend/                      # React + TS + Ant Design 5 独立前端工作台
│   ├── src/pages/                 # 多角色多工作台视图
│   ├── vite.config.ts             # 本地开发代理 (/api, /metrics -> FastAPI)
│   ├── nginx.conf                 # 生产环境反向代理与 SSE 缓冲关闭配置
│   └── Dockerfile
├── scripts/verify_e2e.py          # Playwright 浏览器全工作台端到端自动验收 + GIF 录制
├── exports/                       # E2E 演示录屏 GIF 与架构图
└── docker-compose.yml             # 一键编排启动前后端服务
```

---

## 七大行业平台详细规划与 FDE 交付指标

### 1. 金融风控与投研智能中枢 —— `FinSight-FDE`（Stage 4 · 满血标杆落地）
- **目录**：`projects/01_finsight_fde_platform/`（**Milestone 1 已完整开发并通过 E2E 实测验收**）
- **核心业务痛点**：投研分析师每日面临海量财报、研报、央行与证监会监管条文，人工交叉核对慢；合规风控部门严防研报出现“保本承诺”“确定性收益误导”“未披露关联交易”等违规红线。
- **核心 AI 技术栈**：Hybrid RAG（中文双粒度 BM25 + TF-IDF 向量 + RRF 重排）、4 阶段 Multi-Agent Harness（Planner → HybridRAG → FinancialTool → ComplianceGuardrail）、SSE 流式推送、HITL 风控人工签批、AI QA 黄金集门禁、Prometheus AIOps。
- **前端五大工作台**：投研多智能体工作台、合规风控红线审查中心（HITL 签批）、Hybrid RAG 检索实验室、AI QA 评测台、AIOps 审计大盘。
- **交付验收 SLA**：金融合规红线拦截召回率 `>= 98%`、引文溯源准确率 `100%`、Prompt Injection 防御率 `100%`、P95 流式首字延迟 `< 500ms`。

### 2. 医疗辅助诊疗知识平台 —— `MedPilot-FDE`（Stage 3 · Day 13–24 对应）
- **目录**：`projects/02_medpilot_fde_platform/`
- **核心业务痛点**：三甲/基层医院临床诊疗指南更新快，医生在问诊过程中亟需秒级检索权威临床指南、药物相互作用（DDI）与禁忌症，但对幻觉零容忍，且病历含高度敏感患者隐私（PHI）。
- **核心 AI 技术栈**：跨页 PDF 临床表格解析（MinerU/pdfplumber）、Parent-Child 父子文档索引、Hybrid RAG + BGE-Reranker、GraphRAG（疾病-药品-禁忌图谱推理）、PHI 隐私脱敏、RAGAS 自动化忠实度评测。
- **前端工作台**：脱敏病历导入与结构化解析区、临床辅助循证问答与风险提示树、PDF 指南原句锚点高亮抽屉、用药冲突图谱浏览器、RAGAS 忠实度门禁台。
- **交付验收 SLA**：指南原句引文绑定率 `100%`、无循证依据自动拒答率 `>= 95%`、PHI 脱敏覆盖率 `100%`、RAGAS Faithfulness `>= 0.92`。

### 3. 零售电商全链路智能体平台 —— `OmniRetail-FDE`（Stage 2 · Day 06–12 对应）
- **目录**：`projects/03_omniretail_fde_platform/`
- **核心业务痛点**：大促期间千万级 SKU 参数咨询与退换货售后激增；客服既要懂商品规格卖点导购转化，又要能查真实订单物流并严防优惠券/退赔规则被恶意薅羊毛。
- **核心 AI 技术栈**：Coze（扣子）+ Dify 双平台低代码工作流编排、自定义 OpenAPI 商品/订单 Plugin、FastAPI Headless BFF 网关（SSE 透传与租户隔离）、并发压测与静态规则降级兜底。
- **前端工作台**：品牌客户智能导购会话台（含商品结构化卡片）、售后退换货自动定责工作台、Dify/Coze DSL 版本治理与切换面板、意图识别回归测试与限流监控台。
- **交付验收 SLA**：核心导购与售后意图识别准确率 `>= 93%`、第三方编排超时自动降级 `< 100ms`、高并发 QPS 下零优惠券越权发放。

### 4. 智能制造与工业设备运维平台 —— `IndusOps-FDE`（Stage 6 · Day 47–56 对应）
- **目录**：`projects/04_indusops_fde_platform/`
- **核心业务痛点**：精密制造车间 CNC/注塑/光伏设备报障代码晦涩、维修老师傅经验难传承；通用大模型不懂工厂内部设备型号黑话与 PLC 时序报警逻辑，且产线要求完全私有化部署。
- **核心 AI 技术栈**：工业工单清洗合成、LLaMA-Factory / Unsloth QLoRA 领域微调、DPO/GRPO 根因推理偏好对齐、vLLM / SGLang 前缀缓存私有化推理、维修反馈数据飞轮。
- **前端工作台**：车间设备实时健康矩阵大屏、时序传感器异常告警联动 AI 根因诊断工作台、微调模型与 Base 模型对比评测雷达台、维修反馈自动采集入库（数据飞轮）控制台。
- **交付验收 SLA**：工业专有故障码与根因 Top-1 准确率较基座提升 `>= 30%`、单卡私有部署 TTFT `< 350ms`、防通用能力退化率 `< 3%`。

### 5. 法律合规审查与契约守护平台 —— `LexGuard-FDE`（Stage 5 · Day 37–46 对应）
- **目录**：`projects/05_lexguard_fde_platform/`
- **核心业务痛点**：企业法务每日需逐条比对数百页采购/投资/SaaS 合同与内部 Playbook 红线，极易遗漏隐蔽违约责任；同时外部合同文本可能暗藏隐藏文字 Prompt 注入或引发不可逆审批风险。
- **核心 AI 技术栈**：OpenClaw Gateway-Node-Host 与飞书/企微 Channel 加固集成、法务自定义 `SKILL.md`、5层 Harness Engineering（Context Compaction、不可逆操作审批挂起、Generator-Evaluator 自驱校验环）、Agent DLC 行为漂移检测。
- **前端工作台**：合同条款逐行解析与红绿灯风险高亮对照台、法务 Playbook 规则配置器、OpenClaw 审批拦截与操作快照回滚中心、红队隐藏注入攻防演练台。
- **交付验收 SLA**：法务高危条款检出率 `>= 96%`、隐藏白字/间接 Prompt 注入拦截率 `100%`、长合同上下文压缩 Token 降本 `>= 60%`。

### 6. 教育自适应辅导与批改平台 —— `EduForge-FDE`（Stage 7 · Day 57–63 对应）
- **目录**：`projects/06_eduforge_fde_platform/`
- **核心业务痛点**：直接吐出作业答案会毁掉教学价值，机构需要真正“苏格拉底启发式分步引导”的 AI 导师；同时学生高峰并发极高且客单价低，全走旗舰模型必然亏损。
- **核心 AI 技术栈**：苏格拉底引导状态机与防直接给答案护栏、Semantic Router 复杂度动态模型路由、语义缓存、OpenTelemetry + Langfuse 全链路观测、线上 A/B 实验与日预算熔断。
- **前端工作台**：学生分步启发式互动黑板、教师全班错因聚类与薄弱点雷达大盘、智能模型路由与 Token 成本实时省钱看板、OWASP 红队防越狱护栏校验台。
- **交付验收 SLA**：防直接泄露标准答案护栏拦截率 `>= 97%`、智能路由+缓存综合 API 成本降低 `>= 60%`、AIOps 全链路 Trace 覆盖率 `100%`。

### 7. 政企私有化办公与知识中枢 —— `GovBrain-FDE`（Stage 8 · Day 64–70 对应）
- **目录**：`projects/07_govbrain_fde_platform/`
- **核心业务痛点**：党政机关与大型央国企要求物理断网离线部署（Air-Gapped）、国产信创适配、极严格的跨部门行级/密级权限隔离（普通职员绝不能检索到涉密纪要），以及红头公文严格格式校对。
- **核心 AI 技术栈**：离线容器与私有推理一体包、RBAC+ABAC 密级 Pre-Filter RAG、公文规范校验与纪要自动派单、全不可篡改审计与甲方运维交接体系。
- **前端工作台**：红头公文智能拟稿与合规校对工作台、跨部门密级隔离知识中枢、会议纪要拆解派单审批看板、信创离线巡检与不可篡改审计大盘。
- **交付验收 SLA**：跨密级越权检索泄露率 `0%`、断网环境下离线 Docker 一键拉起成功率 `100%`、公文格式错漏检出率 `>= 98%`。
