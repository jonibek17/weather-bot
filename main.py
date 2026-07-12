"""
Точка входа Telegram-бота "Погода".
Запускает бота (long polling), планировщик и лёгкий HTTP-сервер
(health-check), чтобы хостинг не усыплял процесс.
"""

import asyncio
import logging
import os
import sys

from aiogram import Bot
from aiohttp import web
from dotenv import load_dotenv

from bot_handlers import dp
from database import init_db
from scheduler import setup_scheduler

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
PORT = int(os.getenv("PORT", 10000))

if not BOT_TOKEN:
    print("ERROR: BOT_TOKEN not set in .env")
    sys.exit(1)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("weather_bot")


async def health(request):
    """Health-check эндпоинт — сюда будет стучаться UptimeRobot."""
    return web.Response(text="OK")


async def start_web_server():
    """Лёгкий HTTP-сервер, чтобы хостинг видел открытый порт и не усыплял процесс."""
    app = web.Application()
    app.router.add_get("/", health)
    app.router.add_get("/health", health)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", PORT)
    await site.start()
    logger.info(f"Health check server started on port {PORT}")


async def on_startup(bot: Bot):
    """Настройка при запуске бота."""
    logger.info("Bot is starting up...")

    init_db()
    logger.info("Database initialized")

    scheduler = setup_scheduler()
    scheduler.start()
    logger.info("Scheduler started")

    await bot.set_my_commands([
        {"command": "start", "description": "Начать / Start / Boshlash"},
        {"command": "settings", "description": "Настройки / Settings / Sozlamalar"},
        {"command": "forecast", "description": "Погода сейчас / Current weather / Hozirgi ob-havo"},
        {"command": "subscribe", "description": "Купить подписку / Buy subscription / Obuna sotib olish"},
        {"command": "help", "description": "Помощь / Help / Yordam"},
    ])
    logger.info("Bot commands set")


async def main():
    """Главная функция запуска."""
    bot = Bot(token=BOT_TOKEN)

    await start_web_server()
    await on_startup(bot)

    logger.info("Starting polling...")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()
        logger.info("Bot stopped")


if __name__ == "__main__":
    asyncio.run(main())
