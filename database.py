"""
Модуль базы данных для Telegram-бота "Погода".
PostgreSQL (Render). Публичный интерфейс функций сохранён таким же,
как в версии на SQLite — остальной код бота менять не нужно.
"""

import os
from datetime import datetime, timedelta
from typing import Optional

import psycopg2
import psycopg2.extras

DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    """Получить соединение с БД."""
    conn = psycopg2.connect(DATABASE_URL, cursor_factory=psycopg2.extras.RealDictCursor)
    return conn


def init_db():
    """Инициализировать таблицы БД."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            telegram_id BIGINT PRIMARY KEY,
            phone_number TEXT,
            first_name TEXT,
            username TEXT,
            language TEXT DEFAULT 'ru',
            city_name TEXT,
            latitude DOUBLE PRECISION,
            longitude DOUBLE PRECISION,
            timezone TEXT,
            country TEXT,
            dispatch_time TEXT,
            subscription_active INTEGER DEFAULT 0,
            subscription_end TEXT,
            is_blocked INTEGER DEFAULT 0,
            is_owner INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT NOW(),
            updated_at TIMESTAMP DEFAULT NOW()
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS languages (
            code TEXT PRIMARY KEY,
            name TEXT
        )
    """)

    cursor.execute("INSERT INTO languages (code, name) VALUES ('ru', 'Русский') ON CONFLICT (code) DO NOTHING")
    cursor.execute("INSERT INTO languages (code, name) VALUES ('uz', %s) ON CONFLICT (code) DO NOTHING", ("O'zbek",))
    cursor.execute("INSERT INTO languages (code, name) VALUES ('en', 'English') ON CONFLICT (code) DO NOTHING")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dispatch_log (
            id SERIAL PRIMARY KEY,
            telegram_id BIGINT,
            dispatch_time TEXT,
            weather_data TEXT,
            status TEXT DEFAULT 'sent',
            error TEXT,
            created_at TIMESTAMP DEFAULT NOW()
        )
    """)

    conn.commit()
    cursor.close()
    conn.close()


def get_user(telegram_id: int) -> Optional[dict]:
    """Получить данные пользователя."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE telegram_id = %s", (telegram_id,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return dict(user) if user else None


def create_user(
    telegram_id: int,
    phone_number: Optional[str] = None,
    first_name: Optional[str] = None,
    username: Optional[str] = None,
    language: str = "ru"
) -> None:
    """Создать нового пользователя."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO users (telegram_id, phone_number, first_name, username, language)
           VALUES (%s, %s, %s, %s, %s)
           ON CONFLICT (telegram_id) DO NOTHING""",
        (telegram_id, phone_number, first_name, username, language)
    )
    conn.commit()
    cursor.close()
    conn.close()


def update_user_language(telegram_id: int, language: str) -> None:
    """Обновить язык пользователя."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET language = %s, updated_at = NOW() WHERE telegram_id = %s",
        (language, telegram_id)
    )
    conn.commit()
    cursor.close()
    conn.close()


def update_user_contact(
    telegram_id: int,
    phone_number: str,
    first_name: str,
    username: Optional[str] = None
) -> None:
    """Обновить контактные данные пользователя."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """UPDATE users SET phone_number = %s, first_name = %s, username = %s, updated_at = NOW()
           WHERE telegram_id = %s""",
        (phone_number, first_name, username, telegram_id)
    )
    conn.commit()
    cursor.close()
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
    cursor = conn.cursor()
    cursor.execute(
        """UPDATE users SET city_name = %s, latitude = %s, longitude = %s, timezone = %s, country = %s,
           updated_at = NOW() WHERE telegram_id = %s""",
        (city_name, latitude, longitude, timezone, country, telegram_id)
    )
    conn.commit()
    cursor.close()
    conn.close()


def update_user_dispatch_time(telegram_id: int, dispatch_time: str) -> None:
    """Обновить время рассылки пользователя."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET dispatch_time = %s, updated_at = NOW() WHERE telegram_id = %s",
        (dispatch_time, telegram_id)
    )
    conn.commit()
    cursor.close()
    conn.close()


def update_subscription(telegram_id: int, active: bool, end_date: Optional[str] = None) -> None:
    """Обновить статус подписки."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """UPDATE users SET subscription_active = %s, subscription_end = %s,
           updated_at = NOW() WHERE telegram_id = %s""",
        (1 if active else 0, end_date, telegram_id)
    )
    conn.commit()
    cursor.close()
    conn.close()


def mark_user_blocked(telegram_id: int) -> None:
    """Пометить пользователя как заблокировавшего бота."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET is_blocked = 1, updated_at = NOW() WHERE telegram_id = %s",
        (telegram_id,)
    )
    conn.commit()
    cursor.close()
    conn.close()


def set_owner(telegram_id: int, is_owner: bool = True) -> None:
    """Пометить пользователя как владельца бота (не учитывается в аналитике дашборда)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE users SET is_owner = %s, updated_at = NOW() WHERE telegram_id = %s",
        (1 if is_owner else 0, telegram_id)
    )
    conn.commit()
    cursor.close()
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
    users = [dict(row) for row in cursor.fetchall()]
    cursor.close()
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
    users = [dict(row) for row in cursor.fetchall()]
    cursor.close()
    conn.close()
    return users


def get_users_with_expiring_subscription(days: int = 1) -> list:
    """Получить пользователей, у которых подписка заканчивается через N дней."""
    conn = get_connection()
    cursor = conn.cursor()

    target_date = (datetime.utcnow() + timedelta(days=days)).strftime("%Y-%m-%d")
    cursor.execute(
        """SELECT * FROM users
           WHERE subscription_active = 1
           AND subscription_end = %s""",
        (target_date,)
    )
    users = [dict(row) for row in cursor.fetchall()]
    cursor.close()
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
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO dispatch_log (telegram_id, dispatch_time, weather_data, status, error)
           VALUES (%s, %s, %s, %s, %s)""",
        (telegram_id, dispatch_time, weather_data, status, error)
    )
    conn.commit()
    cursor.close()
    conn.close()
