"""Generate zero-dependency interactive docs/course_portal.html from 00_COURSE_MASTER_BLUEPRINT.md."""

from __future__ import annotations

import json
from pathlib import Path
import re


REPO_ROOT = Path(__file__).resolve().parent.parent


def parse_70_days(blueprint_path: Path) -> list[dict[str, object]]:
    text = blueprint_path.read_text(encoding="utf-8")
    current_stage = ""
    days: list[dict[str, object]] = []

    for line in text.splitlines():
        s = line.strip()
        if s.startswith("### 阶段"):
            current_stage = s.replace("### ", "").strip()
            continue
        if s.startswith("| **Day "):
            cols = [c.strip() for c in s.strip("|").split("|")]
            if len(cols) >= 6:
                day_label = cols[0].replace("**", "").strip()
                num_m = re.search(r"\d+", day_label)
                day_num = int(num_m.group(0)) if num_m else 0
                topic = cols[1].replace("**", "").strip()
                primer = cols[2]
                main = cols[3]
                lab = cols[4]
                role_proj = cols[5]

                combined = f"{current_stage} {topic} {primer} {main} {lab} {role_proj}".lower()
                stacks = []
                if any(k in combined for k in ("微调", "lora", "qlora", "dpo", "grpo", "unsloth", "llama-factory", "vllm", "sglang")):
                    stacks.append("微调与推理")
                if any(k in combined for k in ("rag", "bm25", "qdrant", "graphrag", "ragas", "chunking")):
                    stacks.append("RAG")
                if any(k in combined for k in ("agent", "react", "langgraph", "mcp", "a2a")):
                    stacks.append("Agent")
                if "openclaw" in combined:
                    stacks.append("OpenClaw")
                if "harness" in combined or "agent dlc" in combined or "compaction" in combined:
                    stacks.append("Harness")
                if "coze" in combined or "扣子" in combined:
                    stacks.append("Coze")
                if "dify" in combined:
                    stacks.append("Dify")
                if "vibecoding" in combined or "cursor" in combined:
                    stacks.append("VibeCoding")
                if not stacks:
                    stacks.append("工程底座")

                roles = []
                for r in ("FDE", "AI PM", "AI PMO", "AI QA", "AIOps"):
                    if r.lower() in role_proj.lower() or (r == "AI PM" and "`AI PM`" in role_proj):
                        roles.append(r)
                if not roles:
                    roles = ["FDE"]

                days.append(
                    {
                        "day": day_num,
                        "day_label": day_label,
                        "stage": current_stage,
                        "topic": topic,
                        "primer": primer,
                        "main": main,
                        "lab": lab,
                        "role_proj": role_proj,
                        "stacks": stacks,
                        "roles": roles,
                    }
                )
    return days


