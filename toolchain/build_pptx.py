"""Build 16:9 presentation slides (.pptx) with clean layouts, Retina PNG diagrams, and speaker notes."""

from __future__ import annotations

from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from .course_schema import DayBundle, SlideSpec


FONT_ZH = "Noto Sans CJK SC"
FONT_MONO = "DejaVu Sans Mono"

NAVY = RGBColor(0x0F, 0x17, 0x2A)
SLATE_900 = RGBColor(0x0F, 0x17, 0x2A)
SLATE_700 = RGBColor(0x33, 0x41, 0x55)
SLATE_500 = RGBColor(0x64, 0x74, 0x8B)
SLATE_200 = RGBColor(0xCB, 0xD5, 0xE1)
BG_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
COBALT = RGBColor(0x1D, 0x4E, 0xD8)
COBALT_LIGHT = RGBColor(0xEF, 0xF6, 0xFF)
EMERALD = RGBColor(0x05, 0x96, 0x69)
EMERALD_LIGHT = RGBColor(0xEC, 0xFD, 0xF5)
AMBER = RGBColor(0xD9, 0x77, 0x06)
AMBER_LIGHT = RGBColor(0xFF, 0xFB, 0xEB)
CYAN = RGBColor(0x02, 0x84, 0xC7)
CYAN_LIGHT = RGBColor(0xF0, 0xF9, 0xFF)
INDIGO = RGBColor(0x43, 0x38, 0xCA)
CODE_BG = RGBColor(0x0F, 0x17, 0x2A)
CODE_FG = RGBColor(0xE2, 0xE8, 0xF0)


def _stage_color(stage_tag: str) -> tuple[RGBColor, RGBColor]:
    if "导引" in stage_tag:
        return EMERALD, EMERALD_LIGHT
    if "衔接" in stage_tag:
        return AMBER, AMBER_LIGHT
    if "岗位" in stage_tag:
        return CYAN, CYAN_LIGHT
    if "带练" in stage_tag or "实操" in stage_tag or "代码" in stage_tag:
        return INDIGO, COBALT_LIGHT
    if "总结" in stage_tag or "复盘" in stage_tag:
        return SLATE_700, BG_LIGHT
    return COBALT, COBALT_LIGHT


