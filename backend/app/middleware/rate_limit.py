"""
In-memory sliding-window rate limiter middleware.

Applies only to POST /extract — the expensive endpoint.
Uses a per-IP deque of monotonic timestamps; entries older than
RATE_LIMIT_WINDOW seconds are evicted on each check.

No external dependencies (no Redis) — suitable for single-process deployments.
For multi-process / multi-replica deployments switch to a shared backend.
"""
from __future__ import annotations

import time
from collections import defaultdict, deque

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.core.config import RATE_LIMIT_REQUESTS, RATE_LIMIT_WINDOW


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app) -> None:
        super().__init__(app)
        # IP → deque of request timestamps (monotonic clock)
        self._buckets: dict[str, deque[float]] = defaultdict(deque)

    def _client_ip(self, request: Request) -> str:
        """Return the best-guess client IP, honouring X-Forwarded-For."""
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return (request.client.host if request.client else "unknown")

    async def dispatch(self, request: Request, call_next) -> Response:
        # Only rate-limit the extraction endpoint
        if request.method == "POST" and request.url.path == "/extract":
            ip = self._client_ip(request)
            now = time.monotonic()
            bucket = self._buckets[ip]

            # Evict timestamps outside the sliding window
            while bucket and now - bucket[0] > RATE_LIMIT_WINDOW:
                bucket.popleft()

            if len(bucket) >= RATE_LIMIT_REQUESTS:
                return JSONResponse(
                    status_code=429,
                    content={
                        "detail": (
                            f"Rate limit exceeded: max {RATE_LIMIT_REQUESTS} "
                            f"requests per {RATE_LIMIT_WINDOW}s per IP."
                        ),
                        "code": "RATE_LIMIT_EXCEEDED",
                    },
                )

            bucket.append(now)

        return await call_next(request)
