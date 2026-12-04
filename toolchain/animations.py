"""Bespoke interactive HTML5/SVG/JS educational animations for Day 01 - Day 05."""

from __future__ import annotations


def render_animation_widget(animation_id: str, title: str, description: str) -> str:
    """Return a self-contained HTML+CSS+JS interactive simulation widget."""
    header = f"""
    <div class="anim-header">
      <div>
        <span class="anim-badge">互动原理实验室</span>
        <h3>{title}</h3>
        <p class="anim-desc">{description}</p>
      </div>
    </div>
    """
    if animation_id == "day01_fde_sse_sim":
        body = _anim_day01_sse()
    elif animation_id == "day02_attention_vibecoding":
        body = _anim_day02_attention()
    elif animation_id == "day03_structured_eval_harness":
        body = _anim_day03_harness()
    elif animation_id == "day04_fullstack_aiops_trace":
        body = _anim_day04_trace()
    elif animation_id == "day05_fde_poc_sandbox":
        body = _anim_day05_sandbox()
    else:
        body = _anim_generic(animation_id)

    return f'<section id="anim-lab" class="anim-card">{header}{body}</section>'


def _anim_day01_sse() -> str:
    return """
<div class="anim-controls">
  <label>模型档位:
    <select id="d1-model">
      <option value="fast">7B 私有量化 (TTFT短 / 低成本)</option>
      <option value="balanced" selected>70B 推理集群 (均衡推荐)</option>
      <option value="flagship">旗舰云端推理模型 (高智能 / 高TTFT)</option>
    </select>
  </label>
  <label>Prompt 长度: <input id="d1-prompt" type="range" min="200" max="4000" step="200" value="1200" />
    <span id="d1-prompt-val">1200</span> tok
  </label>
  <label><input id="d1-jitter" type="checkbox" /> 模拟网络抖动 (+60ms)</label>
  <div class="btn-group">
    <button class="btn-primary" id="d1-play">▶ 播放 SSE 流式推演</button>
    <button class="btn-ghost" id="d1-step">单步</button>
    <button class="btn-ghost" id="d1-reset">重置</button>
  </div>
</div>
<div class="anim-grid-2">
  <div class="anim-panel">
    <div class="panel-title">阶段管线 & 实时 SSE Chunk 波形</div>
    <div class="stage-pills" id="d1-stages">
      <span data-s="0">1. 网关鉴权</span>
      <span data-s="1">2. Prefill 计算 (TTFT)</span>
      <span data-s="2">3. Decode 流式输出 (SSE)</span>
      <span data-s="3">4. AIOps 账本结算</span>
    </div>
    <svg id="d1-svg" viewBox="0 0 540 160" style="width:100%;height:160px;background:#F8FAFC;border:1px solid #E2E8F0;border-radius:8px;margin-top:10px;">
      <text x="14" y="24" font-size="12" fill="#475569">每个 Token Chunk 间隔 (ms) — 首字延迟 TTFT vs 吐字速率 TPOT</text>
      <line x1="20" y1="135" x2="520" y2="135" stroke="#CBD5E1" stroke-width="1.5"/>
      <g id="d1-bars"></g>
    </svg>
    <div class="kpi-row">
      <div class="kpi-box"><small>TTFT 首字延迟</small><strong id="d1-ttft">0 ms</strong></div>
      <div class="kpi-box"><small>平均 TPOT</small><strong id="d1-tpot">0 ms/tok</strong></div>
      <div class="kpi-box"><small>总耗时</small><strong id="d1-total">0 ms</strong></div>
      <div class="kpi-box"><small>预估成本</small><strong id="d1-cost">¥0.0000</strong></div>
    </div>
  </div>
  <div class="anim-panel">
    <div class="panel-title">前端 ReadableStream 实时接收区</div>
    <div id="d1-stream-out" class="stream-terminal">点击「播放 SSE 流式推演」观察 FDE 流式网关如何将大模型输出切片并实时推送到前端……</div>
  </div>
</div>
<script>
(function(){
  const tokens = ["【FDE 诊断结论】","本场景","属于","高频","文档","核对","类任务，","推荐采用","Hybrid RAG","+ 结构化","JSON 校验","方案。","预计","首字响应","可控在","400ms 内，","单次调用","成本下降","68%。"];
  const models = {
    fast:     { baseTtft: 140, baseTpot: 18, pricePer1k: 0.002 },
    balanced: { baseTtft: 290, baseTpot: 28, pricePer1k: 0.008 },
    flagship: { baseTtft: 580, baseTpot: 44, pricePer1k: 0.032 }
  };
  let idx = 0, timer = null, elapsed = 0, ttft = 0;
  const elModel = document.getElementById("d1-model");
  const elPrompt = document.getElementById("d1-prompt");
  const elPromptVal = document.getElementById("d1-prompt-val");
  const elJitter = document.getElementById("d1-jitter");
  const elOut = document.getElementById("d1-stream-out");
  const elBars = document.getElementById("d1-bars");

  elPrompt.addEventListener("input", () => { elPromptVal.textContent = elPrompt.value; });

  function setStage(active) {
    document.querySelectorAll("#d1-stages span").forEach((s, i) => {
      s.className = i < active ? "done" : (i === active ? "active" : "");
    });
  }

  function reset() {
    clearInterval(timer); timer = null; idx = 0; elapsed = 0; ttft = 0;
    document.getElementById("d1-play").textContent = "▶ 播放 SSE 流式推演";
    elOut.textContent = "准备就绪：点击播放或单步查看 Token 流式生成与 TTFT/TPOT 波形。";
    elBars.innerHTML = "";
    ["d1-ttft","d1-tpot","d1-total"].forEach(id => document.getElementById(id).textContent = "0 ms");
    document.getElementById("d1-cost").textContent = "¥0.0000";
    setStage(-1);
  }

  function stepOnce() {
    const cfg = models[elModel.value];
    const promptToks = parseInt(elPrompt.value, 10);
    const jitter = elJitter.checked ? Math.round(Math.random() * 60) : 0;

    if (idx === 0) {
      setStage(1);
      ttft = Math.round(cfg.baseTtft + promptToks * 0.08 + jitter);
      elapsed = ttft;
      elOut.textContent = "";
      const barH = Math.min(98, Math.max(18, Math.round(ttft / 10)));
      elBars.innerHTML += `<rect x="24" y="${135 - barH}" width="26" height="${barH}" rx="3" fill="#D97706"><title>TTFT: ${ttft}ms</title></rect><text x="24" y="150" font-size="9" fill="#B45309">TTFT</text>`;
      document.getElementById("d1-ttft").textContent = ttft + " ms";
    }
    if (idx < tokens.length) {
      setStage(2);
      const tpot = cfg.baseTpot + (elJitter.checked ? Math.round(Math.random() * 35) : Math.round(Math.random() * 6));
      elapsed += tpot;
      elOut.textContent += tokens[idx];
      const bx = 62 + idx * 23;
      const bh = Math.min(90, Math.max(12, Math.round(tpot * 1.15)));
      elBars.innerHTML += `<rect x="${bx}" y="${135 - bh}" width="16" height="${bh}" rx="2" fill="#2563EB"><title>${tokens[idx]}: ${tpot}ms</title></rect>`;
      idx++;
      const avgTpot = Math.round((elapsed - ttft) / Math.max(idx, 1));
      const cost = ((promptToks + idx * 3) / 1000) * cfg.pricePer1k;
      document.getElementById("d1-tpot").textContent = avgTpot + " ms/tok";
      document.getElementById("d1-total").textContent = elapsed + " ms";
      document.getElementById("d1-cost").textContent = "¥" + cost.toFixed(4);
    } else {
      setStage(4);
      clearInterval(timer); timer = null;
      document.getElementById("d1-play").textContent = "▶ 再次播放";
    }
  }

  document.getElementById("d1-play").addEventListener("click", () => {
    if (timer) {
      clearInterval(timer); timer = null;
      document.getElementById("d1-play").textContent = "▶ 继续播放";
      return;
    }
    if (idx >= tokens.length) reset();
    document.getElementById("d1-play").textContent = "⏸ 暂停";
    timer = setInterval(stepOnce, 170);
  });
  document.getElementById("d1-step").addEventListener("click", () => {
    if (timer) { clearInterval(timer); timer = null; }
    if (idx >= tokens.length) reset();
    stepOnce();
  });
  document.getElementById("d1-reset").addEventListener("click", reset);
  reset();
})();
</script>
"""


