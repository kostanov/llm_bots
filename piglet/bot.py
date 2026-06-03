import logging

from aiogram import Bot, Dispatcher, F
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from piglet import db
from piglet.config import Settings
from piglet.llm import LlmClient
from piglet.memory import append_turn, clear_user, get_history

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
            "Привет! Я Piglet. Помню последние реплики нашего диалога. "
            "/clear — сбросить память."
        )

    @dp.message(Command("help"))
    async def on_help(message: Message) -> None:
        await message.answer(
            "Отправь текст — отвечу с учётом короткой памяти. /clear — очистить историю."
        )

    @dp.message(Command("clear", ignore_mention=True))
    async def on_clear(message: Message) -> None:
        if not message.from_user:
            await message.answer("Не удалось определить пользователя.")
            return
        user_id = message.from_user.id
        clear_user(user_id)
        deleted = db.clear_theses(user_id)
        logger.info(
            "Очищены память и тезисы (user_id=%s, удалено строк=%s)",
            user_id,
            deleted,
        )
        await message.answer("Память диалога и тезисы в БД очищены.")

    @dp.message(F.text & ~F.text.startswith("/"))
    async def on_text(message: Message) -> None:
        if not message.text or not message.from_user:
            return
        user_id = message.from_user.id
        history = get_history(user_id)
        db_theses = db.get_theses(user_id)

        await _send_typing(message)
        try:
            reply = await llm.reply(
                settings.system_prompt,
                history,
                message.text,
                db_theses,
            )
        except Exception:
            logger.exception("LLM request failed")
            await message.answer("Не удалось получить ответ от LLM. Попробуй позже.")
            return

        if reply.theses:
            logger.info("Тезисы диалога (user_id=%s): %s", user_id, reply.theses)
            db.save_theses(user_id, reply.theses)

        append_turn(
            user_id,
            message.text,
            reply.message,
            settings.max_history_turns,
        )
        await message.answer(reply.message)

    return dp


async def run_bot(settings: Settings) -> None:
    bot = create_bot(settings)
    dp = create_dispatcher(settings)
    await dp.start_polling(bot)
