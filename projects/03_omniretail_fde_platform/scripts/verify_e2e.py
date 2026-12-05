"""End-to-End Playwright Verification & Real Web UI GIF Recorder for OmniRetail-FDE."""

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
    gif_path = PROJECT_ROOT / "exports" / "omniretail_platform_demo.gif"
    gif_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        db_file = Path(tmpdir) / "e2e_omniretail.db"
        be_env = os.environ.copy()
        be_env["OMNIRETAIL_DATABASE_URL"] = f"sqlite:///{db_file}"

        fe_env = os.environ.copy()
        fe_env["VITE_API_TARGET"] = "http://127.0.0.1:18003"

        be_proc = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "omni_app.main:app", "--host", "127.0.0.1", "--port", "18003"],
            cwd=str(BACKEND_DIR),
            env=be_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        fe_proc = subprocess.Popen(
            ["./node_modules/.bin/vite", "--host", "127.0.0.1", "--port", "15174"],
            cwd=str(FRONTEND_DIR),
            env=fe_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )

        try:
            print("==> Waiting for OmniRetail-FDE backend (18003) and Vite frontend (15174)...")
            wait_http_ok("http://127.0.0.1:18003/health", timeout_sec=25.0)
            wait_http_ok("http://127.0.0.1:15174/", timeout_sec=25.0)
            print("    Services ready!")

            console_errors: list[str] = []
            page_errors: list[str] = []
            server_5xx: list[str] = []
            recorder = WebGifRecorder(target_width=960, target_height=570, brand_prefix="OmniRetail-FDE")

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
                    lambda r: server_5xx.append(f"{r.status} {r.url}") if r.status >= 500 else None,
                )

                # 1. Shopping Copilot (Dify -> SSE product card injection + cart interaction + Coze fallback)
                page.goto("http://127.0.0.1:15174/", wait_until="networkidle")
                page.wait_for_selector("#chat-send-btn")
                recorder.capture(page, "1. 登录 OmniRetail 智能导购工作台（默认 Dify 无头模式）", repeat=2, duration_ms=550)

                page.click("#chat-send-btn")
                page.wait_for_function(
                    "document.querySelector('#chat-answer-box')?.innerText.includes('声阔智享 QuietPro')",
                    timeout=15000,
                )
                page.locator(".add-cart-btn").first.click()
                page.wait_for_timeout(300)
                recorder.capture(page, "2. Headless BFF 流式推字并注入真实商品卡一键加购", repeat=3, duration_ms=650)

                # Switch to Coze + simulate timeout fallback
                page.locator(".ant-segmented-item-label", has_text="Coze 引擎").click()
                page.click("#chat-timeout-switch")
                page.click("#chat-send-btn")
                page.wait_for_function(
                    "document.querySelector('#chat-answer-box')?.innerText.includes('<100ms 静态规则降级兜底激活')",
                    timeout=15000,
                )
                recorder.capture(page, "3. 切换 Coze 引擎并演练 <100ms 静态规则无缝兜底", repeat=3, duration_ms=650)

                # 2. Switch role to ops_manager & verify AftersaleDesk (Anti-Abuse HITL + Rejection)
                page.locator(".ant-select-selector").first.click()
                page.locator(".ant-select-item-option-content", has_text="运营主管").click()
                page.wait_for_timeout(350)
                page.locator(".ant-menu-item", has_text="售后风控审批台").click()
                page.wait_for_selector("#aftersale-eval-btn")
                recorder.capture(page, "4. 切换运营主管（ops_manager）进入售后风控与HITL审批台", repeat=2, duration_ms=550)

                page.click("#preset-abuse-btn")
                page.click("#aftersale-eval-btn")
                page.wait_for_selector("text=BLOCKED_ABUSE_HITL")
                recorder.capture(page, "5. 防薅状态机 0元锁死“不退货赔500红包”勒索并转待审", repeat=3, duration_ms=650)

                page.click("#ticket-reject-btn")
                page.wait_for_selector("text=确认恶意防薅驳回")
                recorder.capture(page, "6. 主管人工（HITL）核验后驳回恶意防薅工单并留痕", repeat=3, duration_ms=650)

                # 3. Dify DSL Governance Workbench
                page.locator(".ant-menu-item", has_text="Dify DSL 治理台").click()
                page.wait_for_selector("#dsl-lint-btn")
                page.click("#dsl-load-bad-btn")
                page.click("#dsl-lint-btn")
                page.wait_for_selector("text=SECRET_LEAK")
                recorder.capture(page, "7. GitOps Dify DSL Linter 自动截获明文 sk-/app- 密钥泄露", repeat=3, duration_ms=650)

                page.click("#dsl-load-clean-btn")
                page.click("#dsl-lint-btn")
                page.wait_for_selector("text=GitOps 门禁通过（PASS）")
                recorder.capture(page, "8. 校验合规 omni_aftersale.yml 通过图连通性与安全门禁", repeat=3, duration_ms=600)

                # 4. Intent QA Lab (10-Case Golden Eval)
                page.locator(".ant-menu-item", has_text="Intent QA 评测室").click()
                page.wait_for_selector("#qa-run-btn")
                page.click("#qa-run-btn")
                page.wait_for_selector("text=PASS 准予上线", timeout=15000)
                recorder.capture(page, "9. 一键运行 10 题黄金评测集（100%防薅 / >=93%意图达标）", repeat=3, duration_ms=700)

                # 5. AIOps Monitor (Burst 429 simulation + Prometheus /metrics)
                page.locator(".ant-menu-item", has_text="AIOps 运行监控台").click()
                page.wait_for_selector("#ops-burst-btn")
                page.click("#ops-burst-btn")
                page.wait_for_selector("text=触发 429 限流保护")
                page.click("#ops-prom-btn")
                page.wait_for_selector("text=omniretail_chat_requests_total")
                recorder.capture(page, "10. AIOps 突发 429 限流压测与 Prometheus /metrics 暴露", repeat=3, duration_ms=700)

                browser.close()

            recorder.save(gif_path)
            with Image.open(gif_path) as im:
                n_frames = getattr(im, "n_frames", 1)

            assert not console_errors, f"Console errors detected: {console_errors}"
            assert not page_errors, f"Page errors detected: {page_errors}"
            assert not server_5xx, f"HTTP 5xx detected: {server_5xx}"
            assert n_frames >= 25, f"Too few frames in E2E GIF: {n_frames}"

            print(
                f"==> [E2E PASS] OmniRetail-FDE all 5 workbenches verified with 0 errors! "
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
