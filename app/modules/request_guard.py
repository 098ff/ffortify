import threading
import time
from contextlib import contextmanager


class RequestGuard:
    """
    Thread-safe per-user in-flight lock, per-action cooldown debounce,
    and one-time confirmation token registry.
    """

    def __init__(self, default_cooldown: float = 2.5, stale_timeout: float = 30.0):
        self.default_cooldown = default_cooldown
        self.stale_timeout = stale_timeout
        self._lock = threading.Lock()
        self._in_flight: dict[str, float] = {}
        self._last_completed: dict[tuple[str, str], float] = {}
        self._consumed_tokens: dict[str, float] = {}

    def _prune_expired(self, now: float) -> None:
        cutoff = now - max(self.default_cooldown * 4, 30.0)
        for k in [k for k, ts in self._last_completed.items() if ts < cutoff]:
            self._last_completed.pop(k, None)

        token_cutoff = now - 900.0  # Keep consumed confirmation IDs for 15 minutes
        for tok in [tok for tok, ts in self._consumed_tokens.items() if ts < token_cutoff]:
            self._consumed_tokens.pop(tok, None)

    def reset(self) -> None:
        """Clear all locks, cooldowns, and consumed tokens (for unit tests)."""
        with self._lock:
            self._in_flight.clear()
            self._last_completed.clear()
            self._consumed_tokens.clear()

    def consume_once(self, token: str) -> bool:
        """
        Mark a one-time confirmation token as used.
        Returns True on first use, False if it was already consumed.
        """
        if not token:
            return True
        now = time.monotonic()
        with self._lock:
            self._prune_expired(now)
            if token in self._consumed_tokens:
                return False
            self._consumed_tokens[token] = now
            return True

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
