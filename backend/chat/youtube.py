import asyncio
import logging
from dataclasses import dataclass

import pytchat

logger = logging.getLogger(__name__)


@dataclass
class ChatMessage:
    username: str
    text: str
    platform: str
    is_donation: bool = False
    amount: int = 0


class YouTubeChatListener:
    def __init__(self, video_id: str):
        self.video_id = video_id
        self._chat: pytchat.LiveChat | None = None
        self._running = False

    async def start(self, callback):
        if not self.video_id:
            logger.warning("YouTube video ID not configured, skipping")
            return

        self._running = True
        logger.info(f"Starting YouTube chat listener for video: {self.video_id}")

        try:
            self._chat = pytchat.create(video_id=self.video_id)

            while self._running and self._chat.is_alive():
                for item in self._chat.get().sync_items():
                    msg = ChatMessage(
                        username=item.author.name,
                        text=item.message,
                        platform="youtube",
                        is_donation=item.amountValue > 0 if hasattr(item, "amountValue") else False,
                        amount=int(item.amountValue) if hasattr(item, "amountValue") and item.amountValue else 0,
                    )
                    await callback(msg)

                await asyncio.sleep(0.5)

        except Exception as e:
            logger.error(f"YouTube chat error: {e}")
        finally:
            self._running = False

    def stop(self):
        self._running = False
        if self._chat:
            self._chat.terminate()
