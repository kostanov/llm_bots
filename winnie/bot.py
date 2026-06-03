import logging

from aiogram import Bot, Dispatcher, F
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from winnie.config import Settings
from winnie.llm import LlmClient

logger = logging.getLogger(__name__)


def create_bot(settings: Settings) -> Bot:
    if settings.bot_base_url:
        api = TelegramAPIServer.from_base(settings.bot_base_url)
        if settings.bot_base_file_url:
            file_base = settings.bot_base_file_url.rstrip("/")
            api = TelegramAPIServer(
                base=api.base,
                file=f"{file_base}/file/bot{{token}}/{{path}}",
            )
        session = AiohttpSession(api=api)
        return Bot(token=settings.bot_token, session=session)
    return Bot(token=settings.bot_token)


async def _send_typing(message: Message) -> None:
    try:
        await message.bot.send_chat_action(message.chat.id, "typing")
    except Exception:
        logger.debug("send_chat_action недоступен (часто у эмулятора)", exc_info=True)


def create_dispatcher(settings: Settings) -> Dispatcher:
    llm = LlmClient(settings)
    dp = Dispatcher()

    @dp.message(CommandStart())
    async def on_start(message: Message) -> None:
        await message.answer(
            "Привет! Я Winnie-the-Pooh. Пиши сообщение — отвечу без памяти прошлых реплик."
        )

    @dp.message(Command("help"))
    async def on_help(message: Message) -> None:
        await message.answer(
            "Отправь текст — получишь ответ LLM. История диалога не сохраняется."
        )

    @dp.message(F.text)
    async def on_text(message: Message) -> None:
        if not message.text or not message.from_user:
            return
        await _send_typing(message)
        try:
            answer = await llm.reply(settings.system_prompt, message.text)
        except Exception:
            logger.exception("LLM request failed")
            await message.answer("Не удалось получить ответ от LLM. Попробуй позже.")
            return
        await message.answer(answer or "(пустой ответ)")

    return dp


async def run_bot(settings: Settings) -> None:
    bot = create_bot(settings)
    dp = create_dispatcher(settings)
    await dp.start_polling(bot)
