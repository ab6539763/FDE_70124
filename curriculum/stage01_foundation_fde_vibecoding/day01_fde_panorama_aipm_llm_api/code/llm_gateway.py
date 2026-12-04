"""Enterprise dual-mode (demo/live) streaming LLM gateway with SSE parsing, retry, and cost accounting."""

from __future__ import annotations

from dataclasses import dataclass, field
import json
import os
import time
from typing import Generator, Iterable, Optional
import httpx


@dataclass(frozen=True)
class ModelPricing:
    name: str
    input_per_1k_cny: float
    output_per_1k_cny: float


DEFAULT_PRICING: dict[str, ModelPricing] = {
    "fde-balanced-70b": ModelPricing("fde-balanced-70b", 0.004, 0.012),
    "fde-fast-7b": ModelPricing("fde-fast-7b", 0.001, 0.002),
    "fde-flagship": ModelPricing("fde-flagship", 0.015, 0.060),
}


@dataclass
class StreamMetrics:
    trace_id: str
    model: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    ttft_ms: float = 0.0
    total_ms: float = 0.0
    retries: int = 0
    estimated_cost_cny: float = 0.0
    fallback_triggered: bool = False
    chunks: list[str] = field(default_factory=list)


def estimate_tokens(text: str) -> int:
    """Approximate bilingual token count (CJK ~1.3 tok/char, ASCII ~0.35 tok/char)."""
    if not text:
        return 0
    cjk = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
    other = len(text) - cjk
    return max(1, int(cjk * 1.3 + other * 0.35))


def parse_sse_lines(lines: Iterable[str]) -> Generator[str, None, None]:
    """Parse OpenAI-compatible Server-Sent Events lines and yield token deltas."""
    for raw in lines:
        line = raw.strip()
        if not line or not line.startswith("data:"):
            continue
        payload = line[5:].strip()
        if payload == "[DONE]":
            break
        try:
            data = json.loads(payload)
        except json.JSONDecodeError:
            continue
        choices = data.get("choices") or []
        if not choices:
            continue
        delta = choices[0].get("delta") or {}
        content = delta.get("content")
        if content:
            yield content


