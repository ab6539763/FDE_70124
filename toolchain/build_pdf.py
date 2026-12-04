"""Build print-ready A4 PDF courseware handout via headless Google Chrome."""

from __future__ import annotations

import html
from pathlib import Path
import markdown
from playwright.sync_api import sync_playwright
from pygments.formatters import HtmlFormatter

from .course_schema import DayBundle


CHROME_PATH = "/usr/bin/google-chrome"


def _md_to_html(md_text: str) -> str:
    return markdown.markdown(
        md_text,
        extensions=["fenced_code", "tables", "codehilite", "nl2br"],
        extension_configs={"codehilite": {"guess_lang": False, "css_class": "codehilite"}},
    )


def build_pdf(bundle: DayBundle) -> Path:
    exports_dir = bundle.day_dir / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)
    out_path = exports_dir / f"{bundle.spec.day_id}_courseware.pdf"

    pygments_css = HtmlFormatter(style="friendly").get_style_defs(".codehilite")

    primer_html = _md_to_html(bundle.primer_md)
    main_html = _md_to_html(bundle.main_md)
    walkthrough_html = _md_to_html(bundle.walkthrough_md)
    lab_log_html = _md_to_html(bundle.lab_log_md)

    diagrams_html = "".join(
        f"""<div class="diag-box">
          <div class="diag-title">{html.escape(d.title)}</div>
          <div class="diag-cap">{html.escape(d.caption)}</div>
          <div class="diag-svg">{d.svg}</div>
        </div>"""
        for d in bundle.spec.diagrams
    )

    schedule_rows = "".join(
        f"""<tr>
          <td>{html.escape(s.time)}</td>
          <td>{html.escape(s.phase)}</td>
          <td><strong>{html.escape(s.topic)}</strong></td>
          <td>{html.escape(s.focus)}</td>
        </tr>"""
        for s in bundle.spec.schedule
    )

    roles_line = " / ".join(bundle.spec.roles_covered)
    stack_line = " · ".join(bundle.spec.tech_stack)

    html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<title>{html.escape(bundle.spec.day_id.upper())} · {html.escape(bundle.spec.title)}</title>
