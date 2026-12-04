# Stage 03 · 企业级 Hybrid RAG、多模态解析与 RAGAS 评测（Day 13 – Day 24 · 96 课时）

## 阶段目标
彻底攻克企业知识库落地最难的“表格乱码、切分断上下文、词法漏召回、多跳推理弱、幻觉不可控”五大顽疾，落地 **项目 #2《医疗辅助诊疗知识平台 `MedPilot-FDE`》**。

## 前置依赖
- 完成 Stage 01–02：具备 FastAPI + React 前后端联调与 AI QA 黄金评测集思维。

## 每日课节与实验清单
| 天数 | 主题 | 导引课聚焦 | 正课与实验核心 | 交付物 |
|---|---|---|---|---|
| Day 13 | PDF/表格/OCR 精细解析 | 向量空间距离与 PDF 流结构 | PyMuPDF/pdfplumber 还原跨页临床指南表格与页码元数据 | `pdf_table_parser.py` |
| Day 14 | 科学 Chunking 与父子文档检索 | 信息密度与上下文完整性权衡 | Small-to-Big 父子索引 + Contextual Retrieval 上下文前缀增强 | `parent_child_chunker.py` |
| Day 15 | 中文 Embedding 与 Qdrant/Milvus | HNSW 图算法直观原理 | BGE-M3 选型与带科室/密级 Metadata Pre-filtering 权限检索 | `qdrant_rbac_index.py` |
| Day 16 | Hybrid RAG（BM25+Vector+RRF+Rerank） | 稀疏词法 vs 稠密语义互补 | 手写中文双粒度 BM25 + RRF 融合 + Cross-Encoder 重排漏斗 | `hybrid_rerank_rag.py` |
| Day 17 | 高级查询转换与 Self-RAG / CRAG | 口语提问与医学术语鸿沟 | Query Rewrite、HyDE 假设文档生成与低相关回退门控 | `query_transformer.py` |
| Day 18 | GraphRAG 知识图谱与混合推理 | 实体/关系/Leiden 社区聚类 | 临床说明书“疾病-药品-禁忌”四元组图谱两跳推理 API | `med_graph_rag.py` |
| Day 19 | RAGAS 量化评测与句级引文溯源 | RAG 三元组与忠实度公式 | Faithfulness / Context Recall 评测 + `[1][2]` 原文锚点对齐 | `ragas_eval.py` |
| Day 20 | 项目 #2 `MedPilot-FDE` 后端引擎落地 | 医疗合规与 PHI 隐私脱敏 | 脱敏病历解析 + Hybrid+GraphRAG 双引擎 + 强免责护栏 | `medpilot_backend/` |
| Day 21 | 项目 #2 React+TS 医生循证工作台 | 左右分栏循证阅读交互 | 点击 `[1]` 引文即时滚动高亮右侧临床指南原句与页码 | `medpilot_frontend/` |
| Day 22 | 增量热更新管道与索引版本回滚 | 蓝绿索引与 SHA-256 指纹 | 指南半夜更新 0 停机热切换 + 语义缓存 P95 延迟降至 80ms | `cdc_hot_reload.py` |
| Day 23 | 医疗对抗评测：幻觉诱导与缺失证据拒答 | 诱导误诊对抗样本原理 | 伪造药名/超适应症诱导 0 幻觉拒答测试与 AI QA 签核报告 | `med_redteam_qa.py` |
| Day 24 | 阶段三结业：医疗平台交付与阶段四衔接 | 院内内网等保与 Agent 过渡 | `MedPilot-FDE` 容器交付答辩与阶段四 Agent 架构衔接 | `MedPilot-FDE` 交付包 |
