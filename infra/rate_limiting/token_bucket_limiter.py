from __future__ import annotations

import math
import time
from dataclasses import dataclass

from infra.rate_limiting.rate_limit_result import RateLimitResult

class _Bucket:

    available : float
    refilled_at : float

class TokenBucketLimiter :

    def __init__(self , capacity : int , refill_per_second : float) -> None:
        self.capacity = capacity
        self.refill_per_second = refill_per_second
        self._buckets : dict[str , _Bucket] = {} # sample bucket -"techport": _Bucket(available=0.6, refilled_at=…)

    def allow(self , key : str , spend_units : int = 1):

        if spend_units > self.capacity:
             raise ValueError(f"Units spend {spend_units} is more than the bucket can ever hold ({self._capacity})")
        now = time.monotonic()
        bucket = self._buckets.get(key)

        #if its a new key , create a bucket
        if bucket is None:
            bucket = _Bucket(available=self._capacity, refilled_at=now)   # new keys start full
            self._buckets[key] = bucket

        # time between the current time and the initalised time - how much time was elasped since last update
        elapsed = now - bucket.refilled_at
        # what the bucket had + what it gained
        bucket.available = min(self._capacity, bucket.available + elapsed * self._refill_per_second)
        bucket.refilled_at = now

        if bucket.available >= spend_units : 
            bucket.available -= spend_units

            return RateLimitResult(allowed=True , remaining=math.floor(bucket.available))

        #how many more units are needed
        units_needed = spend_units - bucket.available
        return RateLimitResult(allowed=False, remaining=0, retry_after_ms=math.ceil(units_needed / self._refill_per_second * 1000))