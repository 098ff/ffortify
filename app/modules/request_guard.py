import threading
import time
from contextlib import contextmanager


class RequestGuard:
    """
    Thread-safe per-user in-flight lock + per-action cooldown debounce.
    Prevents rapid duplicate taps from hammering MongoDB or sending duplicate LINE replies.
    """

    def __init__(self, default_cooldown: float = 2.5, stale_timeout: float = 30.0):
        self.default_cooldown = default_cooldown
        self.stale_timeout = stale_timeout
        self._lock = threading.Lock()
        self._in_flight: dict[str, float] = {}
        self._last_completed: dict[tuple[str, str], float] = {}

    def _prune_expired(self, now: float) -> None:
        cutoff = now - max(self.default_cooldown * 4, 30.0)
        stale_keys = [k for k, ts in self._last_completed.items() if ts < cutoff]
        for k in stale_keys:
            self._last_completed.pop(k, None)

    def reset(self) -> None:
        """Clear all locks and cooldown state (useful for unit tests)."""
        with self._lock:
            self._in_flight.clear()
            self._last_completed.clear()

    @contextmanager
    def guard(self, user_id: str, action_key: str, cooldown_seconds: float | None = None):
        """
        Yield True if the request should be processed, or False if it should be dropped silently
        because the user already has a request in flight or tapped the same action too recently.
        """
        if not user_id:
            yield True
            return

        cooldown = self.default_cooldown if cooldown_seconds is None else cooldown_seconds
        now = time.monotonic()

        with self._lock:
            started_at = self._in_flight.get(user_id)
            if started_at is not None and (now - started_at) < self.stale_timeout:
                yield False
                return

            last_ts = self._last_completed.get((user_id, action_key))
            if last_ts is not None and (now - last_ts) < cooldown:
                yield False
                return

            self._in_flight[user_id] = now

        try:
            yield True
        finally:
            done_ts = time.monotonic()
            with self._lock:
                self._in_flight.pop(user_id, None)
                self._last_completed[(user_id, action_key)] = done_ts
                self._prune_expired(done_ts)


request_guard = RequestGuard(default_cooldown=2.5, stale_timeout=30.0)
