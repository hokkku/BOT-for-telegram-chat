import random
import logging
import aiohttp
from config import CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN

logger = logging.getLogger(__name__)

EMOJIS = ["♈", "♉", "♊", "♋", "♌", "♍", "♎", "♏", "♐", "♑", "♒", "♓"]
SIGNS = ["Овен", "Телец", "Близнецы", "Рак", "Лев", "Дева",
         "Весы", "Скорпион", "Стрелец", "Козерог", "Водолей", "Рыбы"]

TEMPLATES = [
    "День подходит для завершения старых дел: одно готовое дело принесёт больше пользы, чем пять начатых.",
    "Не доказывайте правоту любой ценой — лучше направьте энергию в работу, особенно продуктивно до полудня.",
    "Вечером захочется тишины — позвольте себе отдых без дел и без телефона.",
    "Совет опытного коллеги сегодня особенно ценен, даже если он не из вашей сферы.",
    "Позвоните тому, с кем давно не решался вопрос, — пяти минут разговора хватит.",
    "Не принимайте крупных финансовых решений сгоряча — отложите их хотя бы до завтра.",
    "Интуиция обострена: прислушайтесь к внутреннему голосу при выборе между двумя вариантами.",
    "Напишите список из трёх дел и сделайте их по порядку — к вечеру будет повод погордиться собой.",
    "Новые знакомства могут оказаться полезными, но чужие секреты не рассказывайте даже близким.",
    "Займитесь домом: что-нибудь почините или разберите шкаф — это успокаивает.",
    "Вечером возможна хорошая новость издалека — не пропустите важное сообщение.",
    "Ешьте вовремя и пейте воду: сегодня телу нужно чуть больше заботы, чем обычно.",
]

AI_URL = f"https://api.cloudflare.com/client/v4/accounts/{CLOUDFLARE_ACCOUNT_ID}/ai/run/@cf/meta/llama-3.1-8b-instruct"

HEADERS = {
    "Authorization": f"Bearer {CLOUDFLARE_API_TOKEN}",
    "Content-Type": "application/json"
}


async def generate_horoscope() -> str:
    if not CLOUDFLARE_ACCOUNT_ID or not CLOUDFLARE_API_TOKEN:
        logger.warning("⚠️ Cloudflare ключи не найдены, использую запасной гороскоп")
        return _fallback_horoscope()

    prompt = (
        "Составь краткий гороскоп на сегодня для всех 12 знаков зодиака "
        "(Овен, Телец, Близнецы, Рак, Лев, Дева, Весы, Скорпион, Стрелец, Козерог, Водолей, Рыбы). "
        "Формат для каждого:[Название знака]\n[2-3 предложения практического совета]. "
        "Раздели знаки пустой строкой. Тон: дружелюбный, практичный, без эзотерики. Отвечай строго на русском."
    )

    payload = {
        "messages": [
            {"role": "system", "content": "Ты — дружелюбный астролог-практик."},
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 1500,
        "temperature": 0.8
    }

    try:
        logger.info("🔮 Запрашиваю гороскоп у Cloudflare Workers AI (Llama 3.1 8B)...")

        async with aiohttp.ClientSession() as session:
            async with session.post(
                    AI_URL,
                    json=payload,
                    headers=HEADERS,
                    timeout=aiohttp.ClientTimeout(total=30)
            ) as resp:
                logger.info(f"Статус ответа: {resp.status}")

                if resp.status == 200:
                    data = await resp.json()
                    text = data.get("result", {}).get("response", "")

                    if text and len(text) > 100:
                        logger.info(f"✅ Гороскоп от Cloudflare получен успешно ({len(text)} символов)")
                        return text.strip()
                    else:
                        logger.warning("⚠️ Cloudflare вернул пустой ответ")
                else:
                    error_text = await resp.text()
                    logger.error(f"❌ Ошибка {resp.status}: {error_text[:200]}")

    except Exception as e:
        logger.error(f"❌ Ошибка Cloudflare: {e}")

    logger.info("📝 Использую запасной гороскоп из шаблонов")
    return _fallback_horoscope()


def _fallback_horoscope() -> str:
    blocks = []
    for i, sign in enumerate(SIGNS):
        a, b = random.sample(TEMPLATES, 2)
        blocks.append(f"{EMOJIS[i]} {sign}\n{a} {b}")
    return "\n\n".join(blocks)
