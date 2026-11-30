"""In-memory sliding-window rate limiting for the auth endpoints.

State lives in the process, which is fine for a single API instance (Render free
tier). With several instances or workers each keeps its own counts, so the
effective limit multiplies — move to Redis/Postgres if the API ever scales out.
"""

import math
import time
from collections import deque

from fastapi import HTTPException, Request, status

from .config import settings

# Bounds memory under a flood of distinct keys; stale keys are swept past this.
_SWEEP_THRESHOLD = 10_000


class RateLimiter:
    """At most `limit` hits per `window_seconds` for each key."""

    def __init__(self, name: str, limit: int, window_seconds: int) -> None:
        self.name = name
        self.limit = limit
        self.window = window_seconds
        self._hits: dict[str, deque[float]] = {}

    def _recent(self, key: str, now: float) -> deque[float]:
        hits = self._hits.setdefault(key, deque())
        while hits and hits[0] <= now - self.window:
            hits.popleft()
        return hits

    def retry_after(self, key: str) -> int | None:
        """Seconds until `key` may try again, or None if it is under the limit."""
        now = time.monotonic()
        hits = self._recent(key, now)
        if len(hits) < self.limit:
            return None
        return max(1, math.ceil(hits[0] + self.window - now))

    def hit(self, key: str) -> None:
        now = time.monotonic()
        self._recent(key, now).append(now)
        if len(self._hits) > _SWEEP_THRESHOLD:
            self._sweep(now)

    def reset(self, key: str) -> None:
        self._hits.pop(key, None)

    def _sweep(self, now: float) -> None:
        stale = [k for k, h in self._hits.items() if not h or h[-1] <= now - self.window]
        for key in stale:
            del self._hits[key]


def client_ip(request: Request) -> str:
    """The caller's IP. Behind Render's proxy the socket peer is the proxy, so
    trust the last X-Forwarded-For entry (the one the proxy itself appended)."""
    if settings.behind_proxy:
        forwarded = request.headers.get("x-forwarded-for", "")
        last = forwarded.rsplit(",", 1)[-1].strip()
        if last:
            return last
    return request.client.host if request.client else "unknown"


def enforce(limiter: RateLimiter, key: str) -> None:
    """429 with Retry-After when `key` is over the limit."""
    wait = limiter.retry_after(key) if settings.rate_limit_enabled else None
    if wait is None:
        return
    minutes = math.ceil(wait / 60)
    raise HTTPException(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        detail=f"Demasiados intentos. Probá de nuevo en {minutes} min.",
        headers={"Retry-After": str(wait)},
    )


# Login counts only failures, per IP and per account (so spreading guesses over
# many IPs still hits the per-account cap). A success clears the account count.
login_by_ip = RateLimiter("login-ip", limit=20, window_seconds=15 * 60)
login_by_email = RateLimiter("login-email", limit=8, window_seconds=15 * 60)
register_by_ip = RateLimiter("register-ip", limit=10, window_seconds=60 * 60)
invite_preview_by_ip = RateLimiter("invite-preview-ip", limit=30, window_seconds=15 * 60)
password_change_by_user = RateLimiter("password-change", limit=8, window_seconds=15 * 60)
