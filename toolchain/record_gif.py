"""Execute real coding lab commands + pytest and record crisp animated terminal GIFs."""

from __future__ import annotations

from pathlib import Path
import subprocess
from typing import Sequence
from PIL import Image, ImageDraw, ImageFont

from .course_schema import DayBundle


FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
]

WIDTH = 1000
HEIGHT = 620
BG_OUTER = (15, 23, 42)       # #0F172A
BG_TERM = (22, 31, 48)        # #161F30
BG_TITLE = (30, 41, 59)       # #1E293B
BORDER = (51, 65, 85)         # #334155
FG_TEXT = (226, 232, 240)     # #E2E8F0
FG_MUTED = (148, 163, 184)    # #94A3B8
FG_PROMPT = (56, 189, 248)    # #38BDF8
FG_OK = (52, 211, 153)        # #34D399
FG_WARN = (251, 191, 36)      # #FBBF24
FG_ERR = (248, 113, 113)      # #F87171
FG_CMD = (248, 250, 252)      # #F8FAFC


def _load_font(size: int = 16) -> ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def _wrap_line(text: str, max_cols: int = 86) -> list[str]:
    if not text:
        return [""]
    out: list[str] = []
    cur = ""
    width = 0
    for ch in text:
        w = 2 if ord(ch) > 127 else 1
        if width + w > max_cols:
            out.append(cur)
            cur = ch
            width = w
        else:
            cur += ch
            width += w
    if cur or not out:
        out.append(cur)
    return out


def _pick_color(line: str) -> tuple[int, int, int]:
    low = line.lower()
    if line.startswith("$ ") or line.startswith("(fde) $ "):
        return FG_PROMPT
    if "passed" in low or "✅" in line or "[ok]" in low or "pass" in low:
        return FG_OK
    if "warn" in low or "⚠️" in line or "fallback" in low:
        return FG_WARN
    if "error" in low or "failed" in low or "❌" in line:
        return FG_ERR
    return FG_TEXT


def _render_frame(
    lines: Sequence[tuple[str, tuple[int, int, int]]],
    title: str,
    status_right: str,
    font: ImageFont.FreeTypeFont,
    font_sm: ImageFont.FreeTypeFont,
) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_OUTER)
    draw = ImageDraw.Draw(img)

    # Terminal outer card
    pad = 18
    draw.rounded_rectangle(
        [pad, pad, WIDTH - pad, HEIGHT - pad],
        radius=12,
        fill=BG_TERM,
        outline=BORDER,
        width=2,
    )
    # Title bar
    draw.rounded_rectangle(
        [pad, pad, WIDTH - pad, pad + 40],
        radius=12,
        fill=BG_TITLE,
    )
    draw.rectangle([pad, pad + 24, WIDTH - pad, pad + 40], fill=BG_TITLE)
    draw.line([pad, pad + 40, WIDTH - pad, pad + 40], fill=BORDER, width=1)

    # Traffic lights
    for idx, color in enumerate([(239, 68, 68), (245, 158, 11), (16, 185, 129)]):
        cx = pad + 22 + idx * 20
        cy = pad + 20
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=color)

    draw.text((pad + 92, pad + 10), title, font=font_sm, fill=FG_TEXT)
    draw.text((WIDTH - pad - 240, pad + 11), status_right, font=font_sm, fill=FG_MUTED)

    # Terminal lines (max 21 visible)
    visible = list(lines[-21:])
    y = pad + 54
    for text, color in visible:
        draw.text((pad + 18, y), text, font=font, fill=color)
        y += 24

    return img


def record_lab_gif(bundle: DayBundle) -> Path:
    exports_dir = bundle.day_dir / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)
    out_path = exports_dir / f"{bundle.spec.day_id}_lab_demo.gif"

    cwd = (bundle.day_dir / bundle.spec.lab_record.cwd).resolve()
    if not cwd.exists():
        raise FileNotFoundError(f"Lab cwd does not exist: {cwd}")

    font = _load_font(15)
    font_sm = _load_font(13)

    title = f"{bundle.spec.day_id.upper()} · {bundle.spec.lab_record.title}"
    history: list[tuple[str, tuple[int, int, int]]] = [
        (f"# 工作目录: {bundle.spec.day_id}/{bundle.spec.lab_record.cwd}", FG_MUTED),
        ("# 正在实机执行代码并同步录制教学 GIF...", FG_MUTED),
    ]
    frames: list[Image.Image] = []
    durations: list[int] = []

    frames.append(_render_frame(history, title, "READY", font, font_sm))
    durations.append(450)

    for step_idx, item in enumerate(bundle.spec.lab_record.commands, start=1):
        if item.title:
            history.append(("", FG_TEXT))
            history.append((f"# [{step_idx}/{len(bundle.spec.lab_record.commands)}] {item.title}", FG_WARN))

        # Typing animation for command
        cmd_str = item.cmd
        prompt_prefix = "$ "
        typing_chunks = max(4, min(8, len(cmd_str) // 6))
        step_size = max(1, len(cmd_str) // typing_chunks)
        for cut in range(step_size, len(cmd_str) + step_size, step_size):
            partial = cmd_str[:cut]
            temp = history + [(f"{prompt_prefix}{partial}█", FG_CMD)]
            frames.append(_render_frame(temp, title, f"STEP {step_idx} TYPING", font, font_sm))
            durations.append(110)

        for wrapped in _wrap_line(f"{prompt_prefix}{cmd_str}"):
            history.append((wrapped, FG_PROMPT))

        frames.append(_render_frame(history, title, f"STEP {step_idx} RUNNING", font, font_sm))
        durations.append(260)

        proc = subprocess.run(
            cmd_str,
            cwd=str(cwd),
            shell=True,
            capture_output=True,
            text=True,
            timeout=90,
        )
        combined = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
        out_lines = [ln.rstrip() for ln in combined.splitlines() if ln.strip()]
        if proc.returncode != 0:
            raise RuntimeError(
                f"Lab command failed ({proc.returncode}): {cmd_str}\n{combined}"
            )

        # Cap overly verbose pytest lines while keeping key summary lines
        if len(out_lines) > 16:
            out_lines = out_lines[:7] + ["  ... (中间输出已折叠以聚焦关键验收指标) ..."] + out_lines[-8:]

        wrapped_out: list[str] = []
        for ln in out_lines:
            wrapped_out.extend(_wrap_line(ln))

        # Group into chunks so GIF shows crisp progressive output and meets >= 25 frames
        chunk_sz = 2 if len(wrapped_out) > 8 else 1
        for i in range(0, len(wrapped_out), chunk_sz):
            for ln in wrapped_out[i : i + chunk_sz]:
                history.append((ln, _pick_color(ln)))
            frames.append(_render_frame(history, title, f"STEP {step_idx} OUTPUT", font, font_sm))
            durations.append(210)

        # Pause frames at end of each command
        for _ in range(max(2, item.pause_frames // 2)):
            frames.append(_render_frame(history, title, f"STEP {step_idx} DONE ✓", font, font_sm))
            durations.append(350)

    # Guarantee minimum 26 frames for smooth loop
    while len(frames) < 26:
        frames.append(frames[-1])
        durations.append(300)

    pal_frames = [
        f.convert("P", palette=Image.Palette.ADAPTIVE, colors=128) for f in frames
    ]
    pal_frames[0].save(
        str(out_path),
        save_all=True,
        append_images=pal_frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    return out_path
