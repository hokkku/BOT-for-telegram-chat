from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message
from services.magic_ball import ask
from handlers.menu import main_keyboard

router = Router()

@router.message(Command("magic"))
async def cmd_magic(message: Message, command: CommandObject):
    question = (command.args or "").strip()
    await message.answer(ask(question), parse_mode="HTML",
                         reply_markup=main_keyboard())