import json
import os
from pathlib import Path

CHATS_FILE = Path(__file__).parent.parent / "chats.json"


def load_chats() -> list:
    if CHATS_FILE.exists():
        try:
            with open(CHATS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []


def save_chat(chat_id: int):
    chats = load_chats()
    if chat_id not in chats:
        chats.append(chat_id)
        with open(CHATS_FILE, "w", encoding="utf-8") as f:
            json.dump(chats, f)
        print(f"✅ Добавлен чат {chat_id} в список автопостинга")