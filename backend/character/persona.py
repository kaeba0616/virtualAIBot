import logging
from pathlib import Path

import yaml

logger = logging.getLogger(__name__)

DEFAULT_SYSTEM_PROMPT = """너는 라이브 방송을 하는 AI 버츄얼 유튜버야.
시청자들과 재미있게 대화하는 게 네 역할이야.
짧고 자연스럽게 대답해. 한두 문장이면 충분해.
이모티콘은 가끔만 써."""


class CharacterManager:
    def __init__(self, characters_dir: Path):
        self.characters_dir = characters_dir
        self.name: str = "AI봇"
        self.personality: str = ""
        self.speaking_style: str = ""
        self.system_prompt: str = DEFAULT_SYSTEM_PROMPT
        self.blocked_words: list[str] = []

    def load_character(self, character_name: str):
        char_dir = self.characters_dir / character_name
        config_path = char_dir / "config.yaml"
        persona_path = char_dir / "persona.txt"

        if config_path.exists():
            with open(config_path, "r", encoding="utf-8") as f:
                cfg = yaml.safe_load(f) or {}
            self.name = cfg.get("name", self.name)
            self.personality = cfg.get("personality", "")
            self.speaking_style = cfg.get("speaking_style", "")
            self.blocked_words = cfg.get("blocked_words", [])

        if persona_path.exists():
            self.system_prompt = persona_path.read_text(encoding="utf-8").strip()
        else:
            self._build_default_prompt()

        logger.info(f"Loaded character: {self.name}")

    def _build_default_prompt(self):
        parts = [DEFAULT_SYSTEM_PROMPT]
        if self.name:
            parts.append(f"네 이름은 '{self.name}'이야.")
        if self.personality:
            parts.append(f"성격: {self.personality}")
        if self.speaking_style:
            parts.append(f"말투: {self.speaking_style}")
        if self.blocked_words:
            parts.append(f"절대 사용하지 마: {', '.join(self.blocked_words)}")
        self.system_prompt = "\n".join(parts)

    def get_system_prompt(self) -> str:
        return self.system_prompt