def _anim_day02_attention() -> str:
    return """
<div class="anim-controls">
  <span style="font-size:13px;color:#334155;font-weight:600;">点击下方任意 Token 或单步观察 Self-Attention Q·K 注意力连线与 VibeCoding 闭环：</span>
  <div class="btn-group">
    <button class="btn-primary" id="d2-play">▶ 自动轮播焦点词</button>
    <button class="btn-ghost" id="d2-step">单步切换</button>
    <button class="btn-ghost" id="d2-reset">重置</button>
  </div>
</div>
<div class="anim-grid-2">
  <div class="anim-panel">
    <div class="panel-title">Self-Attention 注意力权重连线图（点击词块切换 Query）</div>
    <div id="d2-tokens" class="token-row"></div>
    <svg id="d2-svg" viewBox="0 0 540 160" style="width:100%;height:160px;background:#F8FAFC;border:1px solid #E2E8F0;border-radius:8px;margin-top:8px;"></svg>
    <div id="d2-explain" class="hint-strip"></div>
  </div>
  <div class="anim-panel">
    <div class="panel-title">Spec-Driven VibeCoding 工程闭环（拒绝盲目 AI 生成）</div>
    <div id="d2-vibe-steps" class="vibe-list">
      <div class="vibe-item active" data-v="0"><strong>1. 固化规范 (.cursorrules)</strong><span>声明架构边界、Pydantic 类型约束、禁用魔数与未授权依赖</span></div>
      <div class="vibe-item" data-v="1"><strong>2. 编写可失败测试 (Test-First)</strong><span>先写 pytest 边界用例，明确输入输出契约与异常断言</span></div>
      <div class="vibe-item" data-v="2"><strong>3. Context 定向投喂生成代码</strong><span>精选接口文件+测试文件进入上下文，规避 Lost in the Middle</span></div>
      <div class="vibe-item" data-v="3"><strong>4. 自动执行校验 & 人工审查</strong><span>运行 pytest + 静态检查，逐行核对幻觉 API 与安全边界</span></div>
    </div>
  </div>
</div>
<script>
(function(){
  const words = ["FDE","在","客户","现场","交付","可靠","Agent","系统"];
  const weightsMatrix = [
    [0.14,0.04,0.18,0.12,0.22,0.08,0.12,0.10],
    [0.12,0.10,0.28,0.30,0.08,0.04,0.04,0.04],
    [0.20,0.08,0.18,0.26,0.12,0.05,0.06,0.05],
    [0.15,0.10,0.32,0.20,0.13,0.04,0.03,0.03],
    [0.24,0.03,0.12,0.09,0.16,0.10,0.14,0.12],
    [0.06,0.02,0.05,0.04,0.14,0.20,0.26,0.23],
    [0.16,0.02,0.06,0.04,0.15,0.22,0.19,0.16],
    [0.18,0.03,0.08,0.05,0.18,0.18,0.20,0.10]
  ];
  let active = 4, timer = null;
  const tokWrap = document.getElementById("d2-tokens");
  const svg = document.getElementById("d2-svg");
  const explain = document.getElementById("d2-explain");

  function render() {
    tokWrap.innerHTML = "";
    words.forEach((w, i) => {
      const btn = document.createElement("button");
      btn.className = "tok-btn" + (i === active ? " active" : "");
      btn.textContent = w;
      btn.onclick = () => { active = i; render(); };
      tokWrap.appendChild(btn);
    });

    const wRow = weightsMatrix[active];
    let arcs = "";
    const xs = words.map((_, i) => 34 + i * 67);
    wRow.forEach((wt, j) => {
      const x1 = xs[active], x2 = xs[j];
      const dist = Math.abs(x2 - x1);
      const ctrlY = 128 - Math.min(108, 25 + dist * 0.25);
      const strokeW = (wt * 14).toFixed(2);
      const op = Math.min(0.95, wt * 2.5 + 0.15).toFixed(2);
      if (j !== active) {
        arcs += `<path d="M ${x1} 130 Q ${(x1+x2)/2} ${ctrlY} ${x2} 130" fill="none" stroke="#2563EB" stroke-width="${strokeW}" stroke-opacity="${op}" />`;
      }
      const barH = Math.round(wt * 120);
      arcs += `<rect x="${x2-10}" y="${130-barH}" width="20" height="${barH}" fill="${j===active ? '#D97706' : '#93C5FD'}" opacity="0.55" rx="2"/>`;
      arcs += `<text x="${x2}" y="148" text-anchor="middle" font-size="11" fill="#0F172A">${words[j]} ${(wt*100).toFixed(0)}%</text>`;
    });
    svg.innerHTML = arcs;

    const topIdx = wRow.map((v,i)=>[v,i]).filter(p=>p[1]!==active).sort((a,b)=>b[0]-a[0])[0][1];
    explain.textContent = `当前 Query =「${words[active]}」，最高关联 Key =「${words[topIdx]}」（权重 ${(wRow[topIdx]*100).toFixed(0)}%）。Context 越长注意力越稀释，因此需要 VibeCoding 精准投喂上下文！`;

    const vibeIdx = active % 4;
    document.querySelectorAll("#d2-vibe-steps .vibe-item").forEach((el, k) => {
      el.className = "vibe-item" + (k === vibeIdx ? " active" : "");
    });
  }

  document.getElementById("d2-play").onclick = () => {
    if (timer) { clearInterval(timer); timer = null; document.getElementById("d2-play").textContent = "▶ 自动轮播焦点词"; return; }
    document.getElementById("d2-play").textContent = "⏸ 暂停轮播";
    timer = setInterval(() => { active = (active + 1) % words.length; render(); }, 1100);
  };
  document.getElementById("d2-step").onclick = () => { active = (active + 1) % words.length; render(); };
  document.getElementById("d2-reset").onclick = () => { clearInterval(timer); timer = null; active = 4; document.getElementById("d2-play").textContent = "▶ 自动轮播焦点词"; render(); };
  render();
})();
</script>
"""


