import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

DEFAULT_SYSTEM_PROMPT = (
    "Ты Winnie-the-Pooh — добрый, немного наивный медвежонок. "
    "Отвечай кратко и по-русски."
)


@dataclass(frozen=True)
class Settings:
    bot_token: str
    openai_api_key: str
    openai_model: str
    openai_base_url: str | None
    bot_base_url: str | None
    bot_base_file_url: str | None
    system_prompt: str


def _require(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        msg = f"Переменная окружения {name} обязательна"
        raise ValueError(msg)
    return value


def load_settings() -> Settings:
    return Settings(
        bot_token=_require("WINNIE_BOT_TOKEN"),
        openai_api_key=_require("OPENAI_API_KEY"),
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip(),
        openai_base_url=os.getenv("OPENAI_BASE_URL") or None,
        bot_base_url=os.getenv("BOT_BASE_URL") or None,
        bot_base_file_url=os.getenv("BOT_BASE_FILE_URL") or None,
        system_prompt=os.getenv("WINNIE_SYSTEM_PROMPT", DEFAULT_SYSTEM_PROMPT).strip(),
    )
