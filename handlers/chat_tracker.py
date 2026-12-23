from aiogram import Router
from aiogram.types import Message

from services.chat_storage import save_chat

router = Router()

@router.message()
async def track_chat(message: Message):
    if message.chat.type in ["group", "supergroup"]:
        save_chat(message.chat.id)