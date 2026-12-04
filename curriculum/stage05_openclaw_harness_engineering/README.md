# Stage 05 · OpenClaw 架构安全加固与 Harness Engineering（Day 37 – Day 46 · 80 课时）

## 阶段目标
吃透 2026 最核心的 Agent 运行时与可靠性工程：**OpenClaw**（Channel-Gateway-NodeHost-Skills 架构与企业 10 层安全加固）与 **Harness Engineering**（Context Compaction、文件卸载、不可逆操作沙箱回滚、Planner-Generator-Evaluator 自驱闭环与 Agent DLC），并落地 **项目 #5《法律合规审查与契约守护平台 `LexGuard-FDE`》**。

## 前置依赖
- 完成 Stage 01–04：掌握 ReAct / MCP / Multi-Agent 编排与前后端流式架构。

## 每日课节与实验清单
| 天数 | 主题 | 导引课聚焦 | 正课与实验核心 | 交付物 |
|---|---|---|---|---|
| Day 37 | OpenClaw 架构解构与消息通道闭环 | 外骨骼（模型是脑/OpenClaw是手脚） | Channel Adapters / Gateway / Node-Host / WebSocket 消息链路实操 | `openclaw_gateway_lab/` |
| Day 38 | OpenClaw Skills (`SKILL.md`) 开发规范 | 声明式 SOP 与渐进式上下文加载 | 编写法务条款核查与文书检索 `SKILL.md` 技能包与 Workspace 覆盖 | `skills/lex_review/` |
| Day 39 | OpenClaw 安全攻防与企业加固 | 身份伪造/词法绕过/间接注入 | 复现 470+ 漏洞典型模式，落地签名校验、Exec Policy 白名单与沙箱 | `openclaw_hardening.py` |
| Day 40 | Harness Engineering 五层生产架构 | 马与马具（Horse vs Harness） | 抽象 Provider-Neutral 五层 Agent Harness 基类治理上下文与工具 | `base_harness.py` |
| Day 41 | Context Compaction 与文件卸载 | 虚拟内存分页与草稿纸机制 | 40 轮超长任务执行自动摘要压缩 + scratchpad 卸载降本 72% | `context_compactor.py` |
| Day 42 | 执行沙箱、权限审批（Approval）与回滚 | 事务两阶段提交与不可逆操作 | 风险分级矩阵 + 审批挂起 + Dry-Run 预演与快照 `rollback()` | `sandbox_executor.py` |
| Day 43 | Planner–Generator–Evaluator 自驱环 | TDD 闭环与真机验证器驱动 | 搭建独立 Evaluator 自动打回不合规法务修订直至 100% 通过 | `gen_eval_loop.py` |
| Day 44 | Agent DLC 与模型行为漂移检测 | 概率软件生命周期管理 | 更换模型版本后的 Shadow 灰度对比与行为漂移自动阻断器 | `agent_dlc_gate.py` |
| Day 45 | 项目 #5 `LexGuard-FDE` 契约守护平台 | 合同批注对比与 Playbook 规则 | 合同解析 + 红绿灯风险对照前端 + 飞书 OpenClaw 审批联动 | `lexguard_platform/` |
| Day 46 | 项目 #5 白字隐藏注入红队与阶段五结业 | 文档隐形恶意指令攻防原理 | 攻防现场演示白字隐藏注入拦截，归档 `LexGuard-FDE` 交付包 | `LexGuard-FDE` 交付包 |
