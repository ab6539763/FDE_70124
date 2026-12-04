"""End-to-End Playwright Verification & Real Web UI GIF Recorder for FinSight-FDE."""

from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import urllib.request
from PIL import Image
from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from toolchain.record_web_gif import WebGifRecorder


PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = PROJECT_ROOT / "backend"
FRONTEND_DIR = PROJECT_ROOT / "frontend"
CHROME_PATH = "/usr/bin/google-chrome"


def wait_http_ok(url: str, timeout_sec: float = 30.0) -> None:
    deadline = time.time() + timeout_sec
    last_err: Exception | None = None
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2.0) as resp:
                if resp.status == 200:
                    return
        except Exception as exc:
            last_err = exc
        time.sleep(0.4)
    raise RuntimeError(f"Service did not become ready at {url}: {last_err}")


def main() -> int:
    gif_path = PROJECT_ROOT / "exports" / "finsight_platform_demo.gif"
    gif_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        db_file = Path(tmpdir) / "e2e_finsight.db"
        be_env = os.environ.copy()
        be_env["DATABASE_URL"] = f"sqlite:///{db_file}"
        be_env["LLM_MODE"] = "demo"

        fe_env = os.environ.copy()
        fe_env["VITE_API_TARGET"] = "http://127.0.0.1:18000"

        be_proc = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "18000"],
            cwd=str(BACKEND_DIR),
            env=be_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        fe_proc = subprocess.Popen(
            ["./node_modules/.bin/vite", "--host", "127.0.0.1", "--port", "15173"],
            cwd=str(FRONTEND_DIR),
            env=fe_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )

        try:
            print("==> Waiting for FinSight-FDE backend (18000) and Vite frontend (15173)...")
            wait_http_ok("http://127.0.0.1:18000/health", timeout_sec=25.0)
            wait_http_ok("http://127.0.0.1:15173/", timeout_sec=25.0)
            print("    Services ready!")

            console_errors: list[str] = []
            page_errors: list[str] = []
            server_5xx: list[str] = []
            recorder = WebGifRecorder(target_width=960, target_height=570)

            with sync_playwright() as p:
                browser = p.chromium.launch(
                    executable_path=CHROME_PATH,
                    headless=True,
                    args=["--no-sandbox", "--disable-dev-shm-usage"],
                )
                page = browser.new_page(viewport={"width": 1280, "height": 760})
                page.on(
                    "console",
                    lambda m: console_errors.append(m.text) if m.type == "error" else None,
                )
                page.on("pageerror", lambda err: page_errors.append(str(err)))
                page.on(
                    "response",
                    lambda r: server_5xx.append(f"{r.status} {r.url}")
                    if r.status >= 500
                    else None,
                )

                # 1. Research Workbench
                page.goto("http://127.0.0.1:15173/", wait_until="networkidle")
                page.wait_for_selector("#research-submit-btn")
                recorder.capture(page, "1. 登录金融工作台并准备发起投研多智能体推演", repeat=2, duration_ms=550)

                page.click("#research-submit-btn")
                page.wait_for_function(
                    "document.querySelector('#research-answer-box')?.innerText.includes('4180.6')",
                    timeout=15000,
                )
                recorder.capture(page, "2. SSE 实时完成 4 阶段推演并抽取确定性财务指标", repeat=3, duration_ms=650)

                # Click citation chip to open drawer
                page.locator(".citation-chip").first.click()
                page.wait_for_selector("text=引文原文溯源详情")
                recorder.capture(page, "3. 点击 [1] 引文角标展开右侧机构原文溯源抽屉", repeat=3, duration_ms=650)
                page.keyboard.press("Escape")
                page.wait_for_timeout(500)

                # 2. Switch role to risk_officer & open Risk Audit Center
                page.locator(".ant-select-selector").first.click()
                page.locator(".ant-select-item-option-content", has_text="合规风控官").click()
                page.wait_for_timeout(300)
                page.locator(".ant-menu-item", has_text="合规风控审查").click()
                page.wait_for_selector("#risk-scan-btn")
                recorder.capture(page, "4. 切换风控官角色并进入合规红线审查中心", repeat=2, duration_ms=500)

                page.click("#risk-scan-btn")
                page.wait_for_selector("text=FIN-RL-01")
                recorder.capture(page, "5. 扫描研报草稿成功命中保本承诺等 HIGH 级红线", repeat=3, duration_ms=650)

                page.click("#risk-reject-btn")
                page.wait_for_selector("text=确认签批")
                page.locator("button", has_text="确认签批").click()
                page.wait_for_selector("text=HITL 状态：REJECTED")
                recorder.capture(page, "6. 风控官执行 HITL 人工复核驳回并留痕入库", repeat=3, duration_ms=650)

                # 3. Hybrid RAG Knowledge Studio
                page.locator(".ant-menu-item", has_text="Hybrid RAG 知识库").click()
                page.wait_for_selector("#rag-search-input")
                page.fill("#rag-search-input", "CoWoS 先进封装 国产算力")
                page.click("#rag-search-btn")
                page.wait_for_selector("text=2026 半导体先进封装")
                recorder.capture(page, "7. Hybrid RAG 实验室横向对比 BM25/Vector/RRF 得分", repeat=3, duration_ms=650)

                # 4. AI QA Golden Eval Lab
                page.locator(".ant-menu-item", has_text="AI QA 黄金评测台").click()
                page.wait_for_selector("#eval-run-btn")
                page.click("#eval-run-btn")
                page.wait_for_selector("text=PASS 批准发布上线", timeout=15000)
                recorder.capture(page, "8. 一键运行 8 场景金融黄金评测集全量 PASS 放行", repeat=3, duration_ms=700)

                # 5. AIOps Monitor
                page.locator(".ant-menu-item", has_text="AIOps 可观测大盘").click()
                page.wait_for_selector("#ops-refresh-btn")
                page.click("#ops-refresh-btn")
                page.wait_for_timeout(400)
                recorder.capture(page, "9. AIOps 实时延迟/Token/护栏大盘与全链路 Trace 审计", repeat=3, duration_ms=650)

                page.click("#ops-prom-btn")
                page.wait_for_selector("text=finsight_requests_total")
                recorder.capture(page, "10. 查验标准 Prometheus /metrics 原始监控暴露", repeat=3, duration_ms=700)

                browser.close()

            recorder.save(gif_path)
            with Image.open(gif_path) as im:
                n_frames = getattr(im, "n_frames", 1)

            assert not console_errors, f"Console errors detected: {console_errors}"
            assert not page_errors, f"Page errors detected: {page_errors}"
            assert not server_5xx, f"HTTP 5xx detected: {server_5xx}"
            assert n_frames >= 20, f"Too few frames in E2E GIF: {n_frames}"

            print(
                f"==> [E2E PASS] All 5 workbenches verified with 0 errors! "
                f"GIF={gif_path.name} ({n_frames} frames, {gif_path.stat().st_size // 1024} KB)"
            )
            return 0
        finally:
            for proc in (fe_proc, be_proc):
                if proc.poll() is None:
                    proc.terminate()
                    try:
                        proc.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        proc.kill()


if __name__ == "__main__":
    raise SystemExit(main())
