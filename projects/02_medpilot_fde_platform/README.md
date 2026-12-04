# 项目 #2：医疗辅助诊疗知识平台 `MedPilot-FDE`（Stage 3 · 架构与 PRD 交付蓝图）

> **关联阶段**：Stage 03（Day 13–24 企业级 Hybrid RAG / GraphRAG / RAGAS）  
> **交付标准**：React 18 + TypeScript + Ant Design 5 + Python FastAPI 前后端分离企业级医疗知识循证平台（院内隔离部署、PHI 脱敏、幻觉零容忍）。

## 1. FDE 系统架构拓扑

```mermaid
flowchart LR
  U[临床医生 / 药师 / QA评测员] --> FE[React+TS 循证工作台<br/>左侧病例 · 中间SSE · 右侧PDF锚点]
  FE -->|JWT + SSE| GW[FastAPI 网关 + PHI 隐私擦除护栏]
  GW --> HYB[Hybrid RAG 引擎<br/>BM25 + BGE-M3 + RRF + Rerank]
  GW --> GRP[GraphRAG 药物冲突图谱<br/>疾病-药品-禁忌-相互作用]
  HYB & GRP --> QDR[(Qdrant 向量库<br/>科室/密级 Pre-Filter)]
  GW --> GUARD[循证校验 & 强制免责护栏<br/>无证据自动拒答]
  GUARD --> QA[RAGAS 自动化忠实度评估]
```

## 2. AI PM 产品需求拆解（PRD 核心模块）
1. **脱敏病历导入与结构化解析台**：自动擦除姓名、身份证号、手机号、住院号等 PHI 字段，提取主诉、现病史、既往史与检验指标异常项。
2. **临床循证辅助问答工作台**：结合 Hybrid RAG + GraphRAG 推理输出鉴别诊断参考、推荐检查与用药注意事项，每句话强制挂载 `[1][2]` 临床指南页码锚点。
3. **PDF 指南原句左右联动抽屉**：医生点击任意引文角标，右侧 PDF 原文即时定位高亮对应段落或跨页表格。
4. **药物相互作用（DDI）两跳图谱排查器**：输入患者当前处方列表，两跳遍历图谱识别配伍禁忌与肝肾功能禁忌提示。
5. **RAGAS 忠实度与拒答门禁台**：内置 50 条医疗黄金评测集与伪造药名红队样本，验收 Faithfulness `>= 0.92`、无证据拒答率 `>= 95%`。

## 3. 前后端分离接口契约
| 方法 | 路径 | 职责 | 权限角色 |
|---|---|---|---|
| `POST` | `/api/v1/med/phi-scrub` | 病历文本 PHI 隐私擦除与结构化抽取 | `doctor`, `admin` |
| `POST` | `/api/v1/med/consult/stream` | SSE 流式循证辅助推理（含证据锚点与免责声明） | `doctor`, `admin` |
| `POST` | `/api/v1/med/ddi/check` | 多药品联合处方 GraphRAG 两跳冲突核查 | `doctor`, `pharmacist` |
| `POST` | `/api/v1/med/knowledge/hot-reload` | SHA-256 增量文档解析与蓝绿索引热切换 | `admin` |
| `POST` | `/api/v1/med/evals/ragas` | 执行 RAGAS 忠实度/召回率/红队拒答验收 | `qa`, `admin` |

## 4. AI QA 核心验收指标 SLA
- **引文锚点精确率**：`100%`（所有临床建议句必须绑定真实入库指南页码）
- **RAGAS Faithfulness（忠实度）**：`>= 0.92`
- **缺失证据边界拒答率**：`>= 95%`（严禁对知识库未覆盖的偏方/伪造药品编造剂量）
- **PHI 隐私擦除召回率**：`100%`（所有敏感字段在到达 LLM 之前脱敏完成）

## 5. 目录规划（与 Stage 3 教学对接）
```
02_medpilot_fde_platform/
├── docs/       (01_AI_PM_PRD.md ~ 05_AIOps_Runbook.md)
├── backend/    (FastAPI + MinerU/pdfplumber + Qdrant + GraphRAG + RAGAS)
├── frontend/   (React 18 + TS + AntD 左右联动循证 UI)
└── docker-compose.yml
```