def _set_bg(slide, color: RGBColor) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_rect(slide, left: float, top: float, width: float, height: float,
              fill_color: RGBColor, border_color: RGBColor | None = None,
              rounded: bool = False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(
        shape_type, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if border_color is not None:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    if rounded and len(shape.adjustments) > 0:
        shape.adjustments[0] = 0.04
    return shape


def _add_text_box(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    font_size: int = 16,
    bold: bool = False,
    color: RGBColor = SLATE_900,
    font_name: str = FONT_ZH,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = font_name
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    return tb


def _add_bullets(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    bullets: list[str],
    font_size: int = 15,
    color: RGBColor = SLATE_700,
    bullet_prefix: str = "▪ ",
    space_after: int = 8,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)

    items = bullets[:7] if bullets else ["(暂无要点)"]
    for idx, line in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.25
        run = p.add_run()
        run.text = f"{bullet_prefix}{line}"
        run.font.name = FONT_ZH
        run.font.size = Pt(font_size)
        run.font.color.rgb = color
    return tb


def _add_picture_fit(slide, img_path: Path, left: float, top: float, max_w: float, max_h: float):
    with Image.open(img_path) as im:
        px_w, px_h = im.size
    ratio = px_w / max(px_h, 1)
    box_ratio = max_w / max(max_h, 0.01)
    if ratio >= box_ratio:
        w = max_w
        h = w / ratio
    else:
        h = max_h
        w = h * ratio
    x = left + (max_w - w) / 2.0
    y = top + (max_h - h) / 2.0
    slide.shapes.add_picture(str(img_path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def _add_chrome(slide, bundle: DayBundle, spec: SlideSpec, index: int, total: int) -> None:
    _set_bg(slide, BG_LIGHT)
    accent, accent_bg = _stage_color(spec.stage_tag)

    # Top progress rail
    _add_rect(slide, 0, 0, 13.333, 0.07, SLATE_200)
    progress_w = max(0.4, 13.333 * (index / max(total, 1)))
    _add_rect(slide, 0, 0, progress_w, 0.07, accent)

    # Stage badge pill
    badge = _add_rect(slide, 0.55, 0.28, 1.55, 0.34, accent_bg, border_color=accent, rounded=True)
    badge.text_frame.word_wrap = False
    badge.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = badge.text_frame.paragraphs[0]
    bp.alignment = PP_ALIGN.CENTER
    brun = bp.add_run()
    brun.text = spec.stage_tag
    brun.font.name = FONT_ZH
    brun.font.size = Pt(11)
    brun.font.bold = True
    brun.font.color.rgb = accent

    # Slide Title & Subtitle
    _add_text_box(slide, 2.25, 0.22, 10.5, 0.45, spec.title, font_size=22, bold=True, color=SLATE_900)
    if spec.subtitle:
        _add_text_box(slide, 0.55, 0.72, 12.2, 0.32, spec.subtitle, font_size=13, color=SLATE_500)

    # Subtle divider
    _add_rect(slide, 0.55, 1.08, 12.23, 0.015, SLATE_200)

    # Bottom footer
    _add_rect(slide, 0.55, 7.05, 12.23, 0.012, SLATE_200)
    footer_left = f"黑马超高标准 AI+FDE 70天实战营 · {bundle.spec.day_id.upper()} · {bundle.spec.stage}"
    _add_text_box(slide, 0.55, 7.10, 9.5, 0.28, footer_left, font_size=10, color=SLATE_500)
    _add_text_box(
        slide, 10.8, 7.10, 1.98, 0.28, f"{index} / {total}",
        font_size=10, bold=True, color=SLATE_700, align=PP_ALIGN.RIGHT,
    )


def _render_cover(slide, bundle: DayBundle, spec: SlideSpec) -> None:
    _set_bg(slide, NAVY)
    _add_rect(slide, 0, 0, 0.22, 7.5, COBALT)
    _add_rect(slide, 0.9, 1.15, 2.6, 0.42, COBALT, rounded=True)
    _add_text_box(
        slide, 0.9, 1.17, 2.6, 0.38,
        f"{bundle.spec.day_id.upper()} · 8 小时精品面授课",
        font_size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE,
    )
    _add_text_box(slide, 0.9, 1.85, 11.4, 1.4, spec.title, font_size=34, bold=True, color=WHITE)
    _add_text_box(
        slide, 0.9, 3.25, 11.0, 0.8,
        spec.subtitle or bundle.spec.subtitle,
        font_size=18, color=RGBColor(0xCB, 0xD5, 0xE1),
    )

    # Meta cards at bottom
    roles_txt = " / ".join(bundle.spec.roles_covered) or "FDE"
    stack_txt = " · ".join(bundle.spec.tech_stack[:5])
    cards = [
        ("课程阶段", bundle.spec.stage),
        ("覆盖岗位技能", roles_txt),
        ("核心技术栈", stack_txt),
        ("关联行业平台", bundle.spec.industry_project or "企业级综合实战"),
    ]
    for idx, (label, val) in enumerate(cards):
        cx = 0.9 + idx * 2.95
        _add_rect(slide, cx, 4.75, 2.75, 1.45, RGBColor(0x1E, 0x29, 0x3B),
                  border_color=RGBColor(0x33, 0x41, 0x55), rounded=True)
        _add_text_box(slide, cx + 0.16, 4.90, 2.43, 0.32, label, font_size=11, bold=True, color=RGBColor(0x60, 0xA5, 0xFA))
        _add_text_box(slide, cx + 0.16, 5.28, 2.43, 0.78, val, font_size=13, color=WHITE)

    _add_text_box(
        slide, 0.9, 6.65, 11.5, 0.35,
        "导引课筑基 → 无缝衔接正课 → 讲师一步步带练 → 企业级代码与 GIF 实操交付",
        font_size=12, color=RGBColor(0x94, 0xA3, 0xB8),
    )


def _render_agenda(slide, bundle: DayBundle, spec: SlideSpec) -> None:
    slots = bundle.spec.schedule[:6]
    if not slots:
        _add_bullets(slide, 0.7, 1.35, 11.9, 5.4, spec.bullets, font_size=16)
        return
    row_h = 0.85
    for idx, slot in enumerate(slots):
        y = 1.25 + idx * (row_h + 0.08)
        accent, accent_bg = _stage_color(slot.phase)
        _add_rect(slide, 0.6, y, 12.13, row_h, WHITE, border_color=SLATE_200, rounded=True)
        _add_rect(slide, 0.6, y, 0.1, row_h, accent)
        _add_text_box(slide, 0.82, y + 0.12, 1.85, 0.6, slot.time, font_size=13, bold=True, color=SLATE_900, valign=MSO_ANCHOR.MIDDLE)
        _add_rect(slide, 2.72, y + 0.22, 1.5, 0.4, accent_bg, border_color=accent, rounded=True)
        _add_text_box(slide, 2.72, y + 0.22, 1.5, 0.4, slot.phase, font_size=11, bold=True, color=accent, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        _add_text_box(slide, 4.38, y + 0.08, 4.4, 0.68, slot.topic, font_size=14, bold=True, color=SLATE_900, valign=MSO_ANCHOR.MIDDLE)
        _add_text_box(slide, 8.9, y + 0.08, 3.7, 0.68, slot.focus, font_size=12, color=SLATE_700, valign=MSO_ANCHOR.MIDDLE)


def _render_two_col(slide, spec: SlideSpec, left_accent: RGBColor, right_accent: RGBColor) -> None:
    _add_rect(slide, 0.6, 1.25, 5.9, 5.55, WHITE, border_color=SLATE_200, rounded=True)
    _add_rect(slide, 0.6, 1.25, 5.9, 0.52, left_accent)
    _add_text_box(slide, 0.8, 1.30, 5.5, 0.42, spec.left_title or "左栏要点", font_size=16, bold=True, color=WHITE, valign=MSO_ANCHOR.MIDDLE)
    _add_bullets(slide, 0.8, 1.92, 5.5, 4.7, spec.left_bullets, font_size=14, color=SLATE_700, space_after=10)

    _add_rect(slide, 6.83, 1.25, 5.9, 5.55, WHITE, border_color=SLATE_200, rounded=True)
    _add_rect(slide, 6.83, 1.25, 5.9, 0.52, right_accent)
    _add_text_box(slide, 7.03, 1.30, 5.5, 0.42, spec.right_title or "右栏要点", font_size=16, bold=True, color=WHITE, valign=MSO_ANCHOR.MIDDLE)
    _add_bullets(slide, 7.03, 1.92, 5.5, 4.7, spec.right_bullets, font_size=14, color=SLATE_700, space_after=10)


def _render_bridge(slide, spec: SlideSpec) -> None:
    _render_two_col(slide, spec, EMERALD, COBALT)
    # Center bridge badge
    arrow = _add_rect(slide, 6.18, 3.55, 0.97, 0.72, AMBER, rounded=True)
    arrow.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = arrow.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "衔接\n➜"
    r.font.name = FONT_ZH
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = WHITE


def _render_diagram(slide, bundle: DayBundle, spec: SlideSpec, diagram_imgs: dict[str, Path]) -> None:
    img_path = diagram_imgs.get(spec.diagram_id or "")
    if img_path and img_path.exists():
        _add_rect(slide, 0.58, 1.24, 7.85, 5.55, WHITE, border_color=SLATE_200, rounded=True)
        _add_picture_fit(slide, img_path, 0.70, 1.36, 7.60, 5.30)

        _add_rect(slide, 8.62, 1.24, 4.15, 5.55, WHITE, border_color=SLATE_200, rounded=True)
        _add_text_box(slide, 8.82, 1.38, 3.75, 0.36, "核心架构拆解", font_size=16, bold=True, color=COBALT)
        _add_bullets(slide, 8.80, 1.85, 3.80, 4.8, spec.bullets, font_size=13, color=SLATE_700, space_after=9)
    else:
        _add_rect(slide, 0.6, 1.25, 12.13, 5.55, WHITE, border_color=SLATE_200, rounded=True)
        _add_bullets(slide, 0.85, 1.5, 11.6, 5.1, spec.bullets, font_size=15)


def _render_code(slide, spec: SlideSpec) -> None:
    _add_rect(slide, 0.58, 1.24, 7.75, 5.55, CODE_BG, rounded=True)
    _add_text_box(slide, 0.78, 1.34, 7.35, 0.34, f"实战源码 · {spec.code_lang.upper()}", font_size=12, bold=True, color=RGBColor(0x60, 0xA5, 0xFA))
    lines = spec.code.strip().splitlines()[:18]
    code_text = "\n".join(line[:74] for line in lines)
    _add_text_box(slide, 0.78, 1.72, 7.35, 4.95, code_text, font_size=11, color=CODE_FG, font_name=FONT_MONO)

    _add_rect(slide, 8.52, 1.24, 4.25, 5.55, WHITE, border_color=SLATE_200, rounded=True)
    _add_text_box(slide, 8.72, 1.38, 3.85, 0.36, "讲师逐行解析", font_size=16, bold=True, color=INDIGO)
    _add_bullets(slide, 8.70, 1.85, 3.90, 4.8, spec.code_notes or spec.bullets, font_size=13, color=SLATE_700, space_after=10)


def _render_role_focus(slide, spec: SlideSpec) -> None:
    if spec.role_deliverables:
        cols = min(len(spec.role_deliverables), 3)
        card_w = (12.13 - 0.3 * (cols - 1)) / cols
        for idx, item in enumerate(spec.role_deliverables[:3]):
            cx = 0.6 + idx * (card_w + 0.3)
            _add_rect(slide, cx, 1.28, card_w, 4.45, WHITE, border_color=SLATE_200, rounded=True)
            _add_rect(slide, cx, 1.28, card_w, 0.54, CYAN if idx == 0 else (COBALT if idx == 1 else EMERALD))
            _add_text_box(slide, cx + 0.16, 1.34, card_w - 0.32, 0.42, item.get("role", "岗位视角"), font_size=15, bold=True, color=WHITE, valign=MSO_ANCHOR.MIDDLE)
            _add_text_box(slide, cx + 0.18, 1.98, card_w - 0.36, 0.4, f"交付物：{item.get('artifact', '')}", font_size=13, bold=True, color=SLATE_900)
            _add_text_box(slide, cx + 0.18, 2.48, card_w - 0.36, 3.0, item.get("detail", ""), font_size=13, color=SLATE_700)
        if spec.highlight_box:
            _add_rect(slide, 0.6, 5.92, 12.13, 0.9, AMBER_LIGHT, border_color=AMBER, rounded=True)
            _add_text_box(slide, 0.82, 6.0, 11.7, 0.74, f"一线实战红线：{spec.highlight_box}", font_size=13, bold=True, color=SLATE_900, valign=MSO_ANCHOR.MIDDLE)
    else:
        _add_rect(slide, 0.6, 1.25, 12.13, 5.55, WHITE, border_color=SLATE_200, rounded=True)
        _add_bullets(slide, 0.85, 1.5, 11.6, 5.1, spec.bullets, font_size=15)


def _render_walkthrough(slide, spec: SlideSpec) -> None:
    steps = spec.walkthrough_steps[:5]
    if not steps:
        _add_rect(slide, 0.6, 1.25, 12.13, 5.55, WHITE, border_color=SLATE_200, rounded=True)
        _add_bullets(slide, 0.85, 1.5, 11.6, 5.1, spec.bullets, font_size=15)
        return
    step_h = 0.98
    for idx, st in enumerate(steps):
        y = 1.25 + idx * (step_h + 0.12)
        _add_rect(slide, 0.6, y, 12.13, step_h, WHITE, border_color=SLATE_200, rounded=True)
        _add_rect(slide, 0.75, y + 0.22, 1.25, 0.52, INDIGO, rounded=True)
        _add_text_box(slide, 0.75, y + 0.22, 1.25, 0.52, st.step, font_size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        _add_text_box(slide, 2.15, y + 0.1, 6.2, 0.78, st.action, font_size=14, bold=True, color=SLATE_900, valign=MSO_ANCHOR.MIDDLE)
        _add_rect(slide, 8.5, y + 0.14, 4.05, 0.68, EMERALD_LIGHT, border_color=EMERALD, rounded=True)
        _add_text_box(slide, 8.62, y + 0.16, 3.82, 0.64, f"验收：{st.verify}", font_size=12, color=SLATE_700, valign=MSO_ANCHOR.MIDDLE)


def _render_summary(slide, spec: SlideSpec) -> None:
    _add_rect(slide, 0.6, 1.25, 12.13, 4.3, WHITE, border_color=SLATE_200, rounded=True)
    _add_text_box(slide, 0.85, 1.4, 11.6, 0.4, "核心复盘与课后作业验收", font_size=16, bold=True, color=COBALT)
    _add_bullets(slide, 0.85, 1.9, 11.6, 3.5, spec.bullets, font_size=15, color=SLATE_700, space_after=10)
    if spec.highlight_box:
        _add_rect(slide, 0.6, 5.75, 12.13, 1.05, COBALT_LIGHT, border_color=COBALT, rounded=True)
        _add_text_box(slide, 0.85, 5.85, 11.6, 0.85, f"明日无缝预告：{spec.highlight_box}", font_size=14, bold=True, color=SLATE_900, valign=MSO_ANCHOR.MIDDLE)


def build_pptx(bundle: DayBundle, diagram_imgs: dict[str, Path]) -> Path:
    exports_dir = bundle.day_dir / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)
    out_path = exports_dir / f"{bundle.spec.day_id}_slides.pptx"

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    total = len(bundle.spec.slides)
    for idx, spec in enumerate(bundle.spec.slides, start=1):
        slide = prs.slides.add_slide(blank_layout)
        if spec.layout == "cover":
            _render_cover(slide, bundle, spec)
        else:
            _add_chrome(slide, bundle, spec, idx, total)
            if spec.layout == "agenda":
                _render_agenda(slide, bundle, spec)
            elif spec.layout == "primer_card":
                _render_two_col(slide, spec, EMERALD, SLATE_700)
            elif spec.layout == "bridge":
                _render_bridge(slide, spec)
            elif spec.layout == "diagram":
                _render_diagram(slide, bundle, spec, diagram_imgs)
            elif spec.layout == "two_col":
                _render_two_col(slide, spec, COBALT, INDIGO)
            elif spec.layout == "code":
                _render_code(slide, spec)
            elif spec.layout == "role_focus":
                _render_role_focus(slide, spec)
            elif spec.layout == "walkthrough":
                _render_walkthrough(slide, spec)
            elif spec.layout == "summary":
                _render_summary(slide, spec)
            else:
                _render_summary(slide, spec)

        notes_text = spec.speaker_notes.strip() or f"[{spec.stage_tag}] {spec.title} - 讲师结合实战案例展开讲解并现场答疑。"
        slide.notes_slide.notes_text_frame.text = notes_text

    prs.save(str(out_path))
    return out_path
