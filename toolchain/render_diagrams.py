"""Render inline SVG architecture diagrams to 2x Retina PNGs via headless Chrome."""

from __future__ import annotations

from pathlib import Path
from playwright.sync_api import sync_playwright

from .course_schema import DayBundle


CHROME_PATH = "/usr/bin/google-chrome"


def render_diagrams(bundle: DayBundle) -> dict[str, Path]:
    """Render all SVG diagrams in bundle.spec.diagrams to exports/assets/<id>.png."""
    assets_dir = bundle.day_dir / "exports" / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    rendered: dict[str, Path] = {}

    if not bundle.spec.diagrams:
        return rendered

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME_PATH,
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage"],
        )
        try:
            for diag in bundle.spec.diagrams:
                out_path = assets_dir / f"{diag.id}.png"
                html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {diag.width}px;
    height: {diag.height}px;
    background: #FFFFFF;
    font-family: "Noto Sans CJK SC", "WenQuanYi Zen Hei", "PingFang SC", "Microsoft YaHei", sans-serif;
    overflow: hidden;
  }}
  #wrap {{
    width: {diag.width}px;
    height: {diag.height}px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #FFFFFF;
  }}
  svg {{
    width: 100%;
    height: 100%;
    font-family: "Noto Sans CJK SC", "WenQuanYi Zen Hei", sans-serif;
  }}
</style>
</head>
<body>
  <div id="wrap">{diag.svg}</div>
</body>
</html>"""
                page = browser.new_page(
                    viewport={"width": diag.width, "height": diag.height},
                    device_scale_factor=2,
                )
                page.set_content(html_doc, wait_until="load")
                page.evaluate("document.fonts ? document.fonts.ready : Promise.resolve()")
                page.locator("#wrap").screenshot(path=str(out_path))
                page.close()
                rendered[diag.id] = out_path
        finally:
            browser.close()

    return rendered
