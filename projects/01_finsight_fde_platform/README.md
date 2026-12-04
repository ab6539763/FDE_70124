# 项目 #1：FinSight-FDE 企业级金融风控与投研智能中枢（全栈标杆交付）

> **行业归属**：金融风控与投研（Stage 4 · Day 25–36 对应企业级交付平台）  
> **实操录屏演示**：见 `exports/finsight_platform_demo.gif`

## 1. 五大工作台与企业能力闭环
1. **投研多智能体工作台**：4 阶段 Agent Harness（Planner → HybridRAG → FinancialTool → ComplianceGuardrail）通过 **Fetch ReadableStream SSE** 实时流式推送，支持点击 `[1][2]` 角标展开原文溯源抽屉并一键导出 Markdown 研报。
2. **合规风控红线审查中心（HITL）**：内置 8 条证监会/金融机构监管红线与注入扫描器，严格执行 JWT + RBAC 权限控制，仅 `risk_officer` / `admin` 角色可执行批准/驳回人工签批留痕。
3. **Hybrid RAG 知识库实验室**：自研中文双粒度分词 + `BM25Okapi` + NumPy TF-IDF 向量余弦相似度 + **RRF** 融合重排，支持动态文档入库重建索引与三路得分同屏调试。
4. **AI 产品测试（AI QA）黄金评测台**：一键运行 8 类金融黄金集（财报问数/研报检索/红线拦截/注入防御/未知标的防幻觉拒答），自动判定发布门禁与保留回归历史。
5. **AIOps 可观测与审计大盘**：汇总请求数、P95/平均延迟、Token 消耗、估算成本、护栏拦截次数及 Trace 审计流，直接对接标准 Prometheus `/metrics`。

## 2. 本地一键启动与验收命令

### 后端启动与单元测试
```bash
cd projects/01_finsight_fde_platform/backend
uvicorn app.main:app --host 127.0.0.1 --port 8000
# 跑通后端全量自动化测试
python3 -m pytest tests -v
```

### 前端启动与生产编译
```bash
cd projects/01_finsight_fde_platform/frontend
npm install
npm run dev      # 开发模式访问 :5173（自动代理 /api 与 /metrics 到 :8000）
npm run build    # TypeScript 类型检查 + Vite 生产打包
```

### 端到端 Playwright 自动验收与录屏 GIF
```bash
python3 projects/01_finsight_fde_platform/scripts/verify_e2e.py
```

### Docker Compose 一键企业容器化部署
```bash
cd projects/01_finsight_fde_platform
docker compose up --build
```
