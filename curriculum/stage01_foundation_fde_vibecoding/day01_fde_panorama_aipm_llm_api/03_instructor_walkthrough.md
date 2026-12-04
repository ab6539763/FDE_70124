# Day 01 讲师一步一步带练笔记（16:30 – 18:00 · 五步闭环教学法）

> **带练目标**：让每位学员亲手运行、拆解、故意制造故障并修复企业级流式 LLM 网关与 AI PM ROI 计算器，最终通过全部 `pytest` 用例。  
> **带练目录**：`curriculum/stage01_foundation_fde_vibecoding/day01_fde_panorama_aipm_llm_api/code`

---

## Step 1 · 先跑通基线（15分钟 · Green Run）

1. 打开终端，确认当前工作目录位于本天 `code/` 文件夹下。
2. 运行流式网关演示脚本：
   ```bash
   python3 llm_gateway.py
   ```
   - **讲师口播提示**：“大家看屏幕输出：第 1 段是正常 SSE 分块流式读取与精确的 TTFT/成本计算；第 2 段是我们模拟上游突发 `429` 报错 1 次后，网关自动退避重试并丝滑恢复的过程！”
3. 运行 AI PM 商业价值测算器：
   ```bash
   python3 roi_calculator.py
   ```
   - **讲师口播提示**：“明天你们去见客户老板时，把这个 JSON 报告往 PPT 一贴——日请求 1500 次，Token 一年花不到 1 万，却能省下 67.5 万人工工时，回本只要 3 个月！”
4. 运行全量单元测试基线：
   ```bash
   python3 -m pytest test_day01.py -v
   ```
   - **验收标准**：5 个测试用例全部显示绿色 `PASSED`。

---

## Step 2 · 逐层拆解核心逻辑（20分钟 · Anatomy）

带领学员打开 [`llm_gateway.py`](./code/llm_gateway.py) 重点讲解 3 段核心代码：
1. **`parse_sse_lines()`**：为什么一定要检查 `if payload == "[DONE]": break`？为什么对坏掉的 JSON 行做 `except json.JSONDecodeError: continue` 容错？因为真实公网代理中途经常插播心跳注释或截断包。
2. **`estimate_tokens()`**：中英文 token 比率为何分开按 `1.3` 与 `0.35` 估算？（提示：后续讲到 `tiktoken` 与本地 Tokenizer 时的精准对齐思路）。
3. **`stream_chat()` 中的 `try ... except (httpx.HTTPError, httpx.TimeoutException)`**：解释 `first_token_at` 是如何精准卡在 `idx == 0` 拿到 **TTFT**，而 `t_end - t0` 拿到 **Total Latency**。

---

## Step 3 · 故意制造典型报错（20分钟 · Controlled Failure）

> **黑马经典排错演练**：故意改坏代码或传入极端条件，带学员看清楚生产事故现场！

1. **事故 A：SSE 末尾丢失 `[DONE]` 后面夹杂垃圾数据导致解析出错或无限阻塞**
   - 演示在 `test_day01.py` 中构造包含空行、格式错误 JSON 的 SSE 流，验证没有容错的话 `json.loads` 会直接抛异常中断整条响应。
2. **事故 B：上游连续失败 5 次超出 `max_retries=1`（模拟供应商全面宕机）**
   - 现场执行单行 Python 触发熔断器：
     ```bash
     python3 -c "from llm_gateway import EnterpriseLLMGateway; gw=EnterpriseLLMGateway(max_retries=1); c,m=gw.stream_chat('测试', simulate_transient_failures=5); print(m.fallback_triggered, ''.join(c))"
     ```
   - 观察输出：`True [熔断降级响应] 主模型连续 2 次失败 (HTTPStatusError)...`
3. **事故 C：AI PM 立项陷阱演示**
   - 把 `roi_calculator.py` 中 `model_name` 改为昂贵的 `"fde-flagship"`，同时把 `minutes_saved_per_request` 降为 `0.2` 分钟，带学员亲眼看到系统立即把项目评级打回 **P2 暂缓**！

---

## Step 4 · 排查定位与修复演练（15分钟 · Debug & Recover）

带领学员阅读 `test_day01.py` 中的 5 个断言，教会学员如何用单元测试锁住刚才演示的 3 类故障边界，确保以后团队 VibeCoding 改代码时**永远不会把容错、重试和计费算错改回去**。

---

## Step 5 · 当堂变式挑战（20分钟 · Challenge）

**布置当堂动手任务（独立完成，讲师巡场检查）**：
- 在 `llm_gateway.py` 的 `DEFAULT_PRICING` 中新增一个本地私有化部署模型 `"qwen-local-14b"`（设置输入输出折算算力电费单价为 `0.0005` / `0.001` 元/千 Token）。
- 用 `roi_calculator.py` 重新测算同一场景下切换私有化模型后的净收益提升幅度，并补一条对应的单元测试。

---

## 学员高频报错急救包（FAQ）

| 报错现象 | 根本原因 | 一分钟解决指令 |
|---|---|---|
| `ModuleNotFoundError: No module named 'httpx'` | 未激活课程 Python 环境或依赖未装 | 运行 `python3 -m pip install -r toolchain/requirements.txt` |
| `ModuleNotFoundError: No module named 'llm_gateway'` | 在仓库根目录直接运行未进入 `code/` 目录 | 确认 `cwd` 在 `day01.../code` 下，或使用 `PYTHONPATH=.` |
| `OPENAI_API_KEY` 没填时想跑通程序 | 未确认 `LLM_MODE` 默认值 | 默认即为 `demo` 模式，无需任何外网密钥即可完整流式运行 |
