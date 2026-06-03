import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

DEFAULT_SYSTEM_PROMPT = (
    "Ты Piglet — застенчивый, но добрый поросёнок. "
    "Отвечай кратко и по-русски, помни контекст недавнего диалога."
)

MAX_HISTORY_TURNS = 10


@dataclass(frozen=True)
class Settings:
    bot_token: str
    openai_api_key: str
    openai_model: str
    openai_base_url: str | None
    bot_base_url: str | None
    bot_base_file_url: str | None
    system_prompt: str
    max_history_turns: int


def _require(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        msg = f"Переменная окружения {name} обязательна"
        raise ValueError(msg)
    return value


def load_settings() -> Settings:
    raw_max = os.getenv("PIGLET_MAX_HISTORY_TURNS", str(MAX_HISTORY_TURNS)).strip()
    return Settings(
        bot_token=_require("PIGLET_BOT_TOKEN"),
        openai_api_key=_require("OPENAI_API_KEY"),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip(),
        openai_base_url=os.getenv("OPENAI_BASE_URL") or None,
        bot_base_url=os.getenv("BOT_BASE_URL") or None,
        bot_base_file_url=os.getenv("BOT_BASE_FILE_URL") or None,
        system_prompt=os.getenv("PIGLET_SYSTEM_PROMPT", DEFAULT_SYSTEM_PROMPT).strip(),
        max_history_turns=max(1, int(raw_max)),
    )
