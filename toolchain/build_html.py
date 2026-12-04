"""Build self-contained interactive HTML courseware with slide presentation mode, diagrams, animations, and lab GIF."""

from __future__ import annotations

import html
import json
from pathlib import Path
import markdown
from pygments.formatters import HtmlFormatter

from .animations import render_animation_widget
from .course_schema import DayBundle


def _md_to_html(md_text: str) -> str:
    return markdown.markdown(
        md_text,
        extensions=["fenced_code", "tables", "codehilite", "nl2br"],
        extension_configs={"codehilite": {"guess_lang": False, "css_class": "codehilite"}},
    )


def _render_diagrams_gallery(bundle: DayBundle) -> str:
    if not bundle.spec.diagrams:
        return ""
    cards = []
    for diag in bundle.spec.diagrams:
        cards.append(
            f"""
            <div class="diagram-card">
              <div class="diagram-head">
                <strong>{html.escape(diag.title)}</strong>
                <span>{html.escape(diag.caption)}</span>
              </div>
              <div class="diagram-svg-wrap">{diag.svg}</div>
            </div>
            """
        )
    return '<section id="sec-diagrams" class="doc-section"><h2>架构图谱与原理图解</h2>' + "\n".join(cards) + "</section>"


def build_html(bundle: DayBundle) -> Path:
    exports_dir = bundle.day_dir / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)
    out_path = exports_dir / f"{bundle.spec.day_id}_interactive.html"

    pygments_css = HtmlFormatter(style="monokai").get_style_defs(".codehilite")

    primer_html = _md_to_html(bundle.primer_md)
    main_html = _md_to_html(bundle.main_md)
    walkthrough_html = _md_to_html(bundle.walkthrough_md)
    lab_log_html = _md_to_html(bundle.lab_log_md)

    anim_html = render_animation_widget(
        bundle.spec.animation.id,
        bundle.spec.animation.title,
        bundle.spec.animation.description,
    )
    diagrams_html = _render_diagrams_gallery(bundle)

    roles_badges = "".join(
        f'<span class="meta-pill role">{html.escape(r)}</span>'
        for r in bundle.spec.roles_covered
    )
    stack_badges = "".join(
        f'<span class="meta-pill stack">{html.escape(t)}</span>'
        for t in bundle.spec.tech_stack
    )

    schedule_rows = "".join(
        f"""<tr>
          <td class="mono">{html.escape(s.time)}</td>
          <td><span class="phase-tag">{html.escape(s.phase)}</span></td>
          <td><strong>{html.escape(s.topic)}</strong></td>
          <td>{html.escape(s.focus)}</td>
        </tr>"""
        for s in bundle.spec.schedule
    )

    slides_payload = json.dumps(
        [
            {
                "id": s.id,
                "layout": s.layout,
                "stage_tag": s.stage_tag,
                "title": s.title,
                "subtitle": s.subtitle,
                "bullets": s.bullets,
                "left_title": s.left_title,
                "left_bullets": s.left_bullets,
                "right_title": s.right_title,
                "right_bullets": s.right_bullets,
                "code": s.code,
                "code_notes": s.code_notes,
                "highlight_box": s.highlight_box,
                "speaker_notes": s.speaker_notes,
                "diagram_id": s.diagram_id,
            }
            for s in bundle.spec.slides
        ],
        ensure_ascii=False,
    )
    diagrams_payload = json.dumps(
        {d.id: d.svg for d in bundle.spec.diagrams},
        ensure_ascii=False,
    )

    gif_filename = f"{bundle.spec.day_id}_lab_demo.gif"

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{html.escape(bundle.spec.day_id.upper())} · {html.escape(bundle.spec.title)}</title>
<style>
  :root {{
    --bg: #F4F6F9;
    --surface: #FFFFFF;
    --ink: #0F172A;
    --ink-muted: #475569;
    --border: #E2E8F0;
    --cobalt: #1D4ED8;
    --cobalt-soft: #EFF6FF;
    --emerald: #059669;
    --emerald-soft: #ECFDF5;
    --amber: #D97706;
    --amber-soft: #FFFBEB;
  }}
  * {{ box-sizing: border-box; }}
  html {{ scroll-behavior: smooth; }}
  body {{
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: "Noto Sans CJK SC", "WenQuanYi Zen Hei", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    line-height: 1.72;
  }}
  .topbar {{
    position: sticky;
    top: 0;
    z-index: 50;
    background: rgba(255,255,255,0.96);
    backdrop-filter: blur(8px);
    border-bottom: 1px solid var(--border);
    padding: 10px 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
  }}
  .topbar-brand {{
    display: flex;
    align-items: center;
    gap: 12px;
    font-weight: 700;
    font-size: 15px;
    color: var(--ink);
  }}
  .day-chip {{
    background: var(--cobalt);
    color: #fff;
    padding: 3px 10px;
    border-radius: 6px;
    font-size: 12px;
    letter-spacing: 0.04em;
  }}
  .nav-links {{
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    align-items: center;
  }}
  .nav-links a {{
    text-decoration: none;
    color: var(--ink-muted);
    font-size: 13px;
    font-weight: 500;
    padding: 5px 10px;
    border-radius: 6px;
    transition: all 0.15s;
  }}
  .nav-links a:hover {{
    background: var(--cobalt-soft);
    color: var(--cobalt);
  }}
  .btn-deck {{
    background: #0F172A;
    color: #fff;
    border: none;
    border-radius: 7px;
    padding: 7px 14px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
  }}
  .btn-deck:hover {{ background: var(--cobalt); }}
  .layout {{
    max-width: 1360px;
    margin: 24px auto;
    padding: 0 20px;
    display: grid;
    grid-template-columns: 240px 1fr;
    gap: 24px;
    align-items: start;
  }}
  .sidebar {{
    position: sticky;
    top: 72px;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px;
  }}
  .sidebar h4 {{
    margin: 0 0 10px 0;
    font-size: 13px;
    text-transform: uppercase;
    color: var(--ink-muted);
    letter-spacing: 0.06em;
  }}
  .sidebar ul {{ list-style: none; padding: 0; margin: 0; }}
  .sidebar li {{ margin-bottom: 6px; }}
  .sidebar a {{
    display: block;
    text-decoration: none;
    color: #334155;
    font-size: 13px;
    padding: 6px 10px;
    border-radius: 6px;
  }}
  .sidebar a:hover {{ background: var(--cobalt-soft); color: var(--cobalt); }}
  .main-col {{ min-width: 0; display: flex; flex-direction: column; gap: 22px; }}
  .hero-card {{
    background: #0F172A;
    color: #fff;
    border-radius: 14px;
    padding: 28px 32px;
    border-left: 6px solid var(--cobalt);
  }}
  .hero-card h1 {{ margin: 8px 0 10px 0; font-size: 28px; line-height: 1.3; }}
  .hero-sub {{ color: #CBD5E1; font-size: 15px; margin: 0 0 16px 0; }}
  .meta-row {{ display: flex; flex-wrap: wrap; gap: 8px; }}
  .meta-pill {{
    font-size: 12px;
    padding: 3px 10px;
    border-radius: 999px;
    font-weight: 600;
  }}
  .meta-pill.role {{ background: rgba(16,185,129,0.2); color: #6EE7B7; }}
  .meta-pill.stack {{ background: rgba(59,130,246,0.2); color: #93C5FD; }}
  .doc-section, .anim-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 26px 30px;
  }}
  .doc-section h1, .doc-section h2 {{
    color: var(--ink);
    border-bottom: 2px solid #F1F5F9;
    padding-bottom: 8px;
    margin-top: 22px;
  }}
  .doc-section h2:first-child {{ margin-top: 0; }}
  .doc-section h3 {{ color: #1E293B; margin-top: 18px; }}
  .doc-section table {{
    width: 100%;
    border-collapse: collapse;
    margin: 14px 0;
    font-size: 14px;
  }}
  .doc-section th, .doc-section td {{
    border: 1px solid var(--border);
    padding: 9px 12px;
    text-align: left;
  }}
  .doc-section th {{ background: #F8FAFC; font-weight: 600; }}
  .doc-section blockquote {{
    margin: 14px 0;
    padding: 12px 16px;
    background: var(--cobalt-soft);
    border-left: 4px solid var(--cobalt);
    border-radius: 0 8px 8px 0;
    color: #1E3A8A;
  }}
  .section-banner {{
    display: inline-block;
    font-size: 12px;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 6px;
    margin-bottom: 8px;
  }}
  .banner-primer {{ background: var(--emerald-soft); color: var(--emerald); }}
  .banner-main {{ background: var(--cobalt-soft); color: var(--cobalt); }}
  .banner-walk {{ background: var(--amber-soft); color: var(--amber); }}
  .banner-lab {{ background: #EEF2FF; color: #4338CA; }}
  .codehilite {{
    position: relative;
    border-radius: 8px;
    padding: 14px 16px;
    overflow-x: auto;
    margin: 12px 0;
    font-size: 13px;
    line-height: 1.55;
  }}
  .codehilite pre {{ margin: 0; font-family: "DejaVu Sans Mono", Consolas, monospace; }}
  .copy-btn {{
    position: absolute;
    top: 8px;
    right: 8px;
    background: rgba(255,255,255,0.14);
    color: #E2E8F0;
    border: 1px solid rgba(255,255,255,0.2);
    border-radius: 5px;
    font-size: 11px;
    padding: 3px 8px;
    cursor: pointer;
  }}
  .copy-btn:hover {{ background: rgba(255,255,255,0.25); }}
  .diagram-card {{
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 14px;
    margin-bottom: 16px;
    background: #FAFCFF;
  }}
  .diagram-head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 10px; gap: 12px; flex-wrap: wrap; }}
  .diagram-head span {{ color: var(--ink-muted); font-size: 13px; }}
  .diagram-svg-wrap svg {{ width: 100%; height: auto; display: block; border-radius: 6px; background: #fff; }}
  .gif-box {{
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 14px;
    background: #0F172A;
    margin: 14px 0;
    text-align: center;
  }}
  .gif-box img {{ max-width: 100%; border-radius: 8px; border: 1px solid #334155; }}
  .gif-caption {{ color: #94A3B8; font-size: 12px; margin-top: 8px; }}
  .phase-tag {{
    display: inline-block;
    padding: 2px 8px;
    border-radius: 5px;
    font-size: 12px;
    background: #EFF6FF;
    color: #1D4ED8;
    font-weight: 600;
  }}
  .mono {{ font-family: "DejaVu Sans Mono", monospace; font-size: 13px; white-space: nowrap; }}
  /* Animation widget styles */
  .anim-header h3 {{ margin: 6px 0 4px 0; font-size: 20px; }}
  .anim-badge {{ background: #EEF2FF; color: #4338CA; font-size: 12px; font-weight: 700; padding: 3px 9px; border-radius: 6px; }}
  .anim-desc {{ color: var(--ink-muted); font-size: 14px; margin: 0 0 14px 0; }}
  .anim-controls {{
    display: flex; flex-wrap: wrap; gap: 12px; align-items: center; justify-content: space-between;
    background: #F8FAFC; border: 1px solid var(--border); border-radius: 8px; padding: 10px 14px; margin-bottom: 14px;
    font-size: 13px;
  }}
  .btn-group {{ display: flex; gap: 8px; }}
  .btn-primary {{ background: var(--cobalt); color: #fff; border: none; border-radius: 6px; padding: 6px 12px; font-size: 13px; font-weight: 600; cursor: pointer; }}
  .btn-ghost {{ background: #fff; color: var(--ink); border: 1px solid #CBD5E1; border-radius: 6px; padding: 6px 11px; font-size: 13px; cursor: pointer; }}
  .anim-grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }}
  .anim-panel {{ border: 1px solid var(--border); border-radius: 8px; padding: 12px; background: #fff; }}
  .panel-title {{ font-weight: 700; font-size: 13px; color: #334155; margin-bottom: 8px; }}
  .stage-pills {{ display: flex; flex-wrap: wrap; gap: 6px; }}
  .stage-pills span {{ font-size: 12px; padding: 4px 9px; border-radius: 6px; background: #F1F5F9; color: #64748B; border: 1px solid #E2E8F0; }}
  .stage-pills span.active {{ background: #EFF6FF; color: #1D4ED8; border-color: #2563EB; font-weight: 700; }}
  .stage-pills span.done {{ background: #ECFDF5; color: #059669; border-color: #10B981; }}
  .kpi-row {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-top: 10px; }}
  .kpi-box {{ background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 7px; padding: 8px; text-align: center; }}
  .kpi-box small {{ display: block; font-size: 11px; color: #64748B; }}
  .kpi-box strong {{ font-size: 15px; color: #0F172A; }}
  .stream-terminal {{
    background: #0F172A; color: #E2E8F0; font-family: "DejaVu Sans Mono", monospace;
    font-size: 12.5px; line-height: 1.6; padding: 12px; border-radius: 8px; min-height: 190px;
    white-space: pre-wrap; margin: 0;
  }}
  .token-row {{ display: flex; flex-wrap: wrap; gap: 6px; }}
  .tok-btn {{ padding: 4px 10px; border: 1px solid #CBD5E1; background: #F8FAFC; border-radius: 6px; cursor: pointer; font-size: 13px; }}
  .tok-btn.active {{ background: #1D4ED8; color: #fff; border-color: #1D4ED8; font-weight: 700; }}
  .hint-strip {{ background: #EFF6FF; border-left: 3px solid #2563EB; padding: 8px 12px; font-size: 13px; color: #1E3A8A; border-radius: 0 6px 6px 0; margin-top: 8px; }}
  .vibe-list {{ display: flex; flex-direction: column; gap: 8px; }}
  .vibe-item {{ padding: 8px 10px; border: 1px solid #E2E8F0; border-radius: 7px; font-size: 12.5px; background: #F8FAFC; }}
  .vibe-item strong {{ display: block; color: #0F172A; margin-bottom: 2px; }}
  .vibe-item.active {{ background: #ECFDF5; border-color: #059669; }}
  .sandbox-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }}
  .sb-card {{ border: 1px solid #E2E8F0; border-radius: 8px; padding: 10px; background: #F8FAFC; font-size: 12.5px; }}
  .sb-card.active {{ background: #EFF6FF; border-color: #2563EB; }}
  .sb-card.done {{ background: #ECFDF5; border-color: #10B981; }}
  .sb-card.warn {{ background: #FFFBEB; border-color: #D97706; }}
  .sb-top {{ display: flex; justify-content: space-between; font-size: 11px; color: #64748B; margin-bottom: 4px; }}
  .sb-title {{ font-weight: 700; color: #0F172A; margin-bottom: 4px; }}
  /* Slide presentation modal */
  .deck-overlay {{
    display: none; position: fixed; inset: 0; z-index: 200;
    background: #0F172A; color: #0F172A; flex-direction: column;
  }}
  .deck-overlay.open {{ display: flex; }}
  .deck-bar {{
    height: 52px; background: #1E293B; color: #F8FAFC; display: flex; align-items: center;
    justify-content: space-between; padding: 0 20px; font-size: 13px;
  }}
  .deck-stage {{
    flex: 1; display: flex; align-items: center; justify-content: center; padding: 20px; overflow: auto;
  }}
  .slide-frame {{
    width: min(1100px, 95vw); min-height: 580px; background: #FFFFFF; border-radius: 12px;
    padding: 32px 40px; box-shadow: 0 20px 50px rgba(0,0,0,0.45); display: flex; flex-direction: column; justify-content: space-between;
  }}
  .slide-notes {{
    background: #1E293B; color: #CBD5E1; padding: 10px 24px; font-size: 13px; border-top: 1px solid #334155;
  }}
  {pygments_css}
  @media (max-width: 960px) {{
    .layout {{ grid-template-columns: 1fr; }}
    .sidebar {{ display: none; }}
    .anim-grid-2, .sandbox-grid {{ grid-template-columns: 1fr; }}
  }}
</style>
</head>
<body>
<header class="topbar">
  <div class="topbar-brand">
    <span class="day-chip">{html.escape(bundle.spec.day_id.upper())}</span>
    <span>{html.escape(bundle.spec.title)}</span>
  </div>
  <nav class="nav-links">
    <a href="#sec-schedule">8h课表</a>
    <a href="#sec-primer">导引课</a>
    <a href="#sec-diagrams">架构图</a>
    <a href="#anim-lab">动画实验室</a>
    <a href="#sec-main">正课精讲</a>
    <a href="#sec-walk">讲师带练</a>
    <a href="#sec-lab">实操GIF</a>
    <button class="btn-deck" id="open-deck-btn">📽 幻灯片全屏播放 ({len(bundle.spec.slides)}页)</button>
  </nav>
</header>

<div class="layout">
  <aside class="sidebar">
    <h4>当日授课导航</h4>
    <ul>
      <li><a href="#sec-schedule">1. 8小时课表与目标</a></li>
      <li><a href="#sec-primer">2. 课前基础知识导引</a></li>
      <li><a href="#sec-diagrams">3. 核心架构 SVG 图解</a></li>
      <li><a href="#anim-lab">4. 互动动画实验室</a></li>
      <li><a href="#sec-main">5. 正课深度精讲</a></li>
      <li><a href="#sec-walk">6. 讲师一步步带练</a></li>
      <li><a href="#sec-lab">7. 代码实操与真机 GIF</a></li>
    </ul>
  </aside>

  <main class="main-col">
    <section class="hero-card">
      <div style="font-size:12px;color:#93C5FD;font-weight:700;">{html.escape(bundle.spec.stage)} · {bundle.spec.duration_hours} 小时满配实战课</div>
      <h1>{html.escape(bundle.spec.title)}</h1>
      <p class="hero-sub">{html.escape(bundle.spec.subtitle)}</p>
      <div class="meta-row">
        {roles_badges}
        {stack_badges}
      </div>
    </section>

    <section id="sec-schedule" class="doc-section">
      <h2>每日 8 小时授课时间盒与无缝衔接地图</h2>
      <table>
        <thead><tr><th>时间段</th><th>教学阶段</th><th>核心模块</th><th>衔接与交付聚焦</th></tr></thead>
        <tbody>{schedule_rows}</tbody>
      </table>
    </section>

    <section id="sec-primer" class="doc-section">
      <span class="section-banner banner-primer">09:00 – 10:30 · 课前导引与无缝衔接桥</span>
      {primer_html}
    </section>

    {diagrams_html}
    {anim_html}

    <section id="sec-main" class="doc-section">
      <span class="section-banner banner-main">10:40 – 16:30 · 正课精讲与岗位实战</span>
      {main_html}
    </section>

    <section id="sec-walk" class="doc-section">
      <span class="section-banner banner-walk">16:30 – 18:00 · 讲师一步一步带练笔记</span>
      {walkthrough_html}
    </section>

    <section id="sec-lab" class="doc-section">
      <span class="section-banner banner-lab">实操演练录屏 GIF & 终端运行记录</span>
      <div class="gif-box">
        <img src="./{gif_filename}" alt="{html.escape(bundle.spec.day_id)} 代码实操录制 GIF" />
        <div class="gif-caption">真实执行 {html.escape(bundle.spec.day_id)} 源码与 Pytest 测试用例录制 · {html.escape(gif_filename)}</div>
      </div>
      {lab_log_html}
    </section>
  </main>
</div>

<div class="deck-overlay" id="deck-overlay">
  <div class="deck-bar">
    <div><strong>{html.escape(bundle.spec.day_id.upper())}</strong> · <span id="deck-counter">1 / {len(bundle.spec.slides)}</span></div>
    <div style="display:flex;gap:8px;">
      <button class="btn-ghost" id="deck-prev">← 上一页</button>
      <button class="btn-primary" id="deck-next">下一页 →</button>
      <button class="btn-ghost" id="deck-close">退出 (ESC)</button>
    </div>
  </div>
  <div class="deck-stage">
    <div class="slide-frame" id="deck-card"></div>
  </div>
  <div class="slide-notes" id="deck-notes"></div>
</div>

<script>
(function(){{
  // Add copy buttons to all code blocks
  document.querySelectorAll(".codehilite").forEach(block => {{
    const btn = document.createElement("button");
    btn.className = "copy-btn";
    btn.textContent = "复制代码";
    btn.onclick = () => {{
      const txt = block.querySelector("pre") ? block.querySelector("pre").innerText : block.innerText;
      if (navigator.clipboard) navigator.clipboard.writeText(txt);
      btn.textContent = "已复制 ✓";
      setTimeout(() => btn.textContent = "复制代码", 1400);
    }};
    block.appendChild(btn);
  }});

  // Slide Deck Mode
  const slides = {slides_payload};
  const diagrams = {diagrams_payload};
  let cur = 0;
  const overlay = document.getElementById("deck-overlay");
  const card = document.getElementById("deck-card");
  const notes = document.getElementById("deck-notes");
  const counter = document.getElementById("deck-counter");

  function renderSlide() {{
    const s = slides[cur];
    counter.textContent = `${{cur + 1}} / ${{slides.length}} · [${{s.stage_tag}}]`;
    let htmlBody = `<div style="font-size:12px;color:#1D4ED8;font-weight:700;">${{s.stage_tag}}</div>`
      + `<h2 style="margin:6px 0 4px 0;font-size:26px;">${{s.title}}</h2>`
      + `<p style="color:#64748B;margin:0 0 16px 0;font-size:14px;">${{s.subtitle || ""}}</p>`;
    if (s.diagram_id && diagrams[s.diagram_id]) {{
      htmlBody += `<div style="display:grid;grid-template-columns:1.35fr 1fr;gap:18px;align-items:center;">`
        + `<div style="border:1px solid #E2E8F0;border-radius:8px;padding:8px;">${{diagrams[s.diagram_id]}}</div>`
        + `<ul>${{(s.bullets || []).map(b => `<li style="margin-bottom:8px;">${{b}}</li>`).join("")}}</ul></div>`;
    }} else if (s.left_bullets && s.left_bullets.length) {{
      htmlBody += `<div style="display:grid;grid-template-columns:1fr 1fr;gap:18px;">`
        + `<div style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:8px;padding:16px;"><h4>${{s.left_title}}</h4><ul>${{s.left_bullets.map(b=>`<li>${{b}}</li>`).join("")}}</ul></div>`
        + `<div style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:8px;padding:16px;"><h4>${{s.right_title}}</h4><ul>${{(s.right_bullets||[]).map(b=>`<li>${{b}}</li>`).join("")}}</ul></div></div>`;
    }} else if (s.code) {{
      htmlBody += `<pre style="background:#0F172A;color:#E2E8F0;padding:16px;border-radius:8px;overflow:auto;font-size:12.5px;">${{s.code.replace(/</g,"&lt;")}}</pre>`;
    }} else {{
      htmlBody += `<ul style="font-size:16px;line-height:1.9;">${{(s.bullets || []).map(b => `<li>${{b}}</li>`).join("")}}</ul>`;
    }}
    if (s.highlight_box) {{
      htmlBody += `<div style="margin-top:14px;padding:10px 14px;background:#FFFBEB;border-left:4px solid #D97706;border-radius:0 6px 6px 0;font-size:13.5px;">${{s.highlight_box}}</div>`;
    }}
    card.innerHTML = htmlBody;
    notes.textContent = "讲师备注：" + (s.speaker_notes || "结合课堂实操进行演示讲解。");
  }}

  document.getElementById("open-deck-btn").onclick = () => {{ overlay.classList.add("open"); renderSlide(); }};
  document.getElementById("deck-close").onclick = () => overlay.classList.remove("open");
  document.getElementById("deck-prev").onclick = () => {{ if (cur > 0) {{ cur--; renderSlide(); }} }};
  document.getElementById("deck-next").onclick = () => {{ if (cur < slides.length - 1) {{ cur++; renderSlide(); }} }};
  document.addEventListener("keydown", e => {{
    if (!overlay.classList.contains("open")) return;
    if (e.key === "Escape") overlay.classList.remove("open");
    if (e.key === "ArrowLeft" && cur > 0) {{ cur--; renderSlide(); }}
    if (e.key === "ArrowRight" && cur < slides.length - 1) {{ cur++; renderSlide(); }}
  }});
}})();
</script>
</body>
</html>"""

    out_path.write_text(doc, encoding="utf-8")
    return out_path
