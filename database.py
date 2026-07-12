"""
Модуль базы данных для Telegram-бота "Погода".
Использует SQLite для MVP с возможностью миграции на PostgreSQL.
"""

import sqlite3
import os
from datetime import datetime
from typing import Optional


DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "weather_bot.db")


def get_connection() -> sqlite3.Connection:
    """Получить соединение с БД."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    """Инициализировать таблицы БД."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            telegram_id INTEGER PRIMARY KEY,
            phone_number TEXT,
            first_name TEXT,
            username TEXT,
            language TEXT DEFAULT 'ru',
            city_name TEXT,
            latitude REAL,
            longitude REAL,
            timezone TEXT,
            country TEXT,
            dispatch_time TEXT,
            subscription_active INTEGER DEFAULT 0,
            subscription_end TEXT,
            is_blocked INTEGER DEFAULT 0,
            created_at TEXT DEFAULT (datetime('now')),
            updated_at TEXT DEFAULT (datetime('now'))
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS languages (
            code TEXT PRIMARY KEY,
            name TEXT
        )
    """)

    # Вставить стандартные языки
    cursor.execute("INSERT OR IGNORE INTO languages (code, name) VALUES ('ru', 'Русский')")
    cursor.execute('INSERT OR IGNORE INTO languages (code, name) VALUES (?, ?)', ("uz", "O'zbek"))
    cursor.execute("INSERT OR IGNORE INTO languages (code, name) VALUES ('en', 'English')")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dispatch_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id INTEGER,
            dispatch_time TEXT,
            weather_data TEXT,
            status TEXT DEFAULT 'sent',
            error TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    conn.commit()
    conn.close()


def get_user(telegram_id: int) -> Optional[sqlite3.Row]:
    """Получить данные пользователя."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE telegram_id = ?", (telegram_id,))
    user = cursor.fetchone()
    conn.close()
    return user


def create_user(
    telegram_id: int,
    phone_number: Optional[str] = None,
    first_name: Optional[str] = None,
    username: Optional[str] = None,
    language: str = "ru"
) -> None:
    """Создать нового пользователя."""
    conn = get_connection()
    conn.execute(
        """INSERT OR IGNORE INTO users 
           (telegram_id, phone_number, first_name, username, language) 
           VALUES (?, ?, ?, ?, ?)""",
        (telegram_id, phone_number, first_name, username, language)
    )
    conn.commit()
    conn.close()


def update_user_language(telegram_id: int, language: str) -> None:
    """Обновить язык пользователя."""
    conn = get_connection()
    conn.execute(
        "UPDATE users SET language = ?, updated_at = datetime('now') WHERE telegram_id = ?",
        (language, telegram_id)
    )
    conn.commit()
    conn.close()


def update_user_contact(
    telegram_id: int,
    phone_number: str,
    first_name: str,
    username: Optional[str] = None
) -> None:
    """Обновить контактные данные пользователя."""
    conn = get_connection()
    conn.execute(
        """UPDATE users SET phone_number = ?, first_name = ?, username = ?, updated_at = datetime('now') 
           WHERE telegram_id = ?""",
        (phone_number, first_name, username, telegram_id)
    )
    conn.commit()
    conn.close()


def update_user_location(
    telegram_id: int,
    city_name: str,
    latitude: float,
    longitude: float,
    timezone: str,
    country: str
) -> None:
    """Обновить данные о местоположении пользователя."""
    conn = get_connection()
    conn.execute(
        """UPDATE users SET city_name = ?, latitude = ?, longitude = ?, timezone = ?, country = ?, 
           updated_at = datetime('now') WHERE telegram_id = ?""",
        (city_name, latitude, longitude, timezone, country, telegram_id)
    )
    conn.commit()
    conn.close()


def update_user_dispatch_time(telegram_id: int, dispatch_time: str) -> None:
    """Обновить время рассылки пользователя."""
    conn = get_connection()
    conn.execute(
        "UPDATE users SET dispatch_time = ?, updated_at = datetime('now') WHERE telegram_id = ?",
        (dispatch_time, telegram_id)
    )
    conn.commit()
    conn.close()


def update_subscription(telegram_id: int, active: bool, end_date: Optional[str] = None) -> None:
    """Обновить статус подписки."""
    conn = get_connection()
    conn.execute(
        """UPDATE users SET subscription_active = ?, subscription_end = ?, 
           updated_at = datetime('now') WHERE telegram_id = ?""",
        (1 if active else 0, end_date, telegram_id)
    )
    conn.commit()
    conn.close()


def mark_user_blocked(telegram_id: int) -> None:
    """Пометить пользователя как заблокировавшего бота."""
    conn = get_connection()
    conn.execute(
        "UPDATE users SET is_blocked = 1, updated_at = datetime('now') WHERE telegram_id = ?",
        (telegram_id,)
    )
    conn.commit()
    conn.close()


def get_all_active_users() -> list:
    """Получить всех активных пользователей с настройками рассылки."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """SELECT * FROM users 
           WHERE is_blocked = 0 
           AND dispatch_time IS NOT NULL 
           AND language IS NOT NULL 
           AND latitude IS NOT NULL"""
    )
    users = cursor.fetchall()
    conn.close()
    return users


def get_subscribed_users() -> list:
    """Получить пользователей с активной подпиской."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """SELECT * FROM users 
           WHERE subscription_active = 1 
           AND is_blocked = 0 
           AND latitude IS NOT NULL"""
    )
    users = cursor.fetchall()
    conn.close()
    return users


def get_users_with_expiring_subscription(days: int = 1) -> list:
    """Получить пользователей, у которых подписка заканчивается через N дней."""
    conn = get_connection()
    cursor = conn.cursor()
    from datetime import datetime, timedelta

    target_date = (datetime.utcnow() + timedelta(days=days)).strftime("%Y-%m-%d")
    cursor.execute(
        """SELECT * FROM users 
           WHERE subscription_active = 1 
           AND date(subscription_end) = date(?)""",
        (target_date,)
    )
    users = cursor.fetchall()
    conn.close()
    return users


def log_dispatch(
    telegram_id: int,
    dispatch_time: str,
    weather_data: str,
    status: str = "sent",
    error: Optional[str] = None
) -> None:
    """Записать лог рассылки."""
    conn = get_connection()
    conn.execute(
        """INSERT INTO dispatch_log (telegram_id, dispatch_time, weather_data, status, error) 
           VALUES (?, ?, ?, ?, ?)""",
        (telegram_id, dispatch_time, weather_data, status, error)
    )
    conn.commit()
    conn.close()


# Инициализация БД при импорте
init_db()
