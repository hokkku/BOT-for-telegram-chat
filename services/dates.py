from datetime import date

WEEKDAYS = {0: "понедельник", 1: "вторник", 2: "среда", 3: "четверг",
            4: "пятница", 5: "суббота", 6: "воскресенье"}
MONTHS = {1: "января", 2: "февраля", 3: "марта", 4: "апреля", 5: "мая", 6: "июня",
          7: "июля", 8: "августа", 9: "сентября", 10: "октября", 11: "ноября", 12: "декабря"}


def plural_days(n: int) -> str:
    if n % 10 == 1 and n % 100 != 11:
        return "день"
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return "дня"
    return "дней"


def get_date_info():
    today = date.today()
    date_str = f"{WEEKDAYS[today.weekday()]}, {today.day} {MONTHS[today.month]} {today.year} года"
    new_year = date(today.year + 1, 1, 1)
    days_left = (new_year - today).days
    return date_str, days_left