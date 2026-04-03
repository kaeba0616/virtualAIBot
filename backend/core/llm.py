import json
import logging
import re
from abc import ABC, abstractmethod

from google import genai
from google.genai import types

logger = logging.getLogger(__name__)

EMOTION_INSTRUCTION = """
응답할 때 반드시 아래 형식을 따라주세요:
[감정: <emotion>]
<실제 응답 텍스트>

사용 가능한 감정: neutral, happy, sad, angry, surprised, thinking, excited, shy
"""


class BaseLLMClient(ABC):
    @abstractmethod
    async def generate(self, messages: list[dict]) -> dict:
        """Return {"text": str, "emotion": str}"""
        ...


class LLMClient(BaseLLMClient):
    def __init__(self, api_key: str, model: str, system_prompt: str):
        self.client = genai.Client(api_key=api_key)
        self.model = model
        self.system_prompt = system_prompt + "\n\n" + EMOTION_INSTRUCTION

    async def generate(self, messages: list[dict]) -> dict:
        contents = []
        for msg in messages:
            role = "user" if msg["role"] == "user" else "model"
            contents.append(types.Content(role=role, parts=[types.Part(text=msg["content"])]))

        try:
            response = await self.client.aio.models.generate_content(
                model=self.model,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=self.system_prompt,
                    temperature=0.8,
                    max_output_tokens=300,
                ),
            )

            raw_text = response.text or ""
            return self._parse_response(raw_text)

        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            return {"text": "앗, 잠깐 오류가 났어요! 다시 말해주세요~", "emotion": "surprised"}

    def _parse_response(self, raw_text: str) -> dict:
        emotion = "neutral"
        text = raw_text.strip()

        match = re.match(r"\[감정:\s*(\w+)\]\s*(.*)", text, re.DOTALL)
        if match:
            emotion = match.group(1).strip()
            text = match.group(2).strip()

        return {"text": text, "emotion": emotion}