def build_portal() -> Path:
    blueprint = REPO_ROOT / "docs" / "00_COURSE_MASTER_BLUEPRINT.md"
    days = parse_70_days(blueprint)
    if len(days) != 70:
        raise RuntimeError(f"Expected 70 parsed days, got {len(days)}")

    days_json = json.dumps(days, ensure_ascii=False)

    stage1_days = [
        ("day01", "day01_fde_panorama_aipm_llm_api", "Day 01 · FDE全景、AI PRD与流式网关"),
        ("day02", "day02_transformer_vibecoding_pmo", "Day 02 · 注意力直觉、VibeCoding与AI PMO"),
        ("day03", "day03_prompt_structured_aiqa", "Day 03 · 自愈契约、防注入与AI QA门禁"),
        ("day04", "day04_fullstack_sse_aiops", "Day 04 · 前后端SSE与AIOps可观测底座"),
        ("day05", "day05_stage1_fde_poc_sprint", "Day 05 · Stage 1 72h PoC综合验收"),
    ]
    stage2_days = [
        ("day06", "day06_coze_dify_architecture", "Day 06 · Coze与Dify架构对比及统一网关"),
        ("day07", "day07_coze_workflow_plugin", "Day 07 · Coze自定义OpenAPI查单与追问"),
        ("day08", "day08_dify_chatflow_dsl_gitops", "Day 08 · Dify Chatflow DSL与GitOps校验"),
        ("day09", "day09_headless_bff_react_sse", "Day 09 · Headless BFF与React商品卡片"),
        ("day10", "day10_omniretail_guide_aftersale", "Day 10 · 零售导购与售后防薅状态机"),
        ("day11", "day11_loadtest_fallback_aiqa", "Day 11 · 令牌桶限流、百毫秒兜底与黄金QA"),
        ("day12", "day12_lowcode_to_procode_migration", "Day 12 · 低代码向Pro-Code平滑迁移评估"),
    ]

    def _render_day_cards(stage_dir: str, items: list[tuple[str, str, str]]) -> str:
        return "".join(
            f"""
        <div class="card day-deliverable">
          <div class="badge-row"><span class="badge blue">{did.upper()}</span><span class="badge green">已编译验收</span></div>
          <h4>{title}</h4>
          <img class="thumb-gif" src="../curriculum/{stage_dir}/{slug}/exports/{did}_lab_demo.gif" alt="{did} 实操 GIF" />
          <div class="link-grid">
            <a href="../curriculum/{stage_dir}/{slug}/exports/{did}_interactive.html" target="_blank">交互式HTML动画</a>
            <a href="../curriculum/{stage_dir}/{slug}/exports/{did}_slides.pptx" target="_blank">PPTX 课件</a>
            <a href="../curriculum/{stage_dir}/{slug}/exports/{did}_courseware.pdf" target="_blank">A4 PDF 讲义</a>
            <a href="../curriculum/{stage_dir}/{slug}/03_instructor_walkthrough.md" target="_blank">讲师带练笔记</a>
          </div>
        </div>
        """
            for did, slug, title in items
        )

    stage1_cards = _render_day_cards("stage01_foundation_fde_vibecoding", stage1_days)
    stage2_cards = _render_day_cards("stage02_lowcode_coze_dify", stage2_days)

    industries = [
        ("01_finsight_fde_platform", "金融风控与投研智能中枢 FinSight-FDE", "Stage 4", "★ 满血代码+5文档+E2E+GIF", "Hybrid RAG + Multi-Agent Harness + 8条合规红线 + HITL签批 + AIOps"),
        ("02_medpilot_fde_platform", "医疗辅助诊疗知识平台 MedPilot-FDE", "Stage 3", "FDE架构与PRD蓝图", "跨页PDF表格解析 + GraphRAG用药冲突 + PHI脱敏 + RAGAS忠实度"),
        ("03_omniretail_fde_platform", "零售电商全链路平台 OmniRetail-FDE", "Stage 2", "★ 满血代码+5文档+E2E+GIF", "Coze + Dify双编排 + Headless BFF商品卡 + 防薅状态机 + <100ms兜底"),
        ("04_indusops_fde_platform", "智能制造工业运维平台 IndusOps-FDE", "Stage 6", "FDE架构与PRD蓝图", "QLoRA/DPO/GRPO微调 + vLLM私有推理 + PLC时序诊断 + 数据飞轮"),
        ("05_lexguard_fde_platform", "法律合规审查守护平台 LexGuard-FDE", "Stage 5", "FDE架构与PRD蓝图", "OpenClaw飞书审批加固 + 5层Harness沙箱回滚 + 隐形白字注入防御"),
        ("06_eduforge_fde_platform", "教育自适应辅导平台 EduForge-FDE", "Stage 7", "FDE架构与PRD蓝图", "苏格拉底引导 + 防泄答案护栏 + 语义缓存智能路由降本65% + OTEL"),
        ("07_govbrain_fde_platform", "政企私有化知识中枢 GovBrain-FDE", "Stage 8", "FDE架构与PRD蓝图", "信创离线Air-Gapped + RBAC/ABAC密级隔离 + 公文格式与红线校对"),
    ]
    ind_cards = "".join(
        f"""
        <div class="card {'featured' if idx in (0, 2) else ''}">
          <div class="badge-row">
            <span class="badge {'amber' if idx in (0, 2) else 'slate'}">{stage}</span>
            <span class="badge {'green' if idx in (0, 2) else 'blue'}">{status}</span>
          </div>
          <h4>#{idx+1} · {name}</h4>
          <p class="muted">{stack}</p>
          <a class="btn-link" href="../projects/{folder}/README.md" target="_blank">查看架构与交付说明书 →</a>
        </div>
        """
        for idx, (folder, name, stage, status, stack) in enumerate(industries)
    )

    out_path = REPO_ROOT / "docs" / "course_portal.html"
    html_text = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>70天×8小时 AI大模型应用开发 + FDE 精品课程全景门户</title>
