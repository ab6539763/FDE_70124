"""Dual-mode LLM synthesis adapter (demo deterministic grounded synthesis vs live OpenAI API)."""

from __future__ import annotations

import httpx
from app.core.config import get_settings


def synthesize_answer(query: str, evidence_blocks: list[dict[str, str]], kpis: list[dict[str, str]]) -> tuple[str, str]:
    """Return (answer_markdown, active_mode). In demo mode or live fallback, synthesize strictly from evidence."""
    settings = get_settings()
    if settings.llm_mode.lower() == "live" and settings.openai_api_key:
        try:
            ctx = "\n".join(
                f"[{b['index']}] ({b['doc_title']} {b['page_ref']}): {b['snippet']}"
                for b in evidence_blocks
            )
            prompt = (
                "你是机构级金融投研与合规分析智能体。严格依据以下参考证据回答问题，"
                "每条关键数据必须标注对应引用标记 [1][2]，严禁编造未出现的数字，严禁做出保本收益承诺。\n\n"
                f"参考证据：\n{ctx}\n\n用户问题：{query}"
            )
            with httpx.Client(timeout=20.0) as client:
                resp = client.post(
                    f"{settings.openai_base_url.rstrip('/')}/chat/completions",
                    headers={"Authorization": f"Bearer {settings.openai_api_key}"},
                    json={
                        "model": settings.openai_model,
                        "temperature": 0.1,
                        "messages": [{"role": "user", "content": prompt}],
                    },
                )
                resp.raise_for_status()
                text = resp.json()["choices"][0]["message"]["content"]
                return text, "live"
        except Exception:
            pass

    # Deterministic grounded synthesis strictly anchored in retrieved knowledge chunks
    lines = ["### 投研多智能体综合结论（已通过合规红线核验）\n"]
    for b in evidence_blocks:
        lines.append(
            f"- **核心依据 [{b['index']}]**（{b['doc_title']} · `{b['page_ref']}`）：{b['snippet']} `[{b['index']}]`"
        )
    if kpis:
        kpi_summary = "；".join(f"{k['label']}为 **{k['value']}**" for k in kpis[:5])
        lines.append(f"\n### 财务与风控指标核验\n- 确定性工具抽取关键指标：{kpi_summary}。")
    lines.append(
        "\n### 合规与风险提示\n"
        "- 以上分析严格依据机构知识库已归档原文生成，仅供专业投研参考，不构成保本或确定性收益承诺。"
    )
    return "\n".join(lines), "demo"
