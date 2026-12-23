import random
from services.dates import get_date_info
from services.holidays import get_holiday, get_big_holidays_line
from services.weather import get_weather_block
from services.currency import get_currency
from services.horoscope import generate_horoscope

# Ласковые фразочки в стиле Кейна (конферансье цифрового цирка)
CAINE_PHRASES = [
    "мои великолепные звёздочки манежа",
    "мои драгоценные участники цифрового цирка",
    "мои блистательные суперзвёзды арены",
    "мои чудесные зрители и артисты",
    "мои несравненные искромётные участники",
    "мои сладкие мармеладные звёздочки",
    "мои ослепительные бриллианты манежа",
    "мои восхитительные цирковые чудики",
    "мои дорогие конфетти-человечки",
    "мои невероятные фантастические звёзды",
]


async def build_morning_text():
    """Возвращает (header, horoscope_part) утреннего поста."""
    date_str, _ = get_date_info()
    greeting = f"Доброе утро, мои {random.choice(CAINE_PHRASES)}! ❤️"

    date_block = f"Сегодня {date_str}. {get_holiday()}."
    big = get_big_holidays_line()
    if big:
        date_block += "\n" + big

    weather = await get_weather_block()
    rates = await get_currency()
    if rates:
        usd, eur = rates
        rates_block = f"Курс валют:\nДоллар — {usd} ₽\nЕвро — {eur} ₽"
    else:
        rates_block = "Курс валют: сервис ЦБ временно недоступен 🙈"

    horoscope = await generate_horoscope()

    header = f"{greeting}\n{date_block}\n\n{weather}\n\n{rates_block}"
    part = (f"А теперь к гороскопу.\n\n{horoscope}\n\n"
            f"Всем хорошего и продуктивного дня! ❤️")
    return header, part