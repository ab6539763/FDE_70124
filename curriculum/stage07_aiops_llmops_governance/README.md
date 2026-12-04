# Stage 07 · 全链路 AIOps / LLMOps、智能路由与红队治理（Day 57 – Day 63 · 56 课时）

## 阶段目标
打通企业 AI 系统上线后的运维生命线：OpenTelemetry + Prometheus + Langfuse 观测、Semantic Router 多模型动态路由与语义缓存砍半成本、OWASP LLM Top 10 红队攻防与在线 A/B 归因，落地 **项目 #6《教育自适应辅导与批改平台 `EduForge-FDE`》**。

## 前置依赖
- 完成 Stage 01–06：覆盖应用开发、Agent/Harness 工程与模型微调推理。

## 每日课节与实验清单
| 天数 | 主题 | 导引课聚焦 | 正课与实验核心 | 交付物 |
|---|---|---|---|---|
| Day 57 | OpenTelemetry、Langfuse 与 Prometheus | 分布式 Span 上下文透传 | 全链路埋点穿透网关→RAG→Tool→LLM 并输出黄金四指标看板 | `otel_llm_tracer.py` |
| Day 58 | 智能路由 (Model Router) 与语义缓存 | 田忌赛马分层降本策略 | 复杂度分类路由器 + 语义缓存 + 多厂商故障转移，成本直降 65% | `smart_router_gw.py` |
| Day 59 | 自动化红队攻防与 OWASP LLM Top 10 | 攻防不对称与双层安全护栏 | 50 条自动化越狱/注入/PII 泄露攻防测试套件与 LlamaGuard 防御 | `redteam_suite.py` |
| Day 60 | 线上 A/B 实验平台、Shadow Eval 与 ROI | 统计学显著性 p-value | 一致性哈希分流 + 采纳率/重生成率归因分析 + ROI 自动周报 | `ab_experiment.py` |
| Day 61 | 项目 #6 `EduForge-FDE` 苏格拉底引擎 | 启发式引导 vs 直接泄答案 | 知识点追踪状态机 + 智能路由 + 防直接给答案教育合规护栏 | `eduforge_backend/` |
| Day 62 | 项目 #6 学生互动黑板与教师学情大盘 | 分步提示卡与错因聚类 | 学生分步做题提示 UI + 教师学情雷达 + 校级日预算熔断大盘 | `eduforge_frontend/` |
| Day 63 | 项目 #6 高并发混沌演练与阶段七验收 | Chaos Engineering 故障注入 | 模拟千人交卷 + 上游 503 宕机混沌演练，输出 AIOps 运维报告 | `EduForge-FDE` 交付包 |
