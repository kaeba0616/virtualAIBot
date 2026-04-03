import asyncio
import logging
import time
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class ChatMessage:
    username: str
    text: str
    platform: str
    is_donation: bool = False
    amount: int = 0
    timestamp: float = field(default_factory=time.time)

    @property
    def priority(self) -> int:
        if self.is_donation:
            return 0
        if "?" in self.text or "?" in self.text:
            return 1
        return 2


class ChatManager:
    def __init__(self, min_interval: float = 5.0, max_queue_size: int = 50):
        self.min_interval = min_interval
        self.max_queue_size = max_queue_size
        self._queue: list[ChatMessage] = []
        self._last_response_time: float = 0
        self._lock = asyncio.Lock()
        self._spam_cache: dict[str, float] = {}

    async def add_message(self, msg: ChatMessage):
        if self._is_spam(msg):
            return

        async with self._lock:
            self._queue.append(msg)
            self._queue.sort(key=lambda m: (m.priority, m.timestamp))

            if len(self._queue) > self.max_queue_size:
                self._queue = self._queue[:self.max_queue_size]

    async def get_next_message(self) -> ChatMessage | None:
        now = time.time()
        if now - self._last_response_time < self.min_interval:
            return None

        async with self._lock:
            if not self._queue:
                return None

            msg = self._queue.pop(0)
            self._last_response_time = now
            return msg

    def _is_spam(self, msg: ChatMessage) -> bool:
        key = f"{msg.username}:{msg.text[:20]}"
        now = time.time()

        if key in self._spam_cache and now - self._spam_cache[key] < 3.0:
            return True

        self._spam_cache[key] = now

        old_keys = [k for k, t in self._spam_cache.items() if now - t > 30]
        for k in old_keys:
            del self._spam_cache[k]

        return False
