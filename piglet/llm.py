import json
import logging
from dataclasses import dataclass

from openai import AsyncOpenAI

from piglet.config import Settings
from piglet.memory import QAPair

logger = logging.getLogger(__name__)

JSON_REPLY_INSTRUCTION = (
    "Отвечай ТОЛЬКО валидным JSON-объектом с двумя ключами: "
    '"theses" — массив строк, тезисы всего диалога '
    "(каждая пара вопрос/ответ из истории и текущий обмен — кратко, по теме); "
    '"message" — строка, ответ пользователю в чат. '
    "Без markdown и текста вне JSON."
)


@dataclass(frozen=True)
class StructuredReply:
    theses: list[str]
    message: str


class LlmClient:
    def __init__(self, settings: Settings) -> None:
        self._model = settings.openai_model
        self._client = AsyncOpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
        )

    async def reply(
        self,
        system_prompt: str,
        history: list[QAPair],
        user_text: str,
        db_theses: list[str],
    ) -> StructuredReply:
        system_content = _build_system_prompt(system_prompt, db_theses)
        messages: list[dict[str, str]] = [
            {"role": "system", "content": system_content},
        ]
        for turn in history:
            messages.append({"role": "user", "content": turn["question"]})
            messages.append({"role": "assistant", "content": turn["answer"]})
        messages.append({"role": "user", "content": user_text})

        response = await self._client.chat.completions.create(
            model=self._model,
            messages=messages,
            response_format={"type": "json_object"},
        )
        raw = (response.choices[0].message.content or "").strip()
        return _parse_structured_reply(raw)


def _build_system_prompt(system_prompt: str, db_theses: list[str]) -> str:
    parts = [system_prompt]
    if db_theses:
        lines = "\n".join(f"- {thesis}" for thesis in db_theses)
        parts.append(
            "Тезисы из базы данных (накопленные темы диалога с пользователем):\n"
            f"{lines}"
        )
    parts.append(JSON_REPLY_INSTRUCTION)
    return "\n\n".join(parts)


def _parse_structured_reply(raw: str) -> StructuredReply:
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        logger.warning("LLM вернула не-JSON, используем сырой текст как message")
        return StructuredReply(theses=[], message=raw or "(пустой ответ)")

    theses_raw = data.get("theses", [])
    if isinstance(theses_raw, list):
        theses = [str(item).strip() for item in theses_raw if str(item).strip()]
    else:
        theses = [str(theses_raw).strip()] if str(theses_raw).strip() else []

    message = str(data.get("message", "")).strip() or "(пустой ответ)"
    return StructuredReply(theses=theses, message=message)