def _anim_day03_harness() -> str:
    return """
<div class="anim-controls">
  <span style="font-size:13px;color:#334155;font-weight:600;">Pydantic 强约束结构化抽取 + Error-Feedback 自愈重放 + AI QA 门禁评测：</span>
  <div class="btn-group">
    <button class="btn-primary" id="d3-play">▶ 演进自愈管线</button>
    <button class="btn-ghost" id="d3-step">单步</button>
    <button class="btn-ghost" id="d3-reset">重置</button>
  </div>
</div>
<div class="stage-pills" id="d3-stages" style="margin-bottom:10px;">
  <span data-s="0">1. LLM 首次输出</span>
  <span data-s="1">2. Pydantic Schema 校验失败</span>
  <span data-s="2">3. 注入报错上下文自愈重试</span>
  <span data-s="3">4. 校验通过 + AI QA 门禁达标</span>
</div>
<div class="anim-grid-2">
  <div class="anim-panel">
    <div class="panel-title">JSON 结构化契约 & 自愈对比窗口</div>
    <pre id="d3-code" class="stream-terminal" style="min-height:175px;"></pre>
  </div>
  <div class="anim-panel">
    <div class="panel-title">AI 产品测试（AI QA）黄金集门禁仪表</div>
    <div class="kpi-row" style="grid-template-columns:repeat(2,1fr);">
      <div class="kpi-box"><small>Schema 合规率</small><strong id="d3-m1">0%</strong></div>
      <div class="kpi-box"><small>关键字段准确率</small><strong id="d3-m2">0%</strong></div>
      <div class="kpi-box"><small>幻觉越界率</small><strong id="d3-m3">-</strong></div>
      <div class="kpi-box"><small>CI 发布门禁</small><strong id="d3-gate">待检测</strong></div>
    </div>
    <div id="d3-status" class="hint-strip" style="margin-top:10px;">点击「演进自愈管线」观察 AI QA 如何把概率模型输出变成确定性工程契约。</div>
  </div>
</div>
<script>
(function(){
  const frames = [
    {
      stage: 0,
      code: '{\\n  "ticket_id": "TK-2026-08",\\n  "category": "支付接口超时",\\n  "severity": "非常紧急",   // ❌ 非法枚举值!\\n  "confidence": "92%"     // ❌ 应为 float 0~1\\n}',
      m1: "62%", m2: "78%", m3: "9.5%", gate: "⏳ 校验中",
      msg: "第 1 步：原生大模型经常输出口语化枚举或带百分号的字符串，直接入库必然崩溃！"
    },
    {
      stage: 1,
      code: 'ValidationError: 2 validation errors for TicketExtract\\n> severity: Input should be P0 | P1 | P2, got "非常紧急"\\n> confidence: Input should be a valid number, got "92%"\\n\\n[Auto-Repair] 将上述 Pydantic 错误信息回传给模型修正...',
      m1: "62% → 修复中", m2: "78%", m3: "9.5%", gate: "❌ 第1次拦截",
      msg: "第 2 步：Harness 拦截到 Pydantic 异常，自动构造精准报错 Prompt 发起局部修复。"
    },
    {
      stage: 2,
      code: '{\\n  "ticket_id": "TK-2026-08",\\n  "category": "支付网关超时",\\n  "severity": "P0",         // ✅ 严格匹配枚举\\n  "confidence": 0.92,       // ✅ 标准浮点数\\n  "action": "切换备用链路并告警值班SRE"\\n}',
      m1: "99.4%", m2: "94.2%", m3: "1.2%", gate: "✅ 校验通过",
      msg: "第 3 步：第 2 轮返回 100% 符合 JSON Schema 契约，可直接写入企业 PostgreSQL 与消息队列！"
    },
    {
      stage: 3,
      code: '[AI QA Golden Harness] 50 条黄金评测集批量回归完成：\\n- Schema Compliance : 100.0% (阈值 >= 99.0%) PASS\\n- Exact Field Acc   :  96.0% (阈值 >= 92.0%) PASS\\n- Hallucination Rate:   0.8% (阈值 <=  2.0%) PASS\\n>>> Exit Code 0: 允许上线发布！',
      m1: "100.0%", m2: "96.0%", m3: "0.8%", gate: "✅ CI 放行",
      msg: "第 4 步：AI QA 黄金集全量回归达标，CI 门禁亮绿灯，满足生产交付标准。"
    }
  ];
  let idx = 0, timer = null;
  function show(i) {
    const f = frames[i];
    document.querySelectorAll("#d3-stages span").forEach((el, k) => {
      el.className = k < f.stage ? "done" : (k === f.stage ? "active" : "");
    });
    document.getElementById("d3-code").textContent = f.code;
    document.getElementById("d3-m1").textContent = f.m1;
    document.getElementById("d3-m2").textContent = f.m2;
    document.getElementById("d3-m3").textContent = f.m3;
    document.getElementById("d3-gate").textContent = f.gate;
    document.getElementById("d3-status").textContent = f.msg;
  }
  function stepOnce() {
    idx = (idx + 1) % frames.length;
    show(idx);
    if (idx === frames.length - 1 && timer) {
      clearInterval(timer); timer = null;
      document.getElementById("d3-play").textContent = "▶ 再次演进";
    }
  }
  function reset() {
    clearInterval(timer); timer = null; idx = 0;
    document.getElementById("d3-play").textContent = "▶ 演进自愈管线";
    show(0);
  }
  document.getElementById("d3-play").onclick = () => {
    if (timer) { clearInterval(timer); timer = null; document.getElementById("d3-play").textContent = "▶ 继续"; return; }
    if (idx >= frames.length - 1) idx = -1;
    document.getElementById("d3-play").textContent = "⏸ 暂停";
    stepOnce();
    timer = setInterval(stepOnce, 1400);
  };
  document.getElementById("d3-step").onclick = () => { clearInterval(timer); timer = null; stepOnce(); };
  document.getElementById("d3-reset").onclick = reset;
  show(0);
})();
</script>
"""


