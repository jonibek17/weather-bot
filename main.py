"""
Точка входа Telegram-бота "Погода".
Запускает бота, настраивает планировщик и обрабатывает сигналы.
"""

import asyncio
import logging
import os
import signal
import sys

from aiogram import Bot, Dispatcher
from dotenv import load_dotenv

from bot_handlers import dp, router
from database import init_db
from scheduler import setup_scheduler

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    print("ERROR: BOT_TOKEN not set in .env")
    sys.exit(1)

# Логирование
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("weather_bot")


async def on_startup():
    """Настройка при запуске бота."""
    logger.info("Bot is starting up...")
    
    # Инициализировать БД
    init_db()
    logger.info("Database initialized")
    
    # Настроить планировщик
    scheduler = setup_scheduler()
    scheduler.start()
    logger.info("Scheduler started")
    
    # Установить команды бота
    bot = Bot(token=BOT_TOKEN)
    await bot.set_my_commands([
        {"command": "start", "description": "Начать / Start / Boshlash"},
        {"command": "settings", "description": "Настройки / Settings / Sozlamalar"},
        {"command": "forecast", "description": "Погода сейчас / Current weather / Hozirgi ob-havo"},
        {"command": "subscribe", "description": "Купить подписку / Buy subscription / Obuna sotib olish"},
        {"command": "help", "description": "Помощь / Help / Yordam"},
    ])
    await bot.session.close()
    logger.info("Bot commands set")


async def on_shutdown():
    """Очистка при остановке бота."""
    logger.info("Bot is shutting down...")


async def main():
    """Главная функция запуска."""
    bot = Bot(token=BOT_TOKEN)
    
    # Настроить shutdown
    loop = asyncio.get_event_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(
            sig,
            lambda: asyncio.create_task(graceful_shutdown(bot)),
        )
    
    logger.info("Starting weather bot...")
    await on_startup()
    
    try:
        await dp.start_polling(bot)
    finally:
        await on_shutdown()


async def graceful_shutdown(bot: Bot):
    """Плавное завершение."""
    logger.info("Graceful shutdown...")
    await dp.storage.close()
    await bot.session.close()
    asyncio.get_event_loop().stop()


if __name__ == "__main__":
    asyncio.run(main())
