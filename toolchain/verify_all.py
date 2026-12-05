"""End-to-End Verification Script for All Deliverable Formats Across Stage 01-02 & Platforms."""

from __future__ import annotations

from pathlib import Path
from PIL import Image
from pptx import Presentation
from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parent.parent
CHROME_PATH = "/usr/bin/google-chrome"


def verify_all() -> None:
    stages = [
        ("stage01_foundation_fde_vibecoding", 5),
        ("stage02_lowcode_coze_dify", 7),
    ]
    day_dirs: list[Path] = []
    for st_name, expected_cnt in stages:
        st_dir = REPO_ROOT / "curriculum" / st_name
        found = sorted(
            p for p in st_dir.iterdir() if p.is_dir() and p.name.startswith("day") and (p / "exports").is_dir()
        )
        assert len(found) == expected_cnt, f"Expected {expected_cnt} days in {st_name}, found {len(found)}"
        day_dirs.extend(found)

    anim_triggers = {
        "day01": ("#d1-step", "#d1-stream-out"),
        "day02": ("#d2-step", "#d2-explain"),
        "day03": ("#d3-step", "#d3-code"),
        "day04": ("#d4-play", "#d4-log"),
        "day05": ("#d5-step", "#d5-log"),
        "day06": ("#d6-step", "#d6-status"),
        "day07": ("#d7-step", "#d7-status"),
        "day08": ("#d8-step", "#d8-code"),
        "day09": ("#d9-step", "#d9-log"),
        "day10": ("#d10-step", "#d10-status"),
        "day11": ("#d11-step", "#d11-log"),
        "day12": ("#d12-step", "#d12-status"),
    }

    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=CHROME_PATH,
            headless=True,
            args=["--no-sandbox", "--disable-dev-shm-usage"],
        )
        try:
            for ddir in day_dirs:
                did = ddir.name[:5]
                exp = ddir / "exports"

                # PPTX
                pptx_path = exp / f"{did}_slides.pptx"
                prs = Presentation(str(pptx_path))
                assert len(prs.slides) >= 18, f"{pptx_path.name} has < 18 slides"
                pics = sum(1 for s in prs.slides for sh in s.shapes if sh.shape_type == 13)
                assert pics >= 2, f"{pptx_path.name} has < 2 embedded PNG diagrams"
                notes_ok = all(
                    s.has_notes_slide and s.notes_slide.notes_text_frame.text.strip()
                    for s in prs.slides
                )
                assert notes_ok, f"{pptx_path.name} missing speaker notes"

                # PDF
                pdf_path = exp / f"{did}_courseware.pdf"
                pdf_bytes = pdf_path.read_bytes()
                assert pdf_bytes.startswith(b"%PDF-") and len(pdf_bytes) > 100_000, f"{pdf_path.name} invalid"

                # GIF
                gif_path = exp / f"{did}_lab_demo.gif"
                with Image.open(gif_path) as im:
                    n_frames = getattr(im, "n_frames", 1)
                assert n_frames >= 25 and gif_path.stat().st_size > 30_000, f"{gif_path.name} invalid"

                # HTML via Playwright Chrome
                html_path = exp / f"{did}_interactive.html"
                errs: list[str] = []
                page = browser.new_page(viewport={"width": 1280, "height": 800})
                page.on("pageerror", lambda e: errs.append(str(e)))
                page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                page.goto(f"file://{html_path}", wait_until="load")
                gif_loaded = page.evaluate(
                    "document.querySelector('.gif-box img').complete && document.querySelector('.gif-box img').naturalWidth > 0"
                )
                assert gif_loaded, f"{html_path.name} embedded GIF failed to load"

                btn_sel, out_sel = anim_triggers[did]
                before = page.locator(out_sel).inner_text()
                page.locator(btn_sel).click()
                page.wait_for_timeout(450)
                after = page.locator(out_sel).inner_text()
                assert before != after, f"{html_path.name} animation widget did not update on click"
                assert not errs, f"{html_path.name} JS errors: {errs}"
                page.close()

                print(
                    f"[PASS] {did.upper()}: PPTX({len(prs.slides)}p/{pics}img) | "
                    f"PDF({len(pdf_bytes)//1024}KB) | GIF({n_frames}f) | HTML(0 err, anim OK)"
                )

            # Verify course_portal.html
            portal = REPO_ROOT / "docs" / "course_portal.html"
            errs = []
            page = browser.new_page(viewport={"width": 1280, "height": 800})
            page.on("pageerror", lambda e: errs.append(str(e)))
            page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            page.goto(f"file://{portal}", wait_until="load")
            count_all = page.locator("#f-count").inner_text()
            assert "70 / 70" in count_all, f"Expected 70/70 days in portal, got {count_all}"
            page.select_option("#f-stack", "OpenClaw")
            count_oc = page.locator("#f-count").inner_text()
            assert count_oc != count_all, "Portal filter did not update table"
            imgs_ok = page.evaluate(
                "Array.from(document.querySelectorAll('img')).every(i => i.complete && i.naturalWidth > 0)"
            )
            assert imgs_ok, "One or more GIF thumbnails in course_portal.html failed to load"
            assert not errs, f"course_portal.html JS errors: {errs}"
            page.close()
            print(f"[PASS] Portal: 70 days verified, filter OK ({count_oc}), all GIF previews loaded, 0 JS errors")
        finally:
            browser.close()

    # Verify Enterprise Platform E2E GIFs (#1 FinSight-FDE & #3 OmniRetail-FDE)
    platform_gifs = [
        ("FinSight-FDE", REPO_ROOT / "projects" / "01_finsight_fde_platform" / "exports" / "finsight_platform_demo.gif", 20),
        ("OmniRetail-FDE", REPO_ROOT / "projects" / "03_omniretail_fde_platform" / "exports" / "omniretail_platform_demo.gif", 25),
    ]
    for label, gpath, min_frames in platform_gifs:
        with Image.open(gpath) as im:
            nf = getattr(im, "n_frames", 1)
        assert nf >= min_frames and gpath.stat().st_size > 30_000, f"Invalid {gpath}"
        print(f"[PASS] {label} GIF: {gpath.name} ({nf} frames, {gpath.stat().st_size // 1024} KB)")

    print("ALL VERIFICATION CHECKS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    verify_all()
