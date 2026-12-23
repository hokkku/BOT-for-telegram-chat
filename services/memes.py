import random
import logging
import time
import aiohttp

logger = logging.getLogger(__name__)

SUBREDDITS = ["memes", "dankmemes", "wholesomememes", "me_irl", "Pikabu"]

_cache = []           # накопленные мемы, чтобы не дёргать Reddit каждый раз
_last_fetch = 0.0     # время последнего запроса к Reddit
FETCH_COOLDOWN = 60   # не чаще раза в минуту


async def _from_reddit(session):
    """Один запрос = пачка мемов (кладём в кэш)."""
    sub = random.choice(SUBREDDITS)
    url = f"https://www.reddit.com/r/{sub}/hot.json?limit=100&raw_json=1"
    headers = {"User-Agent": "telegram-marmelad-bot/1.0 (by /u/marmelad)"}
    async with session.get(url, headers=headers,
                           timeout=aiohttp.ClientTimeout(total=15)) as resp:
        logger.info(f"Reddit r/{sub}: статус {resp.status}")
        if resp.status != 200:
            return []
        data = await resp.json()

    out = []
    for child in data.get("data", {}).get("children", []):
        d = child.get("data", {})
        if d.get("over_18") or d.get("stickied"):
            continue
        u = d.get("url_overridden_by_dest") or d.get("url", "")
        if d.get("post_hint") == "image" or u.startswith("https://i.redd.it"):
            out.append((u, d.get("title", ""), sub))
    return out


async def _from_memeapi(session):
    async with session.get("https://meme-api.com/gimme",
                           timeout=aiohttp.ClientTimeout(total=15)) as resp:
        logger.info(f"meme-api: статус {resp.status}")
        if resp.status != 200:
            return None
        d = await resp.json()
    if d.get("nsfw"):
        return None
    return d.get("url"), d.get("title", ""), d.get("subreddit", "memes")


async def _from_imgflip(session):
    """Гарантированный источник — классические мемы imgflip (без ключа)."""
    async with session.get("https://api.imgflip.com/get_memes",
                           timeout=aiohttp.ClientTimeout(total=15)) as resp:
        if resp.status != 200:
            return None
        d = await resp.json()
    memes = d.get("data", {}).get("memes", [])
    if not memes:
        return None
    m = random.choice(memes)
    return m.get("url"), m.get("name", "Мем"), "imgflip"


async def get_meme():
    global _last_fetch

    # 1) Есть накопленные мемы — отдаём из кэша, Reddit не трогаем
    if _cache:
        return _cache.pop(random.randrange(len(_cache)))

    try:
        async with aiohttp.ClientSession() as session:
            # 2) Reddit — не чаще раза в минуту
            if time.time() - _last_fetch > FETCH_COOLDOWN:
                _last_fetch = time.time()
                posts = await _from_reddit(session)
                if posts:
                    random.shuffle(posts)
                    _cache.extend(posts[1:])  # остальные — в кэш
                    logger.info(f"✅ Reddit дал {len(posts)} мемов, кэш пополнен")
                    return posts[0]

            # 3) meme-api
            result = await _from_memeapi(session)
            if result:
                return result

            # 4) imgflip — работает всегда
            logger.info("Reddit/meme-api молчат, беру imgflip")
            return await _from_imgflip(session)
    except Exception as e:
        logger.error(f"❌ Ошибка мемов: {e}")
        return None