<style>
  :root {{
    --bg: #F4F6F9;
    --surface: #FFFFFF;
    --ink: #0F172A;
    --muted: #475569;
    --border: #E2E8F0;
    --cobalt: #1D4ED8;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: "Noto Sans CJK SC", "WenQuanYi Zen Hei", -apple-system, BlinkMacSystemFont, sans-serif;
    line-height: 1.65;
  }}
  header {{
    background: #0F172A;
    color: #fff;
    padding: 36px 24px;
    border-bottom: 4px solid var(--cobalt);
  }}
  .wrap {{ max-width: 1320px; margin: 0 auto; padding: 0 18px; }}
  header h1 {{ margin: 0 0 8px 0; font-size: 28px; }}
  header p {{ margin: 0; color: #CBD5E1; font-size: 15px; }}
  .stats-grid {{
    display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; margin-top: 22px;
  }}
  .stat-box {{
    background: #1E293B; border: 1px solid #334155; border-radius: 10px; padding: 14px;
  }}
  .stat-box strong {{ display: block; font-size: 24px; color: #60A5FA; }}
  .stat-box span {{ font-size: 12.5px; color: #CBD5E1; }}
  section {{ margin: 28px auto; }}
  h2.sec-title {{
    font-size: 20px; margin: 0 0 14px 0; padding-bottom: 8px; border-bottom: 2px solid var(--border);
  }}
  .grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }}
  .grid-2 {{ display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px; }}
  .card {{
    background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px;
  }}
  .card.featured {{ border: 2px solid var(--cobalt); background: #FAFCFF; }}
  .card h4 {{ margin: 8px 0 6px 0; font-size: 15.5px; }}
  .muted {{ color: var(--muted); font-size: 13px; margin: 0 0 10px 0; }}
  .badge-row {{ display: flex; gap: 6px; flex-wrap: wrap; }}
  .badge {{ font-size: 11px; font-weight: 700; padding: 2px 8px; border-radius: 5px; }}
  .badge.blue {{ background: #EFF6FF; color: #1D4ED8; }}
  .badge.green {{ background: #ECFDF5; color: #059669; }}
  .badge.amber {{ background: #FFFBEB; color: #B45309; }}
  .badge.slate {{ background: #F1F5F9; color: #475569; }}
  .thumb-gif {{ width: 100%; border-radius: 8px; border: 1px solid #CBD5E1; margin: 8px 0; }}
  .link-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 8px; }}
  .link-grid a, .btn-link {{
    display: inline-block; text-align: center; text-decoration: none; font-size: 12.5px; font-weight: 600;
    padding: 6px 8px; border-radius: 6px; background: #F8FAFC; color: var(--cobalt); border: 1px solid #CBD5E1;
  }}
  .link-grid a:hover, .btn-link:hover {{ background: var(--cobalt); color: #fff; border-color: var(--cobalt); }}
  .finsight-hero {{
    display: grid; grid-template-columns: 1.1fr 1fr; gap: 18px; align-items: center;
    background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 20px; margin-bottom: 16px;
  }}
  .filter-bar {{
    background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 14px;
    display: flex; flex-wrap: wrap; gap: 12px; align-items: center; margin-bottom: 14px;
  }}
  .filter-bar select, .filter-bar input {{
    padding: 7px 10px; border: 1px solid #CBD5E1; border-radius: 6px; font-size: 13px; background: #fff;
  }}
  table {{ width: 100%; border-collapse: collapse; background: var(--surface); border-radius: 10px; overflow: hidden; font-size: 13px; }}
  th, td {{ border: 1px solid var(--border); padding: 9px 10px; text-align: left; vertical-align: top; }}
  th {{ background: #F8FAFC; font-weight: 700; position: sticky; top: 0; }}
  @media (max-width: 960px) {{
    .stats-grid, .grid-3, .grid-2, .finsight-hero {{ grid-template-columns: 1fr; }}
  }}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <h1>70天 × 8小时 AI大模型应用开发 + FDE 精品课程全景门户</h1>
    <p>黑马线下面授超高标准 · 导引筑基 + 无缝衔接 + 讲师带练 + 多格式课件 + 4+1复合岗位 + 7大行业企业级平台</p>
    <div class="stats-grid">
      <div class="stat-box"><strong>70 天</strong><span>560 课时饱满面授设计</span></div>
      <div class="stat-box"><strong>9 大件/天</strong><span>导引/正课/带练/PPT/PDF/HTML/GIF</span></div>
      <div class="stat-box"><strong>8 大技术栈</strong><span>微调/RAG/Agent/OpenClaw/Harness/Coze/Dify/Vibe</span></div>
      <div class="stat-box"><strong>5 大岗位</strong><span>FDE / AI PM / AI PMO / AI QA / AIOps</span></div>
      <div class="stat-box"><strong>7 大行业</strong><span>企业级前后端分离交付平台</span></div>
    </div>
  </div>
</header>

<main class="wrap">
  <section>
    <h2 class="sec-title">一、已编译满血交付课节矩阵（Day 01 – Day 12 · Stage 01 &amp; Stage 02 全格式包）</h2>
    <h3 style="font-size:15.5px;color:#1D4ED8;margin:10px 0 8px 0;">Stage 01 · FDE 工程底座与 VibeCoding（Day 01 – Day 05）</h3>
    <div class="grid-3">
      {stage1_cards}
    </div>
    <h3 style="font-size:15.5px;color:#1D4ED8;margin:20px 0 8px 0;">Stage 02 · Coze（扣子）+ Dify 企业级低代码编排（Day 06 – Day 12）</h3>
    <div class="grid-3">
      {stage2_cards}
    </div>
  </section>

  <section>
    <h2 class="sec-title">二、已上线企业级前后端分离双标杆平台（#1 FinSight-FDE &amp; #3 OmniRetail-FDE 真机 E2E 实录）</h2>
    <div class="finsight-hero">
      <div>
        <img class="thumb-gif" src="../projects/01_finsight_fde_platform/exports/finsight_platform_demo.gif" alt="FinSight-FDE 企业级平台实操录屏" />
      </div>
      <div>
        <div class="badge-row"><span class="badge green">Playwright E2E 全工作台验收通过</span><span class="badge blue">React 18 + TS + AntD 5 + FastAPI</span></div>
        <h3 style="margin:10px 0 6px 0;">#1 · FinSight-FDE 金融风控与投研智能中枢</h3>
        <ul style="padding-left:18px;font-size:13.5px;color:#334155;">
          <li><strong>投研多智能体工作台</strong>：SSE 四阶段实时推演 + 点击 <code>[1]</code> 展开机构原文抽屉</li>
          <li><strong>合规风控审查 (HITL)</strong>：8 条金融红线高亮 + JWT/RBAC 风控官人工驳回/放行</li>
          <li><strong>Hybrid RAG 知识库</strong>：中文双粒度 BM25 + 向量余弦 + RRF 得分同屏对照</li>
          <li><strong>AI QA 黄金评测台</strong>：一键运行 8 场景金融回归集（忠实度/红线/防注入/防幻觉）</li>
          <li><strong>AIOps 可观测大盘</strong>：P95 延迟、Token 费用、审计日志与 Prometheus <code>/metrics</code></li>
        </ul>
        <a class="btn-link" href="../projects/01_finsight_fde_platform/README.md" target="_blank">打开 FinSight-FDE 工程启动手册 →</a>
      </div>
    </div>
    <div class="finsight-hero">
      <div>
        <img class="thumb-gif" src="../projects/03_omniretail_fde_platform/exports/omniretail_platform_demo.gif" alt="OmniRetail-FDE 企业级平台实操录屏" />
      </div>
      <div>
        <div class="badge-row"><span class="badge green">Playwright E2E 全工作台验收通过</span><span class="badge blue">Coze + Dify Headless BFF + FastAPI</span></div>
        <h3 style="margin:10px 0 6px 0;">#3 · OmniRetail-FDE 全渠道零售导购与售后风控平台</h3>
        <ul style="padding-left:18px;font-size:13.5px;color:#334155;">
          <li><strong>智能导购工作台</strong>：Dify/Coze 双引擎无缝切换 + BFF 注入真库 SKU 商品卡并加购</li>
          <li><strong>售后风控审批台 (HITL)</strong>：四态 FSM 状态机 + ¥20 防薅红线冻结转运营主管驳回</li>
          <li><strong>Dify DSL 治理台</strong>：GitOps 一键扫出明文 <code>sk-/app-</code> 密钥与图悬空边</li>
          <li><strong>Intent QA 评测室</strong>：一键运行 10 题电商黄金集（100% 防薅 / &gt;=93% 意图达标）</li>
          <li><strong>AIOps 运行监控台</strong>：TokenBucket 突发 429 压测、&lt;100ms 静态降级开关与 Prometheus</li>
        </ul>
        <a class="btn-link" href="../projects/03_omniretail_fde_platform/README.md" target="_blank">打开 OmniRetail-FDE 工程启动手册 →</a>
      </div>
    </div>
    <div class="grid-3">
      {ind_cards}
    </div>
  </section>

  <section>
    <h2 class="sec-title">三、70 天全景课表浏览器（支持按阶段、技术栈、岗位与关键字实时检索）</h2>
    <div class="filter-bar">
      <label>技术栈：
        <select id="f-stack">
          <option value="ALL">全部技术栈</option>
          <option value="VibeCoding">VibeCoding (Cursor)</option>
          <option value="Coze">Coze（扣子）</option>
          <option value="Dify">Dify</option>
          <option value="RAG">企业级 RAG / GraphRAG</option>
          <option value="Agent">Agent / LangGraph / MCP / A2A</option>
          <option value="OpenClaw">OpenClaw</option>
          <option value="Harness">Harness Engineering</option>
          <option value="微调与推理">微调与 vLLM/SGLang</option>
        </select>
      </label>
      <label>岗位能力：
        <select id="f-role">
          <option value="ALL">全部岗位技能</option>
          <option value="FDE">FDE（前置部署工程师）</option>
          <option value="AI PM">AI 产品经理</option>
          <option value="AI PMO">AI 项目管理</option>
          <option value="AI QA">AI 产品测试</option>
          <option value="AIOps">AIOps / LLMOps</option>
        </select>
      </label>
      <label>关键字：
        <input id="f-kw" type="text" placeholder="搜索 Day / 行业项目 / 知识点..." style="width:230px;" />
      </label>
      <span id="f-count" style="font-size:13px;font-weight:700;color:#1D4ED8;"></span>
    </div>

    <table>
      <thead>
        <tr>
          <th style="width:74px;">天数</th>
          <th style="width:200px;">每日主题与技术标签</th>
          <th style="width:230px;">09:00–10:30 导引课与衔接桥</th>
          <th style="width:250px;">10:40–16:30 正课精讲</th>
          <th style="width:210px;">16:30–18:00 讲师带练交付</th>
          <th style="width:140px;">岗位 &amp; 项目</th>
        </tr>
      </thead>
      <tbody id="days-tbody"></tbody>
    </table>
  </section>
</main>

<script>
(function(){{
  const allDays = {days_json};
  const elStack = document.getElementById("f-stack");
  const elRole = document.getElementById("f-role");
  const elKw = document.getElementById("f-kw");
  const elCount = document.getElementById("f-count");
  const tbody = document.getElementById("days-tbody");

  function render() {{
    const st = elStack.value;
    const rl = elRole.value;
    const kw = elKw.value.trim().toLowerCase();

    const filtered = allDays.filter(d => {{
      if (st !== "ALL" && !d.stacks.includes(st)) return false;
      if (rl !== "ALL" && !d.roles.includes(rl)) return false;
      if (kw) {{
        const blob = `${{d.day_label}} ${{d.stage}} ${{d.topic}} ${{d.primer}} ${{d.main}} ${{d.lab}} ${{d.role_proj}}`.toLowerCase();
        if (!blob.includes(kw)) return false;
      }}
      return true;
    }});

    elCount.textContent = `当前显示 ${{filtered.length}} / ${{allDays.length}} 天课程`;
    tbody.innerHTML = filtered.map(d => `
      <tr>
        <td><strong>${{d.day_label}}</strong></td>
        <td>
          <div><strong>${{d.topic}}</strong></div>
          <div style="margin-top:4px;">${{d.stacks.map(s => `<span class="badge blue" style="margin-right:4px;">${{s}}</span>`).join("")}}</div>
        </td>
        <td>${{d.primer}}</td>
        <td>${{d.main}}</td>
        <td>${{d.lab}}</td>
        <td>${{d.role_proj}}</td>
      </tr>
    `).join("");
  }}

  elStack.addEventListener("change", render);
  elRole.addEventListener("change", render);
  elKw.addEventListener("input", render);
  render();
}})();
</script>
</body>
</html>"""

    out_path.write_text(html_text, encoding="utf-8")
    print(f"Generated {out_path} with {len(days)} curriculum days.")
    return out_path


if __name__ == "__main__":
    build_portal()