class EnterpriseLLMGateway:
    """Resilient SSE streaming client with exponential backoff retry and local demo mode."""

    def __init__(
        self,
        mode: Optional[str] = None,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        default_model: str = "fde-balanced-70b",
        timeout_sec: float = 15.0,
        max_retries: int = 2,
    ) -> None:
        self.mode = (mode or os.getenv("LLM_MODE", "demo")).lower()
        self.base_url = (base_url or os.getenv("OPENAI_BASE_URL", "")).rstrip("/")
        self.api_key = api_key or os.getenv("OPENAI_API_KEY", "")
        self.default_model = default_model
        self.timeout_sec = timeout_sec
        self.max_retries = max_retries

    def compute_cost(self, model: str, prompt_tokens: int, completion_tokens: int) -> float:
        pricing = DEFAULT_PRICING.get(model, DEFAULT_PRICING["fde-balanced-70b"])
        cost = (prompt_tokens / 1000.0) * pricing.input_per_1k_cny + (
            completion_tokens / 1000.0
        ) * pricing.output_per_1k_cny
        return round(cost, 6)

    def stream_chat(
        self,
        prompt: str,
        model: Optional[str] = None,
        simulate_transient_failures: int = 0,
        trace_id: str = "tr-day01-demo",
    ) -> tuple[list[str], StreamMetrics]:
        """Stream tokens with exponential backoff retry and record latency/cost telemetry."""
        chosen_model = model or self.default_model
        metrics = StreamMetrics(
            trace_id=trace_id,
            model=chosen_model,
            prompt_tokens=estimate_tokens(prompt),
        )
        t0 = time.perf_counter()
        failures_remaining = simulate_transient_failures

        attempt = 0
        while True:
            try:
                if failures_remaining > 0:
                    failures_remaining -= 1
                    raise httpx.HTTPStatusError(
                        "Simulated 429 Too Many Requests",
                        request=httpx.Request("POST", "https://llm.local/v1/chat/completions"),
                        response=httpx.Response(429),
                    )

                if self.mode == "live" and self.base_url and self.api_key:
                    chunks = list(self._live_sse_call(prompt, chosen_model))
                else:
                    chunks = list(self._demo_sse_stream(prompt, chosen_model))

                first_token_at = None
                collected: list[str] = []
                for idx, delta in enumerate(chunks):
                    if idx == 0:
                        first_token_at = time.perf_counter()
                    collected.append(delta)

                t_end = time.perf_counter()
                metrics.chunks = collected
                full_text = "".join(collected)
                metrics.completion_tokens = estimate_tokens(full_text)
                metrics.ttft_ms = round(((first_token_at or t_end) - t0) * 1000, 2)
                metrics.total_ms = round((t_end - t0) * 1000, 2)
                metrics.estimated_cost_cny = self.compute_cost(
                    chosen_model, metrics.prompt_tokens, metrics.completion_tokens
                )
                return collected, metrics

            except (httpx.HTTPError, httpx.TimeoutException) as exc:
                if attempt >= self.max_retries:
                    # Graceful degradation fallback
                    metrics.fallback_triggered = True
                    fallback_chunks = [
                        "[熔断降级响应] ",
                        f"主模型连续 {attempt + 1} 次失败 ({type(exc).__name__})，",
                        "已切换至本地确定性规则摘要以保障 SLA。",
                    ]
                    t_end = time.perf_counter()
                    metrics.chunks = fallback_chunks
                    metrics.completion_tokens = estimate_tokens("".join(fallback_chunks))
                    metrics.total_ms = round((t_end - t0) * 1000, 2)
                    metrics.ttft_ms = metrics.total_ms
                    return fallback_chunks, metrics
                attempt += 1
                metrics.retries = attempt
                time.sleep(0.02 * (2 ** (attempt - 1)))

    def _demo_sse_stream(self, prompt: str, model: str) -> Generator[str, None, None]:
        """Generate realistic SSE payload lines and parse them with the real SSE parser."""
        summary = (
            f"【FDE 网关实时响应 | 模型: {model}】"
            f"已接收业务需求（{len(prompt)} 字符）。"
            "建议采用「Hybrid RAG 检索 + Pydantic 结构化校验 + AIOps 链路追踪」标准架构，"
            "并在客户现场优先通过 72 小时 PoC 验证 ROI 与准确率基线。"
        )
        raw_sse_lines: list[str] = []
        step = 10
        for i in range(0, len(summary), step):
            chunk = summary[i : i + step]
            frame = json.dumps({"choices": [{"delta": {"content": chunk}}]}, ensure_ascii=False)
            raw_sse_lines.append(f"data: {frame}")
        raw_sse_lines.append("data: [DONE]")
        yield from parse_sse_lines(raw_sse_lines)

    def _live_sse_call(self, prompt: str, model: str) -> Generator[str, None, None]:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": model,
            "stream": True,
            "messages": [{"role": "user", "content": prompt}],
        }
        with httpx.Client(timeout=self.timeout_sec) as client:
            with client.stream(
                "POST", f"{self.base_url}/chat/completions", headers=headers, json=payload
            ) as resp:
                resp.raise_for_status()
                yield from parse_sse_lines(resp.iter_lines())


if __name__ == "__main__":
    gw = EnterpriseLLMGateway(mode="demo")
    print("=== [演示 1] 正常流式网关推演 ===")
    chunks, m = gw.stream_chat("请评估某城商行智能投研与合规审阅平台第一阶段架构方案")
    print("流式分块数:", len(chunks))
    print("完整响应:", "".join(chunks))
    print(
        f"指标统计 -> TraceID={m.trace_id} | Prompt={m.prompt_tokens} tok | "
        f"Completion={m.completion_tokens} tok | TTFT={m.ttft_ms}ms | Total={m.total_ms}ms | Cost=¥{m.estimated_cost_cny}"
    )

    print("\n=== [演示 2] 模拟上游 429 瞬时故障自动重试恢复 ===")
    _, m_retry = gw.stream_chat("生成合规风控摘要", simulate_transient_failures=1, trace_id="tr-day01-retry")
    print(f"重试次数={m_retry.retries} | 是否触发降级={m_retry.fallback_triggered} | 状态=恢复成功 OK")
