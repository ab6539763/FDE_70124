"""Per-tenant Token Bucket rate limiter for OmniRetail-FDE Headless BFF."""

from __future__ import annotations

import threading
import time
from typing import Callable


class TokenBucketLimiter:
    """Thread-safe O(1) Token Bucket limiter."""

    def __init__(
        self,
        capacity: float = 30.0,
        refill_rate_per_sec: float = 10.0,
        clock: Callable[[], float] | None = None,
    ) -> None:
        self.capacity = float(capacity)
        self.tokens = float(capacity)
        self.refill_rate = float(refill_rate_per_sec)
        self._clock = clock or time.monotonic
        self._last_ts = self._clock()
        self._lock = threading.Lock()

    def allow(self, cost: float = 1.0) -> tuple[bool, float]:
        with self._lock:
            now = self._clock()
            elapsed = max(0.0, now - self._last_ts)
            self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)
            self._last_ts = now
            if self.tokens >= cost:
                self.tokens -= cost
                return True, round(self.tokens, 2)
            return False, round(self.tokens, 2)

    def snapshot(self) -> dict[str, float]:
        with self._lock:
            now = self._clock()
            elapsed = max(0.0, now - self._last_ts)
            current = min(self.capacity, self.tokens + elapsed * self.refill_rate)
            return {"capacity": self.capacity, "available_tokens": round(current, 2), "refill_rate_per_sec": self.refill_rate}


_BUCKETS: dict[str, TokenBucketLimiter] = {}
_LOCK = threading.Lock()


def get_tenant_limiter(tenant_id: str) -> TokenBucketLimiter:
    with _LOCK:
        if tenant_id not in _BUCKETS:
            _BUCKETS[tenant_id] = TokenBucketLimiter(capacity=60.0, refill_rate_per_sec=15.0)
        return _BUCKETS[tenant_id]
