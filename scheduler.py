"""
Модуль планировщика рассылки погоды.
Ежедневная рассылка — для каждого пользователя в его локальное время.
Почасовая рассылка — для подписчиков.
Проверка подписок — уведомление за 1 день до окончания и в день окончания.
"""

import os
from datetime import datetime, timedelta

from aiogram import Bot
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.jobstores.base import JobLookupError

from bot_handlers import dp
from database import (
    get_all_active_users,
    get_subscribed_users,
    get_users_with_expiring_subscription,
    log_dispatch,
    mark_user_blocked,
    update_subscription,
)
from i18n import get_text
from weather_api import format_weather_message, get_current_weather

BOT_TOKEN = os.getenv("BOT_TOKEN")
SUPPORT_USERNAME = os.getenv("SUPPORT_USERNAME", "jonn_017")


def setup_scheduler() -> AsyncIOScheduler:
    """Настроить и запустить планировщик."""
    scheduler = AsyncIOScheduler()
    
    # Ежедневная рассылка — каждую минуту проверяем, кому пора отправить
    scheduler.add_job(
        check_and_send_daily,
        "interval",
        minutes=1,
        id="daily_check",
        name="Check and send daily weather",
    )
    
    # Почасовая рассылка для подписчиков — каждый час
    scheduler.add_job(
        send_hourly_weather,
        "interval",
        hours=1,
        id="hourly_dispatch",
        name="Hourly weather for subscribers",
    )
    
    # Проверка подписок — каждый день в 09:00 UTC
    scheduler.add_job(
        check_subscriptions,
        "cron",
        hour=9,
        minute=0,
        id="subscription_check",
        name="Check expiring subscriptions",
    )
    
    scheduler.start()
    return scheduler


async def check_and_send_daily():
    """Проверить, кому пора отправить ежедневную рассылку."""
    users = get_all_active_users()
    now_utc = datetime.utcnow()
    
    for user in users:
        try:
            user_id = user["telegram_id"]
            dispatch_time = user["dispatch_time"]
            
            if not dispatch_time:
                continue
            
            parts = dispatch_time.split(":")
            user_hour = int(parts[0])
            user_minute = int(parts[1])
            
            # Получить timezone пользователя
            tz_str = user["timezone"]
            from zoneinfo import ZoneInfo
            try:
                user_tz = ZoneInfo(tz_str)
            except Exception:
                user_tz = ZoneInfo("Asia/Tashkent")
            
            # Получить текущее время в timezone пользователя
            now_in_tz = now_utc.replace(tzinfo=ZoneInfo("UTC")).astimezone(user_tz)
            
            # Проверить, совпадает ли текущее время с временем рассылки
            # (с допускаем ±1 минута)
            if now_in_tz.hour == user_hour and now_in_tz.minute == user_minute:
                await send_weather_to_user(user)
        
        except Exception:
            continue


async def send_weather_to_user(user: dict):
    """Отправить погоду конкретному пользователю."""
    bot = Bot(token=BOT_TOKEN)
    
    try:
        user_id = user["telegram_id"]
        lang = user["language"]
        tz_str = user["timezone"]
        dispatch_time = user["dispatch_time"]
        city = user["city_name"]
        lat = user["latitude"]
        lon = user["longitude"]
        
        weather = await get_current_weather(lat, lon, tz_str)
        
        if weather is None:
            try:
                await bot.send_message(user_id, get_text(lang, "weather_error"))
            except Exception:
                mark_user_blocked(user_id)
            log_dispatch(user_id, dispatch_time, "", status="error", error="API unavailable")
            await bot.session.close()
            return
        
        msg = format_weather_message(weather, city)
        if msg:
            kb = InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(text=get_text(lang, "btn_forecast"), callback_data="quick_forecast"),
                        InlineKeyboardButton(text=get_text(lang, "btn_settings"), callback_data="settings_quick"),
                    ],
                    [
                        InlineKeyboardButton(text=get_text(lang, "btn_subscribe"), callback_data="subscribe_from_dispatch"),
                    ],
                    [
                        InlineKeyboardButton(text=get_text(lang, "btn_support"), url=f"https://t.me/{SUPPORT_USERNAME}"),
                    ],
                ]
            )
            
            await bot.send_message(user_id, msg, reply_markup=kb)
            log_dispatch(user_id, dispatch_time, msg, status="sent")
        else:
            await bot.send_message(user_id, get_text(lang, "weather_error"))
            log_dispatch(user_id, dispatch_time, "", status="error", error="Empty weather data")
    
    except Exception as e:
        if "Forbidden" in str(e) or "bot was blocked" in str(e).lower():
            mark_user_blocked(user.get("telegram_id", 0))
    finally:
        await bot.session.close()


async def send_hourly_weather():
    """Почасовая рассылка для подписчиков."""
    bot = Bot(token=BOT_TOKEN)
    users = get_subscribed_users()
    now_utc = datetime.utcnow()
    
    for user in users:
        try:
            user_id = user["telegram_id"]
            lang = user["language"]
            tz_str = user["timezone"]
            city = user["city_name"]
            lat = user["latitude"]
            lon = user["longitude"]
            
            # Проверить, не закончилась ли подписка
            end_date = user.get("subscription_end")
            if end_date:
                end_dt = datetime.strptime(end_date, "%Y-%m-%d")
                if end_dt <= now_utc:
                    update_subscription(user_id, active=False)
                    continue
            
            weather = await get_current_weather(lat, lon, tz_str)
            
            if weather is None:
                log_dispatch(user_id, "hourly", "", status="error", error="API unavailable")
                continue
            
            msg = format_weather_message(weather, city)
            if msg:
                kb = InlineKeyboardMarkup(
                    inline_keyboard=[
                        [InlineKeyboardButton(text=get_text(lang, "btn_support"), url=f"https://t.me/{SUPPORT_USERNAME}")]
                    ]
                )
                await bot.send_message(user_id, msg, reply_markup=kb)
                log_dispatch(user_id, "hourly", msg, status="sent")
        
        except Exception:
            continue
    
    await bot.session.close()


async def check_subscriptions():
    """Проверка подписок — уведомление за 1 день и в день окончания."""
    bot = Bot(token=BOT_TOKEN)
    
    # В день окончания
    expiring_today = get_users_with_expiring_subscription(days=0)
    for user in expiring_today:
        try:
            user_id = user["telegram_id"]
            lang = user["language"]
            
            update_subscription(user_id, active=False)
            
            kb = InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text=get_text(lang, "btn_renew_subscription"), callback_data="renew_subscription")],
                    [InlineKeyboardButton(text=get_text(lang, "btn_support"), url=f"https://t.me/{SUPPORT_USERNAME}")],
                ]
            )
            await bot.send_message(user_id, get_text(lang, "subscription_expired"), reply_markup=kb)
        except Exception:
            continue
    
    # За 1 день до окончания
    expiring_tomorrow = get_users_with_expiring_subscription(days=1)
    for user in expiring_tomorrow:
        try:
            user_id = user["telegram_id"]
            lang = user["language"]
            
            kb = InlineKeyboardMarkup(
                inline_keyboard=[
                    [InlineKeyboardButton(text=get_text(lang, "btn_renew_subscription"), callback_data="renew_subscription")],
                ]
            )
            await bot.send_message(user_id, get_text(lang, "subscription_expiring"), reply_markup=kb)
        except Exception:
            continue
    
    await bot.session.close()