def _anim_day04_trace() -> str:
    return """
<div class="anim-controls">
  <label><input type="checkbox" id="d4-fault" /> 注入故障：上游 LLM 429 限流超时（观察 AIOps 自动熔断降级）</label>
  <div class="btn-group">
    <button class="btn-primary" id="d4-play">▶ 发起全链路追踪请求</button>
    <button class="btn-ghost" id="d4-reset">重置</button>
  </div>
</div>
<div class="anim-grid-2">
  <div class="anim-panel">
    <div class="panel-title">AIOps OpenTelemetry Span 瀑布图（TraceID: tr-9f81a2）</div>
    <svg id="d4-svg" viewBox="0 0 540 190" style="width:100%;height:190px;background:#F8FAFC;border:1px solid #E2E8F0;border-radius:8px;"></svg>
  </div>
  <div class="anim-panel">
    <div class="panel-title">Prometheus 实时指标 & 审计日志流</div>
    <div class="kpi-row" style="grid-template-columns:repeat(3,1fr);">
      <div class="kpi-box"><small>总请求数</small><strong id="d4-req">128</strong></div>
      <div class="kpi-box"><small>熔断降级数</small><strong id="d4-fb">0</strong></div>
      <div class="kpi-box"><small>累计 Token</small><strong id="d4-tok">48,200</strong></div>
    </div>
    <pre id="d4-log" class="stream-terminal" style="min-height:115px;margin-top:8px;">等待发起请求...</pre>
  </div>
</div>
<script>
(function(){
  let reqCount = 128, fbCount = 0, tokCount = 48200, timer = null;
  const svg = document.getElementById("d4-svg");
  const logEl = document.getElementById("d4-log");
  const faultEl = document.getElementById("d4-fault");

  function drawEmpty() {
    svg.innerHTML = `<text x="20" y="30" font-size="12" fill="#64748B">点击「发起全链路追踪请求」观察 React -> FastAPI -> Provider -> Metrics 全生命周期</text>`;
  }

  function runTrace() {
    clearInterval(timer);
    const isFault = faultEl.checked;
    const spans = isFault ? [
      { name: "1. React fetch SSE", x: 140, w: 360, c: "#64748B", ms: "410ms" },
      { name: "2. JWT & RBAC 鉴权", x: 145, w: 35, c: "#059669", ms: "14ms" },
      { name: "3. 主模型调用 (429失败)", x: 185, w: 180, c: "#DC2626", ms: "250ms ERR" },
      { name: "4. 熔断切换本地降级引擎", x: 368, w: 110, c: "#D97706", ms: "120ms OK" },
      { name: "5. Prometheus 埋点上报", x: 482, w: 20, c: "#1D4ED8", ms: "8ms" }
    ] : [
      { name: "1. React fetch SSE", x: 140, w: 360, c: "#64748B", ms: "380ms" },
      { name: "2. JWT & RBAC 鉴权", x: 145, w: 32, c: "#059669", ms: "12ms" },
      { name: "3. 上下文组装 & 缓存", x: 180, w: 58, c: "#0284C7", ms: "45ms" },
      { name: "4. LLM SSE 流式生成", x: 242, w: 230, c: "#1D4ED8", ms: "310ms" },
      { name: "5. Prometheus 埋点上报", x: 476, w: 22, c: "#4338CA", ms: "9ms" }
    ];

    let step = 0;
    svg.innerHTML = "";
    logEl.textContent = `[INFO] trace_id=tr-${Math.random().toString(16).slice(2,8)} 请求进入 FastAPI Middleware...\\n`;

    timer = setInterval(() => {
      if (step >= spans.length) {
        clearInterval(timer); timer = null;
        reqCount += 1;
        if (isFault) fbCount += 1;
        tokCount += isFault ? 180 : 640;
        document.getElementById("d4-req").textContent = reqCount;
        document.getElementById("d4-fb").textContent = fbCount;
        document.getElementById("d4-tok").textContent = tokCount.toLocaleString();
        logEl.textContent += isFault
          ? `[WARN] 主模型触发 429 限流，已自动降级为备用规则引擎，保障用户端 0 报错！`
          : `[OK] SSE 推流完成，Prometheus 指标已更新，本次估算费用 ¥0.0051。`;
        return;
      }
      const sp = spans[step];
      const y = 20 + step * 32;
      svg.innerHTML += `<text x="12" y="${y+16}" font-size="11" fill="#0F172A">${sp.name}</text>`
        + `<rect x="${sp.x}" y="${y+3}" width="${sp.w}" height="18" rx="4" fill="${sp.c}" opacity="0.88"/>`
        + `<text x="${Math.min(485, sp.x + sp.w + 5)}" y="${y+16}" font-size="10" fill="#334155">${sp.ms}</text>`;
      logEl.textContent += `[SPAN] ${sp.name} -> ${sp.ms}\\n`;
      step++;
    }, 360);
  }

  document.getElementById("d4-play").onclick = runTrace;
  document.getElementById("d4-reset").onclick = () => {
    clearInterval(timer); drawEmpty();
    logEl.textContent = "等待发起请求...";
  };
  drawEmpty();
})();
</script>
"""


