# Day 08 正课深度精讲：Dify 私有化部署、Chatflow 与 DSL GitOps 治理

> **授课时段**：10:40 – 16:30  
> **核心技术栈**：Dify Chatflow vs Workflow · HTTP/Code 沙箱节点 · YAML DSL 规范 · GitOps CI 安全审计 (`dify_dsl_linter.py`)

---

## 第一章：Dify Chatflow vs Workflow 与企业级私有化要点

1. **Chatflow（对话型工作流）**：自带 `sys.conversation_id` 与多轮会话记忆变量，专为客服、导购、售后多轮交互打造（对外暴露 `/v1/chat-messages`）。
2. **Workflow（批处理工作流）**：无会话记忆，单次触发跑完 DAG 返回结果，专为定时清洗订单评价、批量生成商品详情卖点打造（对外暴露 `/v1/workflows/run`）。
3. **企业节点设计三件套**：
   - `environment_variables`：用 `value_type: secret` 声明密钥占位符，不同环境注入不同值。
   - `timeout`：所有外部 `http-request` 和 `code` 节点必须配置硬超时 `<= 15s`。
   - `error_strategy`：配置 `default_value` 或 `fail_branch` 保证局部节点挂掉不崩全流程。

---

## 第二章：DSL GitOps 静态审计器工程实现（`dify_dsl_linter.py`）

我们将 CI/CD 研发治理理念引入低代码平台，在 `dify_dsl_linter.py` 中落实四大硬核规则：
1. **`DSL-SEC-01`（明文密钥零容忍）**：正则扫描 `sk-`、`Bearer `、`password=` 以及节点未采用 `{{#env.XXX#}}` 的字段，一旦检出立刻阻断 Git 合入！
2. **`DSL-OPS-02`（超时防护检查）**：校验所有 `http-request` 与 `code` 节点 `0 < timeout <= 15`，防慢请求雪崩。
3. **`DSL-REL-03`（兜底策略检查）**：核验外部调用节点是否配置了 `error_strategy` 异常分支或默认值。
4. **`DSL-META-01 / DSL-GRAPH-01`（结构完整性）**：校验应用名、节点数量与边连通性。
