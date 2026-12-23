from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from services.quotes import get_quote

router = Router()


@router.message(Command("quote"))
async def cmd_quote(message: Message, reply_markup=None):
    text, author = await get_quote()
    await message.answer(f"✨ Цитата дня:\n\n«{text}»\n— {author}",
                         reply_markup=reply_markup)