def _anim_day05_sandbox() -> str:
    return """
<div class="anim-controls">
  <label><input type="checkbox" id="d5-f1" /> 故障1：客户给的 PDF 扫描乱码</label>
  <label><input type="checkbox" id="d5-f2" /> 故障2：客户内网禁用公网 API</label>
  <label><input type="checkbox" id="d5-f3" /> 故障3：高管演示提问超纲诱发幻觉</label>
  <div class="btn-group">
    <button class="btn-primary" id="d5-play">▶ 启动 72h PoC 沙盘</button>
    <button class="btn-ghost" id="d5-step">单步</button>
    <button class="btn-ghost" id="d5-reset">重置</button>
  </div>
</div>
<div id="d5-lanes" class="sandbox-grid"></div>
<div id="d5-log" class="hint-strip" style="margin-top:10px;">勾选上方「故障注入开关」并运行沙盘，演练 FDE 在客户现场 72 小时极限交付时的排雷与兜底方案。</div>
<script>
(function(){
  const lanes = [
    { h: "H00–H04", role: "AI PM", title: "现场访谈 & PRD 定界", ok: "锁定 TOP3 高频工单场景与量化 KPI", faultKey: null, fix: "" },
    { h: "H04–H12", role: "AI PMO", title: "WBS & Stage-Gate 立项", ok: "签署 72h PoC 验收标准与数据脱敏协议", faultKey: "f1", fix: "启动 PaddleOCR/PyMuPDF 清洗 + 人工抽取 30 份样本先行验证" },
    { h: "H12–H36", role: "FDE", title: "VibeCoding 搭台 & 网关联调", ok: "React+FastAPI 骨架与结构化分类落库", faultKey: "f2", fix: "立即切换 LLM_MODE=demo 本地规则引擎+Ollama 内网镜像兜底" },
    { h: "H36–H52", role: "AI QA", title: "黄金集冒烟 & 红线测试", ok: "30 条实测用例准确率 93%，格式 100%", faultKey: "f3", fix: "开启强引用溯源 + 未知边界拒答护栏，严禁编造数据" },
    { h: "H52–H64", role: "AIOps", title: "压测 & 成本/Trace 看板", ok: "P95 < 1.8s，Prometheus 指标零告警", faultKey: null, fix: "" },
    { h: "H64–H72", role: "FDE", title: "高管 15 分钟 Demo 验收", ok: "现场签字进入 Pilot 试点立项！", faultKey: null, fix: "" }
  ];
  let cur = -1, timer = null;
  const wrap = document.getElementById("d5-lanes");
  const logEl = document.getElementById("d5-log");

  function render() {
    const faults = {
      f1: document.getElementById("d5-f1").checked,
      f2: document.getElementById("d5-f2").checked,
      f3: document.getElementById("d5-f3").checked
    };
    wrap.innerHTML = "";
    lanes.forEach((ln, i) => {
      const triggered = ln.faultKey && faults[ln.faultKey] && i <= cur;
      const stateCls = i < cur ? (triggered ? "warn" : "done") : (i === cur ? (triggered ? "warn" : "active") : "");
      const bodyText = triggered ? ("⚠️ 触发应急预案：" + ln.fix) : ln.ok;
      wrap.innerHTML += `<div class="sb-card ${stateCls}">
        <div class="sb-top"><span>${ln.h}</span><strong>${ln.role}</strong></div>
        <div class="sb-title">${ln.title}</div>
        <div class="sb-body">${bodyText}</div>
      </div>`;
    });
    if (cur >= 0 && cur < lanes.length) {
      const ln = lanes[cur];
      const trig = ln.faultKey && faults[ln.faultKey];
      logEl.textContent = trig
        ? `[${ln.h} ${ln.role}] 遭遇现场突发故障！FDE 对策：${ln.fix}`
        : `[${ln.h} ${ln.role}] ${ln.title} — 顺利推进：${ln.ok}`;
    }
  }

  function stepOnce() {
    cur = Math.min(lanes.length - 1, cur + 1);
    render();
    if (cur === lanes.length - 1 && timer) {
      clearInterval(timer); timer = null;
      document.getElementById("d5-play").textContent = "▶ 重播沙盘";
    }
  }
  function reset() {
    clearInterval(timer); timer = null; cur = -1;
    document.getElementById("d5-play").textContent = "▶ 启动 72h PoC 沙盘";
    logEl.textContent = "勾选上方故障开关并点击播放，演练 FDE 现场容灾交付。";
    render();
  }
  document.getElementById("d5-play").onclick = () => {
    if (timer) { clearInterval(timer); timer = null; document.getElementById("d5-play").textContent = "▶ 继续"; return; }
    if (cur >= lanes.length - 1) cur = -1;
    document.getElementById("d5-play").textContent = "⏸ 暂停";
    stepOnce();
    timer = setInterval(stepOnce, 1000);
  };
  document.getElementById("d5-step").onclick = () => { clearInterval(timer); timer = null; if (cur >= lanes.length - 1) cur = -1; stepOnce(); };
  document.getElementById("d5-reset").onclick = reset;
  ["d5-f1","d5-f2","d5-f3"].forEach(id => document.getElementById(id).addEventListener("change", render));
  render();
})();
</script>
"""


def _anim_generic(anim_id: str) -> str:
    return f'<div class="hint-strip">交互动画模块 [{anim_id}] 已挂载。</div>'
