import asyncio
import logging

from aiogram import Bot, Dispatcher, BaseMiddleware

from config import BOT_TOKEN
from handlers.morning import router as morning_router
from handlers.quote import router as quote_router
from handlers.menu import router as menu_router
from handlers.magic import router as magic_router
from services.chat_storage import save_chat


class ChatTrackerMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        chat = getattr(event, "chat", None)
        if chat and chat.type in ("group", "supergroup"):
            save_chat(chat.id)
        return await handler(event, data)


async def main():
    logging.basicConfig(level=logging.INFO)

    if not BOT_TOKEN:
        raise SystemExit("Токен не найден! Проверь файл .env в корне проекта.")

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    dp.message.outer_middleware(ChatTrackerMiddleware())
    dp.include_routers(morning_router, quote_router, menu_router, magic_router)

    from services.scheduler import setup_scheduler
    setup_scheduler(bot)

    await bot.delete_webhook(drop_pending_updates=True)
    print("✅ Бот запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Бот остановлен.")