"""The answer every limiter gives: allowed or not, what is left, and when to retry."""

from __future__ import annotations

from dataclasses import dataclass

@dataclass(frozen=True)
class RateLimitResult:
    """Rate limit result not altered"""

    allowed : bool
    remaining : int                   # whole units left after this call; 0 when denied
    retry_after_ms : int | None = None # only when denied: milliseconds until enough units are back

