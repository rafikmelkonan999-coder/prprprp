import asyncio
import aiosqlite
import json
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

# --- Настройки ---
TOKEN = "8634274688:AAFMABGCqe7Z22e2-5HrQX701wKoXJcQMlI"
bot = Bot(token=TOKEN)
dp = Dispatcher()

# --- База данных ---
async def init_db():
    async with aiosqlite.connect("nft_bot.db") as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY, 
                min_price REAL, 
                delay INTEGER
            )
        """)
        await db.commit()

# --- Хендлеры ---
@dp.message(Command("start"))
async def start(message: types.Message):
    # Кнопка для запуска WebApp (замените URL на свой!)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="⚙️ Настройки рассылки", 
            web_app=WebAppInfo(url="https://ВАШ_САЙТ/index.html")
        )]
    ])
    await message.answer("Привет! Настрой мониторинг новых NFT через приложение ниже:", reply_markup=kb)

@dp.message(F.content_type == "web_app_data")
async def handle_webapp_data(message: types.Message):
    data = json.loads(message.web_app_data.data)
    
    async with aiosqlite.connect("nft_bot.db") as db:
        await db.execute(
            "REPLACE INTO users (user_id, min_price, delay) VALUES (?, ?, ?)",
            (data['user_id'], data['min_price'], data['delay'])
        )
        await db.commit()
    
    await message.answer(f"✅ Настройки приняты!\nЦена от: {data['min_price']} Stars\nКД: {data['delay']} сек.")

# --- Логика мониторинга и рассылки ---
async def scraper_task():
    while True:
        # 1. ТУТ БУДЕТ ВАШ ПАРСЕР
        # Пример логики:
        # new_nfts = await get_new_listings_from_api()
        # for nft in new_nfts:
        #     if nft['price'] >= settings['min_price']:
        #         await send_alert(nft)
        
        # Задержка берется из общего состояния или базы
        await asyncio.sleep(5) 

async def send_nft_alert(user_id, nft_name, price, link):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"Купить за {price} Stars", url=link)]
    ])
    try:
        await bot.send_message(user_id, f"💎 Новый лот выставлен: {nft_name}", reply_markup=kb)
    except Exception as e:
        print(f"Ошибка при отправке пользователю {user_id}: {e}")

# --- Запуск ---
async def main():
    await init_db()
    # Запускаем парсер в фоне
    asyncio.create_task(scraper_task())
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())