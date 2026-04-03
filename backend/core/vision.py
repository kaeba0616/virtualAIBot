import base64
import logging
from pathlib import Path

import mss
from PIL import Image
from google import genai
from google.genai import types

logger = logging.getLogger(__name__)


class VisionEngine:
    def __init__(self, api_key: str, model: str = "gemini-2.0-flash"):
        self.client = genai.Client(api_key=api_key)
        self.model = model
        self.sct = mss.mss()

    async def capture_screen(self, monitor_index: int = 1) -> bytes:
        monitor = self.sct.monitors[monitor_index]
        screenshot = self.sct.grab(monitor)
        img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
        img.thumbnail((1024, 1024))

        import io
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=70)
        return buffer.getvalue()

    async def analyze_screen(self, prompt: str = "화면에 무엇이 보이는지 한국어로 설명해줘.") -> str:
        try:
            image_bytes = await self.capture_screen()

            response = await self.client.aio.models.generate_content(
                model=self.model,
                contents=[
                    types.Content(
                        role="user",
                        parts=[
                            types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg"),
                            types.Part(text=prompt),
                        ],
                    )
                ],
                config=types.GenerateContentConfig(
                    max_output_tokens=300,
                ),
            )
            return response.text or "화면을 분석할 수 없었어요."

        except Exception as e:
            logger.error(f"Vision analysis failed: {e}")
            return "화면을 보는 데 문제가 생겼어요!"
