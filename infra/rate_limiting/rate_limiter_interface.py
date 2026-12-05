"""The contract every rate limiting algorithm follows."""

from __future__ import annotations

from typing import Protocol

from infra.rate_limiting.rate_limit_result import RateLimitResult

class RateLimiter(Protocol):
    """Decides whether a call may go ahead now. Each algorithm keeps its own per-key state."""

    def allow(self , key : str , spend_units : int = 1) -> RateLimitResult:
        """Spend cost units for key if available; otherwise say how long until they are."""