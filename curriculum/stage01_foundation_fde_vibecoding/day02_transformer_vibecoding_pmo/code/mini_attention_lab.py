"""Pure NumPy Transformer Self-Attention Lab, BPE Tokenizer Demo, and Context Compression."""

from __future__ import annotations

from dataclasses import dataclass
import math
import numpy as np


def simple_bpe_tokenize(text: str) -> list[str]:
    """Educational domain-aware BPE-style subword segmentation for Chinese+English AI terms."""
    vocab_merges = [
        "VibeCoding", "LangGraph", "OpenClaw", "FastAPI", "Harness",
        "Transformer", "Attention", "Context", "Cursor", "Agent", "FDE",
        "RAG", "Coze", "Dify",
        "大模型", "工作流", "智能体", "知识库", "注意力", "上下文", "客户现场",
    ]
    tokens: list[str] = []
    i = 0
    while i < len(text):
        matched = None
        for term in vocab_merges:
            if text.startswith(term, i):
                matched = term
                break
        if matched:
            tokens.append(matched)
            i += len(matched)
        else:
            ch = text[i]
            if not ch.isspace():
                tokens.append(ch)
            i += 1
    return tokens


def softmax(x: np.ndarray, axis: int = -1) -> np.ndarray:
    shifted = x - np.max(x, axis=axis, keepdims=True)
    exp_x = np.exp(shifted)
    return exp_x / np.sum(exp_x, axis=axis, keepdims=True)


def scaled_dot_product_attention(
    q: np.ndarray, k: np.ndarray, v: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Compute Attention(Q, K, V) = softmax((Q @ K.T) / sqrt(d_k)) @ V."""
    d_k = k.shape[-1]
    scores = (q @ k.T) / math.sqrt(d_k)
    weights = softmax(scores, axis=-1)
    output = weights @ v
    return output, weights


@dataclass
class ContextCompressionResult:
    original_chars: int
    compressed_chars: int
    reduction_ratio: float
    preserved_pins: list[str]
    compressed_prompt: str


def compress_context_with_pins(
    pinned_rules: list[str],
    dialogue_turns: list[str],
    max_recent_turns: int = 2,
) -> ContextCompressionResult:
    """Apply Context Engineering (Write/Select/Compress/Isolate) to mitigate Lost-in-the-Middle."""
    raw_full = "\n".join(pinned_rules + dialogue_turns)
    recent = dialogue_turns[-max_recent_turns:] if max_recent_turns > 0 else []
    older = dialogue_turns[: max(0, len(dialogue_turns) - max_recent_turns)]

    older_digest = (
        f"[历史摘要: 已折叠 {len(older)} 轮早期讨论，保留核心约束]"
        if older
        else ""
    )
    sections = [
        "=== [PINNED SPEC RULES - 置顶锚点防衰减] ===",
        *pinned_rules,
    ]
    if older_digest:
        sections.append(older_digest)
    sections.append("=== [RECENT ACTIVE CONTEXT] ===")
    sections.extend(recent)

    compressed = "\n".join(sections)
    orig_len = max(1, len(raw_full))
    comp_len = len(compressed)
    ratio = round(1.0 - (comp_len / orig_len), 3)
    return ContextCompressionResult(
        original_chars=orig_len,
        compressed_chars=comp_len,
        reduction_ratio=max(0.0, ratio),
        preserved_pins=list(pinned_rules),
        compressed_prompt=compressed,
    )


if __name__ == "__main__":
    sample_text = "FDE在客户现场用Cursor VibeCoding交付Agent注意力系统"
    toks = simple_bpe_tokenize(sample_text)
    print("=== [演示 1] BPE 词元切分结果 ===")
    print("Tokens:", toks, "| Token数:", len(toks))

    rng = np.random.default_rng(42)
    n_tok = len(toks)
    d_k = 8
    q = rng.normal(size=(n_tok, d_k))
    k = rng.normal(size=(n_tok, d_k))
    v = rng.normal(size=(n_tok, d_k))
    out, weights = scaled_dot_product_attention(q, k, v)
    print("\n=== [演示 2] Scaled Dot-Product Attention 矩阵 ===")
    print("输出张量 Shape:", out.shape, "| 第1行权重和:", round(float(weights[0].sum()), 6))
    top_idx = int(np.argmax(weights[0]))
    print(f"Query='{toks[0]}' 最高注意力聚焦词='{toks[top_idx]}' (权重={weights[0][top_idx]:.4f})")

    print("\n=== [演示 3] Context Engineering 置顶压缩（抗 Lost in the Middle） ===")
    res = compress_context_with_pins(
        pinned_rules=["[红线1] 禁止输出未引用的财务预测", "[红线2] 返回严格 JSON Schema"],
        dialogue_turns=[f"第{i}轮历史排查日志：" + ("细节" * 40) for i in range(1, 9)],
        max_recent_turns=2,
    )
    print(f"原始字符={res.original_chars} -> 压缩后={res.compressed_chars} | 节省比例={res.reduction_ratio*100:.1f}%")