<style>
  @page {{
    size: A4;
    margin: 18mm 14mm 18mm 14mm;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "Noto Sans CJK SC", "WenQuanYi Zen Hei", sans-serif;
    color: #0F172A;
    font-size: 10.5pt;
    line-height: 1.65;
    margin: 0;
  }}
  .cover {{
    background: #0F172A;
    color: #FFFFFF;
    padding: 36px 32px;
    border-radius: 10px;
    border-left: 8px solid #2563EB;
    margin-bottom: 20px;
    page-break-after: always;
  }}
  .cover-tag {{
    display: inline-block;
    background: #2563EB;
    color: #fff;
    font-size: 9.5pt;
    font-weight: 700;
    padding: 4px 12px;
    border-radius: 5px;
  }}
  .cover h1 {{ font-size: 22pt; margin: 14px 0 8px 0; line-height: 1.3; }}
  .cover p {{ color: #CBD5E1; font-size: 11.5pt; margin: 0 0 18px 0; }}
  .cover-meta {{
    background: #1E293B;
    border-radius: 8px;
    padding: 14px 16px;
    font-size: 9.5pt;
    line-height: 1.8;
    color: #E2E8F0;
  }}
  .toc-box {{
    margin-top: 22px;
    background: #FFFFFF;
    color: #0F172A;
    border-radius: 8px;
    padding: 16px 20px;
  }}
  .toc-box h3 {{ margin: 0 0 8px 0; font-size: 12pt; color: #1D4ED8; }}
  .chapter {{ page-break-before: always; }}
  .chapter:first-of-type {{ page-break-before: auto; }}
  .chap-pill {{
    display: inline-block;
    font-size: 9pt;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 5px;
    background: #EFF6FF;
    color: #1D4ED8;
    margin-bottom: 6px;
  }}
  h1, h2 {{ color: #0F172A; border-bottom: 1.5px solid #E2E8F0; padding-bottom: 4px; margin-top: 16px; }}
  h3 {{ color: #1E293B; margin-top: 12px; }}
  table {{ width: 100%; border-collapse: collapse; margin: 10px 0; font-size: 9.5pt; break-inside: avoid; }}
  th, td {{ border: 1px solid #CBD5E1; padding: 6px 8px; text-align: left; }}
  th {{ background: #F1F5F9; font-weight: 700; }}
  blockquote {{
    margin: 10px 0;
    padding: 8px 12px;
    background: #EFF6FF;
    border-left: 4px solid #1D4ED8;
    color: #1E3A8A;
    break-inside: avoid;
  }}
  .codehilite {{
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 10px 12px;
    background: #F8FAFC;
    font-size: 8.8pt;
    line-height: 1.45;
    overflow-x: hidden;
    white-space: pre-wrap;
    word-break: break-word;
    break-inside: avoid;
    margin: 10px 0;
  }}
  .codehilite pre {{ margin: 0; white-space: pre-wrap; word-break: break-word; font-family: "DejaVu Sans Mono", monospace; }}
  .diag-box {{
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 10px 12px;
    margin: 12px 0;
    background: #FFFFFF;
    break-inside: avoid;
  }}
  .diag-title {{ font-weight: 700; font-size: 10.5pt; color: #0F172A; }}
  .diag-cap {{ font-size: 9pt; color: #64748B; margin-bottom: 6px; }}
  .diag-svg svg {{ width: 100%; height: auto; display: block; }}
  {pygments_css}
</style>
</head>
<body>
  <section class="cover">
    <span class="cover-tag">{html.escape(bundle.spec.day_id.upper())} · 8 小时线下精品面授讲义</span>
    <h1>{html.escape(bundle.spec.title)}</h1>
    <p>{html.escape(bundle.spec.subtitle)}</p>
    <div class="cover-meta">
      <div><strong>所属阶段：</strong>{html.escape(bundle.spec.stage)}</div>
      <div><strong>岗位能力覆盖：</strong>{html.escape(roles_line)}</div>
      <div><strong>核心技术栈：</strong>{html.escape(stack_line)}</div>
      <div><strong>行业项目关联：</strong>{html.escape(bundle.spec.industry_project or "阶段工程底座")}</div>
    </div>
    <div class="toc-box">
      <h3>今日 8 小时教学全流程目录</h3>
      <table>
        <thead><tr><th>时间</th><th>阶段</th><th>主题</th><th>聚焦点</th></tr></thead>
        <tbody>{schedule_rows}</tbody>
      </table>
    </div>
  </section>

  <section class="chapter">
    <span class="chap-pill">PART 1 · 09:00–10:30 基础知识导引课与衔接桥</span>
    {primer_html}
  </section>

  <section class="chapter">
    <span class="chap-pill">PART 2 · 架构图谱与原理图解</span>
    {diagrams_html}
  </section>

  <section class="chapter">
    <span class="chap-pill">PART 3 · 10:40–16:30 正课深度精讲</span>
    {main_html}
  </section>

  <section class="chapter">
    <span class="chap-pill">PART 4 · 16:30–18:00 讲师一步步带练笔记</span>
    {walkthrough_html}
  </section>

  <section class="chapter">
    <span class="chap-pill">PART 5 · 实操代码运行与测试验收记录</span>
    {lab_log_html}
  </section>
</body>
</html>"""

    header_tpl = (
        f'<div style="font-size:8px;color:#64748B;width:100%;padding:0 14mm;'
        f'display:flex;justify-content:space-between;font-family:Noto Sans CJK SC,sans-serif;">'
        f'<span>黑马超高标准 AI+FDE 70天实战营 · {html.escape(bundle.spec.day_id.upper())}</span>'
        f'<span>{html.escape(bundle.spec.title)}</span></div>'
    )
    footer_tpl = (
        '<div style="font-size:8px;color:#64748B;width:100%;padding:0 14mm;'
        'display:flex;justify-content:space-between;font-family:Noto Sans CJK SC,sans-serif;">'
        '<span>导引筑基 · 无缝衔接 · 工程落地 · 企业级交付</span>'
        '<span>第 <span class="pageNumber"></span> 页 / 共 <span class="totalPages"></span> 页</span></div>'
    )

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME_PATH,
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage"],
        )
        try:
            page = browser.new_page()
            page.set_content(html_doc, wait_until="load")
            page.evaluate("document.fonts ? document.fonts.ready : Promise.resolve()")
            page.pdf(
                path=str(out_path),
                format="A4",
                print_background=True,
                display_header_footer=True,
                header_template=header_tpl,
                footer_template=footer_tpl,
                margin={"top": "18mm", "bottom": "18mm", "left": "12mm", "right": "12mm"},
            )
            page.close()
        finally:
            browser.close()

    return out_path
