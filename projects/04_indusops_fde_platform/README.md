# 项目 #4：智能制造与工业设备运维平台 `IndusOps-FDE`（Stage 6 · 架构与 PRD 交付蓝图）

> **关联阶段**：Stage 06（Day 47–56 SFT/LoRA/QLoRA/DPO/GRPO 微调 + vLLM/SGLang 私有化推理）  
> **交付标准**：React 18 + TypeScript + Ant Design 5 + Python FastAPI + vLLM/SGLang 私有化推理网关前后端分离工业运维平台。

## 1. FDE 系统架构拓扑

```mermaid
flowchart LR
  PLC[车间 CNC/PLC 时序传感器流] --> API[FastAPI 工业运维网关]
  ENG[维修工程师 / 车间班组长] --> FE[React+TS 车间监控 & 维修诊断工作台]
  FE --> API
  API --> VLLM[vLLM / SGLang 私有推理集群<br/>Base模型 + 工业QLoRA/DPO Adapter]
  API --> RAG[设备维修手册 & 备件库 RAG]
  FE -->|现场维修纠偏反馈| FW[数据飞轮存储<br/>Chosen/Rejected 偏好自动入库]
  FW -->|定时增量微调| LF[LLaMA-Factory / Unsloth 离线训练管道]
```

## 2. AI PM 产品需求拆解（PRD 核心模块）
1. **车间设备健康实时矩阵大屏**：按产线展示设备运行状态、主轴温度/振动频率/电流时序波形与异常告警灯。
2. **微调模型联动根因诊断工作台**：点击告警设备自动拉取最近 10 分钟传感器快照与报障码，由私有化微调模型结合设备手册给出 Top-3 根因概率、停机风险等级与 3 步标准排障 SOP。
3. **Base vs SFT vs DPO 对比评测雷达台**：可视化展示微调前后在工业黑话理解、JSON 工单生成准确率及 MMLU 通用防遗忘指标的对比提升。
4. **现场维修数据飞轮控制台**：一线老师傅对 AI 诊断点击“采纳”或提交“真实故障纠正”，系统自动构造 ShareGPT / DPO 偏好样本供下周增量微调。

## 3. 前后端分离接口契约
| 方法 | 路径 | 职责 | 权限角色 |
|---|---|---|---|
| `GET` | `/api/v1/indus/devices/telemetry` | 获取产线设备实时状态与时序异常告警 | `engineer`, `admin` |
| `POST` | `/api/v1/indus/diagnose/stream` | SSE 调度微调推理集群执行根因诊断与备件推荐 | `engineer`, `admin` |
| `POST` | `/api/v1/indus/flywheel/feedback` | 提交现场维修真实根因纠偏并导出 DPO 训练集 | `engineer`, `pm` |
| `POST` | `/api/v1/indus/evals/model-compare` | 对比 Base / SFT / DPO 模型专业准确率与吞吐 TTFT | `qa`, `aiops` |

## 4. AI QA & AIOps 核心验收指标 SLA
- **工业故障码与根因 Top-1 准确率**：较未微调基座模型提升 `>= 30%`（绝对值 `>= 88%`）
- **通用能力防遗忘退化率**：`< 3%`
- **单卡 24G/48G 边缘机房部署首字延迟 (TTFT)**：`< 350ms`

## 5. 目录规划（与 Stage 6 教学对接）
```
04_indusops_fde_platform/
├── docs/             (PRD / 边缘部署方案 / 架构 / 微调对比报告 / AIOps压测手册)
├── training_jobs/    (LLaMA-Factory YAML / Unsloth QLoRA / GRPO 奖励函数)
├── backend/          (FastAPI + vLLM客户端 + 时序告警模拟器 + 数据飞轮)
├── frontend/         (React+TS 设备矩阵大屏 & 诊断打卡台)
└── docker-compose.yml
```
