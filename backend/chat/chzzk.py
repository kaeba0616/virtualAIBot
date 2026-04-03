import asyncio
import logging
from dataclasses import dataclass

from chzzkpy.chat import ChatClient, ChatMessage as ChzzkChatMessage, DonationMessage

logger = logging.getLogger(__name__)


@dataclass
class ChatMessage:
    username: str
    text: str
    platform: str
    is_donation: bool = False
    amount: int = 0


class ChzzkChatListener:
    def __init__(self, channel_id: str):
        self.channel_id = channel_id
        self._client: ChatClient | None = None
        self._callback = None

    async def start(self, callback):
        if not self.channel_id:
            logger.warning("Chzzk channel ID not configured, skipping")
            return

        self._callback = callback
        self._client = ChatClient(self.channel_id)

        @self._client.event
        async def on_chat(message: ChzzkChatMessage):
            msg = ChatMessage(
                username=message.profile.nickname if message.profile else "익명",
                text=message.content,
                platform="chzzk",
            )
            await self._callback(msg)

        @self._client.event
        async def on_donation(message: DonationMessage):
            msg = ChatMessage(
                username=message.profile.nickname if message.profile else "익명",
                text=message.content or "후원 감사합니다!",
                platform="chzzk",
                is_donation=True,
                amount=message.extras.pay_amount if message.extras else 0,
            )
            await self._callback(msg)

        logger.info(f"Starting Chzzk chat listener for channel: {self.channel_id}")

        try:
            await self._client.run()
        except Exception as e:
            logger.error(f"Chzzk chat error: {e}")

    def stop(self):
        if self._client:
            asyncio.create_task(self._client.close())
