from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import (Message, ReplyKeyboardMarkup, KeyboardButton,
                           ReplyKeyboardRemove, ChatMemberUpdated)

from handlers.morning import cmd_morning
from handlers.quote import cmd_quote
from services.weather import get_week_weather
from services.memes import get_meme
from services.chat_storage import save_chat

router = Router()

BTN_MORNING = "🌅 Утренний пост"
BTN_QUOTE = "✨ Цитата дня"
BTN_WEEK = "📅 Прогноз на 7 дней"
BTN_MEME = "😂 Мем"

GREETING = (
    "Привет!\n\n"
    "Вот что я умею:\n"
    "🌅 Утренний пост — погода, курсы и гороскоп от ИИ (кнопка или /morning)\n"
    "✨ Цитата дня — мудрая цитата (кнопка или /quote)\n"
    "📅 Прогноз на 7 дней — таблица погоды (кнопка или /week)\n"
    "😂 Мем — случайный мем из Reddit (кнопка или /meme)\n"
    "🎱 Шар предсказаний — /magic [вопрос]\n\n"

)


def main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_MORNING), KeyboardButton(text=BTN_QUOTE)],
            [KeyboardButton(text=BTN_WEEK), KeyboardButton(text=BTN_MEME)],
        ],
        resize_keyboard=True,
        input_field_placeholder="Нажми кнопку или напиши команду…",
    )


@router.my_chat_member()
async def on_bot_added(event: ChatMemberUpdated):
    chat = event.chat
    if chat.type not in ("group", "supergroup"):
        return
    old = event.old_chat_member.status
    new = event.new_chat_member.status
    if old in ("left", "kicked") and new in ("member", "administrator"):
        save_chat(chat.id)
        await event.bot.send_message(chat.id, GREETING, reply_markup=main_keyboard())


@router.message(Command("start", "menu", "keyboard"))
async def cmd_menu(message: Message):
    await message.answer(GREETING, reply_markup=main_keyboard())


@router.message(Command("hide"))
async def cmd_hide(message: Message):
    await message.answer("Убрал кнопки. Вернуть — /menu",
                         reply_markup=ReplyKeyboardRemove())


@router.message(F.text == BTN_MORNING)
async def btn_morning(message: Message):
    await cmd_morning(message, reply_markup=main_keyboard())


@router.message(F.text == BTN_QUOTE)
async def btn_quote(message: Message):
    await cmd_quote(message, reply_markup=main_keyboard())


@router.message(Command("week"))
@router.message(F.text == BTN_WEEK)
async def cmd_week(message: Message):
    text = await get_week_weather()
    await message.answer(text, parse_mode="HTML", reply_markup=main_keyboard())


@router.message(Command("meme"))
@router.message(F.text == BTN_MEME)
async def cmd_meme(message: Message):
    result = await get_meme()
    if not result:
        await message.answer("Мемы временно недоступны 🙈 Попробуй чуть позже.",
                             reply_markup=main_keyboard())
        return

    url, title, sub = result
    title = (title or "Мем")[:200]
    caption = f"😂 {title}\n\n📍 r/{sub}"
    try:
        await message.answer_photo(photo=url, caption=caption,
                                   reply_markup=main_keyboard())
    except Exception:
        await message.answer(f"😂 {title}\n{url}\n📍 r/{sub}",
                             reply_markup=main_keyboard())