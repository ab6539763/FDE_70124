# 项目 #7：政企私有化办公与知识中枢 `GovBrain-FDE`（Stage 8 · 架构与 PRD 交付蓝图）

> **关联阶段**：Stage 08（Day 64–70 信创离线打包、RBAC+ABAC 密级隔离、全周期驻场交付与终验）  
> **交付标准**：React 18 + TypeScript + Ant Design 5 + Python FastAPI + 离线容器私有模型前后端分离政企旗帜平台。

## 1. FDE 系统架构拓扑

```mermaid
flowchart LR
  STAFF[机关干部 / 处室主管 / 保密审计员] --> FE[React+TS 政企公文与知识工作台<br/>实时用户水印 · 密级标识]
  FE -->|内网 TLS + 国密合规| GW[FastAPI 政企统一网关]
  GW --> ABAC[RBAC + ABAC 行级权限引擎<br/>部门树 + 密级 Pre-Filter]
  ABAC --> RAG[本地离线私有向量库 & 公文模板库]
  GW --> LLM[内网信创私有推理节点<br/>Air-Gapped 0外网]
  GW --> IMM[不可篡改操作审计 & 敏感表述校对]
```

## 2. AI PM 产品需求拆解（PRD 核心模块）
1. **红头公文规范智能起草与一键校对**：内置党政机关公文格式标准（请示/批复/纪要/函），自动核查文号、主送机关、政治敏感表述、错别字与排版规范并给出修订批注。
2. **密级与部门树强隔离知识中枢**：所有文档标注“公开 / 内部 / 秘密”三级标签与所属处室，RAG 在向量相似度计算**之前**强行执行 SQL/Qdrant Metadata Pre-Filter，杜绝任何跨密级信息溢出。
3. **会议纪要自动拆解派单审批看板**：从长会议录音转写文本中精准抽取“议定事项、牵头处室、配合单位、截止日期”，生成结构化任务单经审批流下发督办。
4. **物理断网（Air-Gapped）运维巡检与审计中心**：内置离线健康自检、不可篡改审计日志导出（记录查询人、命中密级文档ID、响应哈希）与一键归档交付功能。

## 3. 前后端分离接口契约
| 方法 | 路径 | 职责 | 权限角色 |
|---|---|---|---|
| `POST` | `/api/v1/gov/doc/proofread` | 公文政治敏感表述、错别字与红头格式规范校对 | `drafter`, `director` |
| `POST` | `/api/v1/gov/knowledge/secure-query` | 强制注入 ABAC 部门树与密级标签过滤的安全问答 | `all_verified_staff` |
| `POST` | `/api/v1/gov/minutes/dispatch` | 会议纪要任务拆解与待办督办审批单生成 | `secretary`, `director` |
| `GET` | `/api/v1/gov/audit/immutable-logs` | 查阅不可篡改全链路合规审计流水与越权拦截记录 | `security_auditor` |

## 4. AI QA & 信创安全核心验收指标 SLA
- **跨密级/跨部门越权检索泄露率**：`0%`（百次越权红队注入全部拦截）
- **物理断网环境一键部署拉起成功率**：`100%`（零公网 CDN / 零外网 API 依赖）
- **公文规范与错敏表述检出率**：`>= 98%`

## 5. 目录规划（与 Stage 8 教学对接）
```
07_govbrain_fde_platform/
├── docs/              (PRD / 甲方终验签收清单 / 离线架构书 / 越权QA报告 / 运维交接手册)
├── airgap_deploy/     (Docker 离线镜像导出导入脚本 & 信创OS适配清单)
├── backend/           (FastAPI + ABAC Pre-Filter RAG + 公文校对器 + 不可篡改审计)
├── frontend/          (React+TS 公文校对台 & 密级知识中枢 & 审计大盘)
└── docker-compose.yml
```
