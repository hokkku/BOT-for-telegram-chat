import random
import logging
import aiohttp
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

FALLBACK = [
    ("Единственный способ делать великую работу — любить то, что вы делаете.", "Стив Джобс"),
    ("Пока это не сделано, это всегда кажется невозможным.", "Нельсон Мандела"),
    ("Успех — это умение двигаться от неудачи к неудаче, не теряя энтузиазма.", "Уинстон Черчилль"),
    ("Не смотрите на часы; делайте то, что делают они. Идите вперёд.", "Сэм Левенсон"),
    ("Путешествие в тысячу ли начинается с первого шага.", "Лао-цзы"),
]


async def get_quote() -> tuple[str, str]:
    url = "https://citaty.info/random/"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

    try:
        logger.info("📚 Запрашиваю цитату с citaty.info...")

        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                if resp.status != 200:
                    logger.warning(f"⚠️ Сайт вернул статус {resp.status}")
                    return random.choice(FALLBACK)

                html = await resp.text()

        soup = BeautifulSoup(html, 'lxml')
        article = soup.find('article')

        if not article:
            logger.warning("⚠️ Не найден article с цитатой")
            return random.choice(FALLBACK)

        text_div = article.find('div', class_='field-name-body')
        if not text_div:
            logger.warning("⚠️ Не найден текст цитаты")
            return random.choice(FALLBACK)
        quote_text = text_div.get_text().strip()
        quote_text = '\n'.join([line.strip() for line in quote_text.split('\n') if line.strip()])

        author = "Неизвестный автор"
        for a in article.find_all('a', href=True):
            if '/man/' in a['href']:
                author = a.get_text().strip()
                break

        if quote_text and len(quote_text) > 10:
            logger.info(f"✅ Цитата получена: {author}")
            return quote_text, author
        else:
            logger.warning("⚠️ Цитата слишком короткая")
            return random.choice(FALLBACK)

    except Exception as e:
        logger.error(f"❌ Ошибка при парсинге citaty.info: {e}")

    return random.choice(FALLBACK)