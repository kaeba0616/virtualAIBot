import base64
import io
import logging

import edge_tts

logger = logging.getLogger(__name__)


class TTSEngine:
    def __init__(self, voice: str = "ko-KR-SunHiNeural", rate: str = "+0%"):
        self.voice = voice
        self.rate = rate

    async def synthesize(self, text: str) -> str | None:
        if not text.strip():
            return None

        try:
            communicate = edge_tts.Communicate(text, self.voice, rate=self.rate)
            audio_buffer = io.BytesIO()

            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_buffer.write(chunk["data"])

            audio_bytes = audio_buffer.getvalue()
            if not audio_bytes:
                return None

            return base64.b64encode(audio_bytes).decode("utf-8")

        except Exception as e:
            logger.error(f"TTS synthesis failed: {e}")
            return None
