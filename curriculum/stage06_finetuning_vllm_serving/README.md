# Stage 06 · 大模型微调实战与高性能私有化推理部署（Day 47 – Day 56 · 80 课时）

## 阶段目标
系统掌握企业私有化模型微调全链路（什么时候该微调、数据合成去重、LoRA/QLoRA、DPO/GRPO 偏好与推理对齐、LLaMA-Factory & Unsloth、vLLM/SGLang 前缀缓存部署及防遗忘评测），落地 **项目 #4《智能制造与工业设备运维平台 `IndusOps-FDE`》**。

## 前置依赖
- 完成 Stage 01–05：具备完整应用工程与 AI QA 自动化对比评测能力。

## 每日课节与实验清单
| 天数 | 主题 | 导引课聚焦 | 正课与实验核心 | 交付物 |
|---|---|---|---|---|
| Day 47 | SFT vs RAG 决策树与训练显存公式 | 刷题内化规律 vs 开卷查书 | Chinchilla 缩放与显存账本 CLI（精确核算 7B–72B BF16/QLoRA 显存） | `vram_estimator.py` |
| Day 48 | 微调数据工程：合成、MinHash 去重与清洗 | 20% 干净数据胜过 80% 算力 | 工业故障日志清洗、ShareGPT 格式转换与拒绝采样过滤流水线 | `sft_data_pipeline.py` |
| Day 49 | LoRA / QLoRA 原理与 LLaMA-Factory 实战 | 低秩分解 $W_0 + B \cdot A$ 直觉 | NF4 双重量化 + YAML 驱动 LLaMA-Factory QLoRA 训练与过拟合监控 | `llamafactory_cfg/` |
| Day 50 | Unsloth 极速微调与多 Adapter 热合并 | Triton 算子融合提速原理 | 单卡省显存微调脚本 + GGUF/Safetensors 导出与 LoRA 热切换 | `unsloth_train.py` |
| Day 51 | 偏好与推理对齐：DPO、ORPO 与 GRPO | 教它做题 vs 教它严谨推理 | 构建 Chosen/Rejected 偏好对与 GRPO 可验证规则奖励函数 | `grpo_reward_eval.py` |
| Day 52 | vLLM (PagedAttention) & SGLang (RadixAttention) | 操作系统虚拟内存分页类比 KV Cache | 连续批处理、前缀树共享加速 5 倍与多 LoRA 动态路由压测 | `serving_configs/` |
| Day 53 | 微调前后防遗忘测试与吞吐基准压测 | 跷翘板效应（专业增强/通用退化） | MMLU/IFEval 防遗忘抽检 + Base vs SFT vs DPO 多维对比雷达 | `finetune_bench.py` |
| Day 54 | 项目 #4 `IndusOps-FDE` 后端诊断引擎 | PLC 时序异常与设备故障码关联 | 时序告警触发微调诊断引擎 + 维修手册 RAG + MES 工单对接 | `indusops_backend/` |
| Day 55 | 项目 #4 车间大屏与维修反馈数据飞轮 | 高对比工业 UI 与一线飞轮 | 设备健康矩阵 + 波形图 + 老师傅纠偏自动沉淀为下轮 DPO 样本 | `indusops_frontend/` |
| Day 56 | 项目 #4 飞轮闭环验收与阶段六结业答辩 | 数据飞轮持续进化壁垒 | 边缘计算盒子私有部署方案与 `IndusOps-FDE` 全套交付物归档 | `IndusOps-FDE` 交付包 |
