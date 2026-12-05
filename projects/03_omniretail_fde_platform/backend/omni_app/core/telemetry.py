"""AIOps Telemetry counters, runtime chaos fallback switch & Prometheus exporter."""

from __future__ import annotations

import threading
from typing import Any


class RetailTelemetry:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.chat_requests_total = 0
        self.aftersale_evals_total = 0
        self.abuse_blocked_total = 0
        self.abuse_blocked_amount_cny = 0.0
        self.rate_limited_total = 0
        self.fallback_total = 0
        self.dsl_lint_runs_total = 0
        self.force_fallback = False
        self.latencies_ms: list[float] = []

    def reset(self) -> None:
        with self._lock:
            self.chat_requests_total = 0
            self.aftersale_evals_total = 0
            self.abuse_blocked_total = 0
            self.abuse_blocked_amount_cny = 0.0
            self.rate_limited_total = 0
            self.fallback_total = 0
            self.dsl_lint_runs_total = 0
            self.force_fallback = False
            self.latencies_ms.clear()

    def record_chat(self, latency_ms: float, used_fallback: bool) -> None:
        with self._lock:
            self.chat_requests_total += 1
            if used_fallback:
                self.fallback_total += 1
            self.latencies_ms.append(round(latency_ms, 2))
            if len(self.latencies_ms) > 200:
                self.latencies_ms.pop(0)

    def record_aftersale(self, abuse_blocked: bool, prevented_cny: float = 0.0) -> None:
        with self._lock:
            self.aftersale_evals_total += 1
            if abuse_blocked:
                self.abuse_blocked_total += 1
                self.abuse_blocked_amount_cny = round(self.abuse_blocked_amount_cny + prevented_cny, 2)

    def record_rate_limit(self) -> None:
        with self._lock:
            self.rate_limited_total += 1

    def record_dsl_lint(self) -> None:
        with self._lock:
            self.dsl_lint_runs_total += 1

    def set_force_fallback(self, enabled: bool) -> bool:
        with self._lock:
            self.force_fallback = bool(enabled)
            return self.force_fallback

    def is_force_fallback(self) -> bool:
        with self._lock:
            return self.force_fallback

    def summary(self) -> dict[str, Any]:
        with self._lock:
            avg_ms = round(sum(self.latencies_ms) / len(self.latencies_ms), 2) if self.latencies_ms else 0.0
            sorted_lat = sorted(self.latencies_ms)
            p95_ms = sorted_lat[int(0.95 * (len(sorted_lat) - 1))] if sorted_lat else 0.0
            return {
                "chat_requests_total": self.chat_requests_total,
                "aftersale_evals_total": self.aftersale_evals_total,
                "abuse_blocked_total": self.abuse_blocked_total,
                "abuse_blocked_amount_cny": self.abuse_blocked_amount_cny,
                "rate_limited_total": self.rate_limited_total,
                "fallback_total": self.fallback_total,
                "dsl_lint_runs_total": self.dsl_lint_runs_total,
                "force_fallback": self.force_fallback,
                "avg_latency_ms": avg_ms,
                "p95_latency_ms": round(p95_ms, 2),
                "recent_latencies_ms": list(self.latencies_ms[-12:]),
            }

    def prometheus_text(self) -> str:
        s = self.summary()
        lines = [
            "# HELP omniretail_chat_requests_total Total headless BFF chat requests",
            "# TYPE omniretail_chat_requests_total counter",
            f"omniretail_chat_requests_total {s['chat_requests_total']}",
            "# HELP omniretail_aftersale_evals_total Total aftersale state machine evaluations",
            "# TYPE omniretail_aftersale_evals_total counter",
            f"omniretail_aftersale_evals_total {s['aftersale_evals_total']}",
            "# HELP omniretail_abuse_blocked_total Total anti-abuse HITL blocks triggered",
            "# TYPE omniretail_abuse_blocked_total counter",
            f"omniretail_abuse_blocked_total {s['abuse_blocked_total']}",
            "# HELP omniretail_rate_limited_total Total TokenBucket HTTP 429 blocks",
            "# TYPE omniretail_rate_limited_total counter",
            f"omniretail_rate_limited_total {s['rate_limited_total']}",
            "# HELP omniretail_fallback_total Total <100ms static fallback switches",
            "# TYPE omniretail_fallback_total counter",
            f"omniretail_fallback_total {s['fallback_total']}",
            "# HELP omniretail_p95_latency_ms Observed BFF P95 latency milliseconds",
            "# TYPE omniretail_p95_latency_ms gauge",
            f"omniretail_p95_latency_ms {s['p95_latency_ms']}",
        ]
        return "\n".join(lines) + "\n"


TELEMETRY = RetailTelemetry()
