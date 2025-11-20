import logging
import json
import os
from aiogram import Bot, Dispatcher, types
from aiogram.utils import executor

API_TOKEN = os.getenv("BOT_TOKEN")

REQUIRED_CHANNELS = [
    "nutsgirl",
    "zagruzchik",
    "1offer",
    "2offer",
    "3offer"
]

DB_FILE = "users.json"

def load_db():
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, "w") as f:
            json.dump({}, f)
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_db(db):
    with open(DB_FILE, "w") as f:
        json.dump(db, f, indent=4)

db = load_db()

logging.basicConfig(level=logging.INFO)
bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot)

async def check_subscriptions(user_id):
    for channel in REQUIRED_CHANNELS:
        try:
            chat_member = await bot.get_chat_member(f"@{channel}", user_id)
            if chat_member.status not in ("member", "administrator", "creator"):
                return False
        except Exception:
            return False
    return True

@dp.message_handler(commands=["start"])
async def start_cmd(message: types.Message):
    user_id = str(message.from_user.id)

    if user_id not in db:
        db[user_id] = {"free_used": False}
        save_db(db)

    text = (
        "👋 Привет! Отправь фото, и я превращу его в аниме-стиль.\n\n"
        "✨ *Первая обработка — бесплатно!*\n"
        "Для дальнейших обработок нужна подписка на 5 каналов."
    )
    await message.answer(text, parse_mode="Markdown")

@dp.message_handler(content_types=["photo"])
async def handle_photo(message: types.Message):
    user_id = str(message.from_user.id)

    if user_id not in db:
        db[user_id] = {"free_used": False}
        save_db(db)

    if not db[user_id]["free_used"]:
        db[user_id]["free_used"] = True
        save_db(db)
        await message.answer("🎁 Первая обработка бесплатно! Обрабатываю...")
        return await process_photo(message)

    subscribed = await check_subscriptions(message.from_user.id)
    if not subscribed:
        text = (
            "⚠ Чтобы продолжить, подпишись на каналы:\n\n" +
            "\n".join([f"👉 @{c}" for c in REQUIRED_CHANNELS]) +
            "\n\nПосле подписки — отправь фото снова!"
        )
        return await message.answer(text)

    await message.answer("✨ Подписки подтверждены! Обрабатываю фото…")
    await process_photo(message)

async def process_photo(message):
    await message.answer("💫 Фото обработано (пока заглушка).")

if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)
