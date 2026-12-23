import xml.etree.ElementTree as ET
import aiohttp

CBR_URL = "https://www.cbr.ru/scripts/XML_daily.asp"


async def get_currency():
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(CBR_URL, timeout=aiohttp.ClientTimeout(total=15)) as resp:
                raw = await resp.read()  # важно: байты, т.к. XML в кодировке windows-1251

        root = ET.fromstring(raw)
        rates = {}
        for valute in root.findall("Valute"):
            code = valute.findtext("CharCode")
            value = valute.findtext("Value", "0").replace(",", ".")
            rates[code] = float(value)

        usd = f"{rates['USD']:.2f}".replace(".", ",")
        eur = f"{rates['EUR']:.2f}".replace(".", ",")
        return usd, eur
    except Exception:
        return None