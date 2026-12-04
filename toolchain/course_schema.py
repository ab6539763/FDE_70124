"""Pydantic schema and loaders for FDE 70-Day AI Engineering Curriculum."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal, Optional
import yaml
from pydantic import BaseModel, Field


SlideLayout = Literal[
    "cover",
    "agenda",
    "primer_card",
    "bridge",
    "diagram",
    "two_col",
    "code",
    "role_focus",
    "walkthrough",
    "summary",
]


class ScheduleSlot(BaseModel):
    time: str
    phase: str
    topic: str
    focus: str


class DiagramSpec(BaseModel):
    id: str
    title: str
    caption: str = ""
    width: int = 1120
    height: int = 580
    svg: str


class AnimationSpec(BaseModel):
    id: str
    title: str
    description: str
    highlights: list[str] = Field(default_factory=list)


class LabCommand(BaseModel):
    cmd: str
    title: str = ""
    pause_frames: int = 6


class LabRecordSpec(BaseModel):
    cwd: str = "code"
    title: str = "实操终端录制"
    commands: list[LabCommand] = Field(default_factory=list)


class WalkthroughStep(BaseModel):
    step: str
    action: str
    verify: str


class SlideSpec(BaseModel):
    id: str
    layout: SlideLayout
    stage_tag: str = "正课精讲"
    title: str
    subtitle: str = ""
    bullets: list[str] = Field(default_factory=list)
    left_title: str = ""
    left_bullets: list[str] = Field(default_factory=list)
    right_title: str = ""
    right_bullets: list[str] = Field(default_factory=list)
    diagram_id: Optional[str] = None
    code: str = ""
    code_lang: str = "python"
    code_notes: list[str] = Field(default_factory=list)
    role_badges: list[str] = Field(default_factory=list)
    role_deliverables: list[dict[str, str]] = Field(default_factory=list)
    walkthrough_steps: list[WalkthroughStep] = Field(default_factory=list)
    highlight_box: str = ""
    speaker_notes: str = ""


class DaySpec(BaseModel):
    day_number: int
    day_id: str
    slug: str
    stage: str
    title: str
    subtitle: str
    duration_hours: int = 8
    roles_covered: list[str] = Field(default_factory=list)
    tech_stack: list[str] = Field(default_factory=list)
    industry_project: str = ""
    schedule: list[ScheduleSlot] = Field(default_factory=list)
    animation: AnimationSpec
    lab_record: LabRecordSpec
    diagrams: list[DiagramSpec] = Field(default_factory=list)
    slides: list[SlideSpec] = Field(default_factory=list)


class DayBundle(BaseModel):
    day_dir: Path
    spec: DaySpec
    primer_md: str
    main_md: str
    walkthrough_md: str
    lab_log_md: str

    def diagram_map(self) -> dict[str, DiagramSpec]:
        return {d.id: d for d in self.spec.diagrams}


def load_day_bundle(day_dir: Path) -> DayBundle:
    day_dir = day_dir.resolve()
    spec_path = day_dir / "deck_spec.yaml"
    if not spec_path.exists():
        raise FileNotFoundError(f"Missing deck_spec.yaml in {day_dir}")

    raw_yaml = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
    spec = DaySpec.model_validate(raw_yaml)

    required_docs = {
        "primer_md": day_dir / "01_preclass_primer.md",
        "main_md": day_dir / "02_main_courseware.md",
        "walkthrough_md": day_dir / "03_instructor_walkthrough.md",
        "lab_log_md": day_dir / "04_coding_lab_log.md",
    }
    docs: dict[str, str] = {}
    for key, path in required_docs.items():
        if not path.exists():
            raise FileNotFoundError(f"Missing required markdown file {path}")
        docs[key] = path.read_text(encoding="utf-8")

    return DayBundle(day_dir=day_dir, spec=spec, **docs)
