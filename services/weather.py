import aiohttp
from datetime import date
from config import CITY_NAME, CITY_LAT, CITY_LON, TIMEZONE

WMO = {0: "ясно", 1: "малооблачно", 2: "переменная облачность", 3: "пасмурно",
       45: "туман", 48: "изморозь", 51: "морось", 53: "морось", 55: "морось",
       61: "небольшой дождь", 63: "дождь", 65: "сильный дождь",
       71: "небольшой снег", 73: "снег", 75: "сильный снег", 77: "снег",
       80: "ливень", 81: "ливень", 82: "сильный ливень",
       85: "снегопад", 86: "сильный снегопад", 95: "гроза", 96: "гроза с градом", 99: "гроза с градом"}
SNOW_CODES = (71, 73, 75, 77, 85, 86)
RAIN_CODES = (51, 53, 55, 61, 63, 65, 80, 81, 82, 95, 96, 99)
WMO_SHORT = {0: "ясно", 1: "малообл", 2: "облачно", 3: "пасмурно", 45: "туман",
             48: "изморозь", 51: "морось", 53: "морось", 55: "морось",
             61: "дождь", 63: "дождь", 65: "ливень", 71: "снег", 73: "снег",
             75: "снегопад", 77: "снег", 80: "ливень", 81: "ливень", 82: "ливень",
             85: "снегопад", 86: "снегопад", 95: "гроза", 96: "гроза", 99: "гроза"}
WEEKDAYS_SHORT = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]


async def _current():
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": CITY_LAT, "longitude": CITY_LON,
        "current": "temperature_2m,apparent_temperature,weather_code,wind_gusts_10m",
        "daily": "temperature_2m_max,temperature_2m_min",
        "timezone": TIMEZONE, "wind_speed_unit": "ms", "forecast_days": 1,
    }
    async with aiohttp.ClientSession() as session:
        async with session.get(url, params=params,
                               timeout=aiohttp.ClientTimeout(total=15)) as resp:
            data = await resp.json()
    return data["current"], data["daily"]


def _forecast(cur, daily):
    code = cur["weather_code"]
    desc = WMO.get(code, "облачно")
    t_min = round(daily["temperature_2m_min"][0])
    t_max = round(daily["temperature_2m_max"][0])
    feels = round(cur["apparent_temperature"])
    gusts = round(cur["wind_gusts_10m"])
    text = (f"В {CITY_NAME} сегодня {t_min}…{t_max}° (ощущается до {feels}°). "
            f"В течение дня ожидается {desc}. Ветер: порывы до {gusts} м/с.")
    if code in SNOW_CODES:
        text += " На дорогах возможна гололедица."
    return text, t_max, code


def _advice(t_max, code):
    if code in SNOW_CODES or t_max <= 0:
        return "Одевайтесь теплее и не болейте! 🧣"
    if code in RAIN_CODES:
        return "Не забудьте зонт! ☔"
    if t_max >= 20:
        return "Отличный день для прогулки! 😎"
    return "Одевайтесь по погоде и хорошего дня! 🙂"


async def get_weather() -> str:
    try:
        cur, daily = await _current()
    except Exception:
        return "Сервис погоды временно недоступен — выгляните в окно!"
    text, t_max, code = _forecast(cur, daily)
    return text + " " + _advice(t_max, code)


async def get_weather_block() -> str:
    try:
        cur, daily = await _current()
    except Exception:
        return "Погода today загадочная — сервис недоступен Одевайтесь по ситуации!"
    text, t_max, code = _forecast(cur, daily)
    if code in SNOW_CODES or code in RAIN_CODES or t_max <= 0:
        intro = "Погода today так себе, если честно."
    elif t_max >= 15 and code in (0, 1):
        intro = "Погода today радует"
    else:
        intro = "Погода today норм"
    return f"{intro} {text} {_advice(t_max, code)}"


async def get_week_weather() -> str:
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": CITY_LAT, "longitude": CITY_LON,
        "daily": "temperature_2m_max,temperature_2m_min,weather_code,precipitation_probability_max",
        "timezone": TIMEZONE, "forecast_days": 7,
    }
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params,
                                   timeout=aiohttp.ClientTimeout(total=15)) as resp:
                data = await resp.json()
        d = data["daily"]
        fmt = "{:<7}{:<4}{:>5}{:>6}{:>6}  {}"
        lines = [fmt.format("Дата", "Дн", "Ночь", "День", "Осад", "Погода")]
        for i in range(len(d["time"])):
            y, m, dd = map(int, d["time"][i].split("-"))
            wd = WEEKDAYS_SHORT[date(y, m, dd).weekday()]
            desc = WMO_SHORT.get(d["weather_code"][i], "облачно")
            p = d["precipitation_probability_max"][i]
            p = 0 if p is None else p
            lines.append(fmt.format(f"{dd:02d}.{m:02d}", wd,
                                    f"{round(d['temperature_2m_min'][i])}°",
                                    f"{round(d['temperature_2m_max'][i])}°",
                                    f"{p}%", desc))
        return f"📅 <b>Прогноз на 7 дней</b>\n\n<pre>{chr(10).join(lines)}</pre>"
    except Exception:
        return "Сервис погоды временно недоступен 🙈 Попробуй чуть позже."