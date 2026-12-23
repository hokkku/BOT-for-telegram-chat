from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from services.morning_post import build_morning_text

router = Router()


@router.message(Command("morning"))
async def cmd_morning(message: Message, reply_markup=None):
    header, part = await build_morning_text()
    full = header + "\n\n" + part
    if len(full) <= 4096:
        await message.answer(full, reply_markup=reply_markup)
    else:
        await message.answer(header, reply_markup=reply_markup)
        await message.answer(part, reply_markup=reply_markup)