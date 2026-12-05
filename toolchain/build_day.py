"""CLI entry point to compile and validate single or Stage-1 curriculum days."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from PIL import Image
from pptx import Presentation

from toolchain.build_html import build_html
from toolchain.build_pdf import build_pdf
from toolchain.build_pptx import build_pptx
from toolchain.course_schema import load_day_bundle
from toolchain.record_gif import record_lab_gif
from toolchain.render_diagrams import render_diagrams


REPO_ROOT = Path(__file__).resolve().parent.parent


def find_day_dir(day_num: int) -> Path:
    prefix = f"day{day_num:02d}_"
    curriculum_dir = REPO_ROOT / "curriculum"
    for p in curriculum_dir.rglob("*"):
        if p.is_dir() and p.name.startswith(prefix) and (p / "deck_spec.yaml").exists():
            return p
    raise FileNotFoundError(f"Could not find curriculum directory for day {day_num:02d}")


def verify_exports(day_dir: Path, day_id: str) -> dict[str, str]:
    exports = day_dir / "exports"
    pptx_path = exports / f"{day_id}_slides.pptx"
    pdf_path = exports / f"{day_id}_courseware.pdf"
    html_path = exports / f"{day_id}_interactive.html"
    gif_path = exports / f"{day_id}_lab_demo.gif"

    # 1. Verify PPTX
    prs = Presentation(str(pptx_path))
    slide_count = len(prs.slides)
    if slide_count < 16:
        raise AssertionError(f"{pptx_path.name} has only {slide_count} slides (< 16)")
    notes_count = sum(
        1 for s in prs.slides if s.has_notes_slide and s.notes_slide.notes_text_frame.text.strip()
    )
    if notes_count != slide_count:
        raise AssertionError(f"{pptx_path.name} missing speaker notes on some slides ({notes_count}/{slide_count})")

    # 2. Verify PDF
    pdf_bytes = pdf_path.read_bytes()
    if not pdf_bytes.startswith(b"%PDF-") or len(pdf_bytes) < 50_000:
        raise AssertionError(f"{pdf_path.name} invalid or too small ({len(pdf_bytes)} bytes)")

    # 3. Verify HTML
    html_text = html_path.read_text(encoding="utf-8")
    if len(html_text) < 5_000 or gif_path.name not in html_text:
        raise AssertionError(f"{html_path.name} missing expected content or GIF reference")

    # 4. Verify GIF
    with Image.open(gif_path) as im:
        n_frames = getattr(im, "n_frames", 1)
        if n_frames < 20:
            raise AssertionError(f"{gif_path.name} has too few frames: {n_frames}")

    return {
        "pptx": f"{pptx_path.name} ({slide_count} slides, {pptx_path.stat().st_size // 1024} KB)",
        "pdf": f"{pdf_path.name} ({pdf_path.stat().st_size // 1024} KB)",
        "html": f"{html_path.name} ({html_path.stat().st_size // 1024} KB)",
        "gif": f"{gif_path.name} ({n_frames} frames, {gif_path.stat().st_size // 1024} KB)",
    }


def build_single_day(day_num: int) -> None:
    day_dir = find_day_dir(day_num)
    print(f"==> Building Day {day_num:02d}: {day_dir.relative_to(REPO_ROOT)}")
    bundle = load_day_bundle(day_dir)

    diagrams = render_diagrams(bundle)
    print(f"    [1/5] Rendered {len(diagrams)} Retina PNG diagrams")

    gif_path = record_lab_gif(bundle)
    print(f"    [2/5] Recorded real-execution lab GIF -> {gif_path.name}")

    pptx_path = build_pptx(bundle, diagrams)
    print(f"    [3/5] Built PPTX deck -> {pptx_path.name}")

    html_path = build_html(bundle)
    print(f"    [4/5] Built interactive HTML -> {html_path.name}")

    pdf_path = build_pdf(bundle)
    print(f"    [5/5] Built A4 PDF handout -> {pdf_path.name}")

    summary = verify_exports(day_dir, bundle.spec.day_id)
    print(f"    [OK] Verified: {summary}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compile FDE curriculum days to PPTX/PDF/HTML/GIF.")
    parser.add_argument("--day", type=int, nargs="*", help="Day numbers to compile (e.g. --day 1 2)")
    parser.add_argument("--all-stage1", action="store_true", help="Build and verify Day 01 through Day 05")
    parser.add_argument("--all-stage2", action="store_true", help="Build and verify Day 06 through Day 12")
    args = parser.parse_args(argv)

    days: list[int] = []
    if args.all_stage1:
        days = [1, 2, 3, 4, 5]
    elif args.all_stage2:
        days = [6, 7, 8, 9, 10, 11, 12]
    elif args.day:
        days = args.day
    else:
        parser.error("Provide --day <N>, --all-stage1, or --all-stage2")

    for d in days:
        build_single_day(d)
    print("All requested curriculum days built and verified successfully.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
