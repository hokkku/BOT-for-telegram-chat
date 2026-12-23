from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot

from services.chat_storage import load_chats
from services.morning_post import build_morning_text

scheduler = AsyncIOScheduler()


async def send_morning_post(bot: Bot, chat_id: int):
    try:
        header, part = await build_morning_text()
        full = header + "\n\n" + part
        if len(full) <= 4096:
            await bot.send_message(chat_id, full)
        else:
            await bot.send_message(chat_id, header)
            await bot.send_message(chat_id, part)
    except Exception as e:
        print(f"Ошибка автопостинга в чат {chat_id}: {e}")


async def broadcast_morning(bot: Bot):
    chats = load_chats()
    if not chats:
        print("⚠️ Нет сохранённых чатов для автопостинга")
        return
    print(f"📤 Рассылаю утренний пост в {len(chats)} чат(ов)...")
    for chat_id in chats:
        await send_morning_post(bot, chat_id)


def setup_scheduler(bot: Bot):
    scheduler.add_job(
        broadcast_morning, trigger="cron", hour=23, minute=4,
        args=[bot], id="morning_post",
        name="Ежедневный утренний пост", replace_existing=True,
    )
    scheduler.start()
    print("✅ Планировщик запущен: пост в 6:00 утра во все чаты")