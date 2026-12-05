"""Record smooth animated GIFs from Playwright browser page frames with step caption bar."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
]


def _load_font(size: int = 16) -> ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES:
        if Path(path).exists():
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


class WebGifRecorder:
    """Collect Playwright page screenshots at key UI steps and export optimized GIF."""

    def __init__(
        self,
        target_width: int = 960,
        target_height: int = 570,
        brand_prefix: str = "FinSight-FDE",
    ) -> None:
        self.target_width = target_width
        self.target_height = target_height
        self.brand_prefix = brand_prefix
        self.frames: list[Image.Image] = []
        self.durations: list[int] = []
        self.font = _load_font(15)

    def capture(self, page, caption: str, repeat: int = 1, duration_ms: int = 420) -> None:
        raw_png = page.screenshot(type="png")
        img = Image.open(BytesIO(raw_png)).convert("RGB")
        bar_h = 36
        img_h = self.target_height - bar_h
        resized = img.resize((self.target_width, img_h), Image.Resampling.LANCZOS)

        for _ in range(repeat):
            canvas = Image.new("RGB", (self.target_width, self.target_height), (15, 23, 42))
            canvas.paste(resized, (0, 0))
            self.frames.append((canvas, caption, img_h))
            self.durations.append(duration_ms)

    def save(self, out_path: Path) -> Path:
        if not self.frames:
            raise ValueError("No frames captured for WebGifRecorder")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        total = len(self.frames)
        rendered: list[Image.Image] = []
        for idx, (canvas, caption, img_h) in enumerate(self.frames, start=1):
            draw = ImageDraw.Draw(canvas)
            draw.rectangle([0, img_h, self.target_width, self.target_height], fill=(15, 23, 42))
            # Subtle bottom progress bar
            prog_w = max(8, int(self.target_width * (idx / total)))
            draw.rectangle([0, img_h, prog_w, img_h + 3], fill=(37, 99, 235))
            draw.text((16, img_h + 9), f"{self.brand_prefix} 实操录屏 · {caption}", font=self.font, fill=(241, 245, 249))
            draw.text((self.target_width - 88, img_h + 9), f"[{idx:02d}/{total:02d}]", font=self.font, fill=(148, 163, 184))
            rendered.append(canvas.convert("P", palette=Image.Palette.ADAPTIVE, colors=160))

        rendered[0].save(
            str(out_path),
            save_all=True,
            append_images=rendered[1:],
            duration=self.durations,
            loop=0,
            optimize=True,
        )
        return out_path
